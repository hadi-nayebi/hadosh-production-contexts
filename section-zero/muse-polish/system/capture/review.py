#!/usr/bin/env python3
"""Muse review renders: fast proxy clips of one SECTION of a scene, for review (generic, video-agnostic).

Standard proxy/dailies practice: reduced frame rate + resolution, JPEG frames, fast x264 preset,
burned-in review overlay (header with version / section / beat / timecode, subtitles), audio mixed
from the same JSON. Final full-quality renders stay with capture2.py and never carry the overlay.

Speed comes from a WARM render server: one headless browser keeps the player and every decoded image
in memory between renders; each job only re-reads the scene JSON (assets whose file changed get a new
URL, so swapped images are picked up) and draws the requested frames.

  python review.py serve                                   # start the warm server (leave running)
  python review.py SCENE.json --section B021-B025 -o out.mp4
  python review.py SCENE.json --time 120 140 -o out.mp4
  python review.py NEW.json --section B009 --before OLD.json -o b009_before_after.mp4   (stacked, small clips only;
      --section resolves the beat in each scene; with --time use --before-shift S if the old timeline differs)
Options: --fps 15  --scale 0.5  --quality 70  --crf 26  --pad 0  --words WORD_TIMES.json  --tag "text"
         --no-overlay  --no-audio  --cold (don't use the server)
         --queue-timeout S (default 15, env MUSE_REVIEW_QUEUE_TIMEOUT; -1 = wait forever): if the warm
         server has not STARTED this job within S seconds (it replies busy/queue_depth at once), render
         cold in-process instead of queueing behind a long render (adds ~35 s browser start + asset load).
If no server is running the job runs cold in-process (adds ~35 s browser start + asset load).
"""
import argparse, hashlib, json, mimetypes, os, pathlib, socket, subprocess, sys, tempfile, threading, time
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlparse, unquote, parse_qs
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_include   # root + fragment scenes are joined here (generic includes)

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent                                   # .../system (served as the web root)
ORIGIN = 'http://scene.local'
PORTFILE = pathlib.Path(os.environ.get('MUSE_REVIEW_PORTFILE') or pathlib.Path(tempfile.gettempdir()) / 'muse-review-server.json')
CACHE = pathlib.Path(tempfile.gettempdir()) / 'muse-review-cache'
CHROME = os.environ.get('CHROME_BIN', '/opt/hatch/bin/hatch-chromium-sandbox')
PY = sys.executable
TZ = os.environ.get('MUSE_TZ', 'America/New_York')   # render-time stamp in the header

# ---------------------------------------------------------------- serving files to the page
# P101: assets are served by CONTENT (/cas/<digest><ext>), not by path. Every job worktree hard-links or copies the same
# asset files, so the same picture now has the same URL in every job scene: the warm page's browser memory cache serves
# it again without a new request or decode, and a job scene reloads only its JSON plus the assets it really changed.
# Before (path URLs) each job scene re-sent all ~1,700 files through the Playwright route (base64 over the driver pipe)
# and re-decoded them: 60-120+ s per job scene under load. Bytes live in one bounded LRU (the old per-path dict grew
# with every worktree and was never freed).
from collections import OrderedDict
CACHE_MAX = int(os.environ.get('MUSE_REVIEW_CACHE_MB', '320')) << 20
_bytes = OrderedDict(); _bytes_n = [0]
_digest = {}      # (dev, inode, mtime_ns, size) -> content digest; hard-linked copies share one entry
_cas = {}         # digest -> a file currently holding those bytes
STATS = {'fs': 0, 'cas': 0, 'bytes': 0}
def _cached(key, load):
    if key in _bytes: _bytes.move_to_end(key); return _bytes[key]
    b = load(); _bytes[key] = b; _bytes_n[0] += len(b)
    while _bytes_n[0] > CACHE_MAX and len(_bytes) > 1: _bytes_n[0] -= len(_bytes.popitem(last=False)[1])
    return b
def _file_bytes(f):
    st = f.stat(); return _cached((str(f), st.st_mtime_ns), f.read_bytes)
def _digest_of(p):
    st = p.stat(); k = (st.st_dev, st.st_ino, st.st_mtime_ns, st.st_size); d = _digest.get(k)
    if d is None:
        h = hashlib.sha1()
        with open(p, 'rb') as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b''): h.update(chunk)
        d = _digest[k] = h.hexdigest()[:20]
    _cas[d] = (p, k)
    return d

FS_ROOTS = [pathlib.Path.home().resolve(), pathlib.Path(tempfile.gettempdir()).resolve()]   # where job scenes may live
def scene_url(scene, rev):
    """URL of a scene file anywhere under FS_ROOTS (any worktree / scratch copy); its assets and fragments resolve
    relative to it, so every job renders ITS OWN files, not the server's checkout."""
    scene = pathlib.Path(scene).resolve()
    if not any(r in scene.parents for r in FS_ROOTS): raise ValueError(f'scene outside {FS_ROOTS}: {scene}')
    return '/fs' + scene.as_posix() + f'?muse_rev={rev}'

def serve(route):
    u = urlparse(route.request.url); path = unquote(u.path).lstrip('/')
    if path.startswith('cas/'):
        d = path[4:].split('.')[0]; f, k = _cas.get(d, (None, None))
        if not (f and f.is_file()): return route.fulfill(status=404, body='not found')
        st = f.stat()   # rewritten in place since the scene load? then these bytes are not <d> any more (review J0123)
        if (st.st_dev, st.st_ino, st.st_mtime_ns, st.st_size) != k: return route.fulfill(status=409, body='asset changed: reload')
        body = _cached(('cas', d), f.read_bytes); STATS['cas'] += 1; STATS['bytes'] += len(body)
        return route.fulfill(status=200, body=body, headers={'content-type': mimetypes.guess_type(str(f))[0] or 'application/octet-stream',
                                                             'cache-control': 'public, max-age=31536000, immutable'})
    if path.startswith('fs/'):
        f = pathlib.Path('/' + path[3:]).resolve(); ok = any(r in f.parents for r in FS_ROOTS)
    else:
        f = (ROOT / path).resolve(); ok = ROOT in f.parents
    if not (ok and f.is_file()):
        return route.fulfill(status=404, body='not found')
    if f.suffix == '.json' and 'muse_rev' in parse_qs(u.query):
        # scene JSON for a review job: give every asset a URL that changes when its file changes
        spec = scene_include.load(f)   # joined: root + fragments
        for a in (spec.get('assets') or {}).values():
            src = a.get('src') if isinstance(a, dict) else None
            if src and '://' not in src:
                p = (f.parent / src.split('?')[0]).resolve()
                if p.is_file(): a['src'] = '/cas/' + _digest_of(p) + p.suffix.lower()   # same bytes -> same URL in every job
        return route.fulfill(status=200, body=json.dumps(spec), headers={'content-type': 'application/json'})
    body = _file_bytes(f); STATS['fs'] += 1; STATS['bytes'] += len(body)
    route.fulfill(status=200, body=body, headers={'content-type': mimetypes.guess_type(str(f))[0] or 'application/octet-stream'})

LOAD_JS = """async url => {
  window.museError = null;
  const st = document.createElement('div'); st.id = 'stage';
  const old = document.getElementById('stage');
  if (old) old.replaceWith(st); else document.body.prepend(st);      // a failed earlier load may have wiped the body
  for (const n of [...document.body.childNodes]) if (n.nodeType === 3) n.remove();   // stale 'Error: ...' text
  const film = await MuseScene.load(url, st); window.museFilm = film; await film.renderTime(0);
  return {fps: film.fps, frames: film.frames, size: film.spec.size}; }"""

# P101: hold the pictures of the last KEEP_FILMS loaded films in the page, so their decoded images stay in the browser's
# memory cache when the next (job) scene with mostly the same assets loads. Same-URL images are then not requested again.
KEEP_FILMS = int(os.environ.get('MUSE_REVIEW_KEEP_FILMS', '1'))
KEEP_JS = """n => { const k = window.__museKeep || (window.__museKeep = []), urls = new Set();
  document.querySelectorAll('#stage img').forEach(i => i.src && urls.add(i.src));
  document.querySelectorAll('#stage .n').forEach(e => { const m = /url\\("?([^")]+)"?\\)/.exec(e.style.backgroundImage || ''); if (m) urls.add(new URL(m[1], location.href).href); });
  k.push([...urls].map(u => { const im = new Image(); im.src = u; return im; })); while (k.length > n) k.shift(); return urls.size; }"""

def _load_log(t0, before):
    d = {x: STATS[x] - before[x] for x in STATS}
    return f"scene loaded in {time.time() - t0:.1f}s ({d['cas']} assets + {d['fs']} files sent, {d['bytes'] / 1e6:.1f} MB; rest from page cache)"

class Renderer:
    """One warm browser page holding the player; reused across jobs."""
    def __init__(self):
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        self.b = self.pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--disable-dev-shm-usage', '--force-color-profile=srgb', '--disable-gpu'])
        self.page = None; self.rev = 0; self.vp = None

    def _page(self, scene, vp):
        self.fresh = False
        if self.page is None or self.vp != vp:
            self.fresh = True
            if self.page: self.page.close()
            self.page = self.b.new_page(viewport={'width': vp[0], 'height': vp[1]}, device_scale_factor=1)
            self.page.route(ORIGIN + '/**', serve); self.vp = vp; self.first_scene = scene
            self.page.goto(f'{ORIGIN}/compiler/v2/player.html?capture=1&scene={scene_url(scene, 0)}')
            self.page.wait_for_function('window.museReady || window.museError', timeout=600000)
            err = self.page.evaluate('window.museError || null')
            if err: self.page.close(); self.page = None; raise RuntimeError('scene error: ' + str(err))
            self.page.add_script_tag(content=(HERE / 'review-overlay.js').read_text())
        return self.page

    def render(self, job, log=print):
        scene = pathlib.Path(job['scene']).resolve(); spec = scene_include.load(scene)
        W, H = spec['size']; s = job['scale']; vp = (int(W * s) // 2 * 2, int(H * s) // 2 * 2)
        before = dict(STATS); t0 = time.time(); page = self._page(scene, vp); self.png_key = None
        self.rev += 1
        try:
            if self.fresh and self.first_scene == scene: info = page.evaluate('window.museReady')   # just loaded by goto
            else: info = page.evaluate(LOAD_JS, scene_url(scene, self.rev))
        except Exception:
            self.page.close(); self.page = None; raise     # never keep a broken page: the next job starts clean
        page.evaluate(f"document.getElementById('stage').style.transform = 'scale({vp[0] / W})'")
        page.evaluate(KEEP_JS, KEEP_FILMS); log(_load_log(t0, before))
        a, b = job['t0'], job['t1']; rfps = job['fps']
        if job.get('overlay', True): page.evaluate('d => museReview.init(d)', job['overlay_data'])
        else: page.evaluate("() => { if (window.museReview) museReview.init({header:{title:'',version:'',section:''},fps:30,beats:[],captions:[]}); document.querySelectorAll('body>div[style*=\"z-index: 2147483647\"]').forEach(e => e.remove()) }")
        n = int(round((b - a) * rfps))
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(rfps), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(job['crf']), '-pix_fmt', 'yuv420p',
                               '-movflags', '+faststart', job['video_out']], stdin=subprocess.PIPE)
        t1 = time.time()
        for k in range(n):
            t = a + k / rfps
            page.evaluate('t => window.museFilm.renderTime(t)', t)
            if job.get('overlay', True): page.evaluate('t => museReview.update(t)', t)
            ff.stdin.write(page.screenshot(type='jpeg', quality=job['quality']))
        ff.stdin.close(); ff.wait()
        log(f'{n} frames in {time.time() - t1:.1f}s ({(time.time() - t1) / max(1, n):.3f}s/frame)')
        return info

    def png(self, job, log=print):
        """P045: full-size PNG check frames on the SAME warm page (no 2nd browser = no extra RAM). Pixel-identical to
        capture2 --only: viewport = scene size, dpr 1, stage unscaled, review overlay hidden, museFilm.renderFrame(f),
        clipped PNG screenshot. The page is put back to its review size afterwards."""
        scene = pathlib.Path(job['scene']).resolve(); spec = scene_include.load(scene); W, H = spec['size']
        vp = self.vp or (int(W * 0.5) // 2 * 2, int(H * 0.5) // 2 * 2)
        # film already on the page from the same files (scene + fragments + every asset, by mtime)? keep it: no reload
        files = [pathlib.Path(x) for x in scene_include.fragment_files(scene)] + [
            (scene.parent / a['src'].split('?')[0]) for a in (spec.get('assets') or {}).values() if isinstance(a, dict) and a.get('src') and '://' not in a['src']]
        key = (str(scene), tuple((str(f), f.stat().st_mtime_ns if f.exists() else 0) for f in files))
        before = dict(STATS); t0 = time.time(); page = self._page(scene, vp)
        if self.fresh: self.png_key = None
        if getattr(self, 'png_key', None) == key:
            info = page.evaluate('window.museFilm && {fps: museFilm.fps, frames: museFilm.frames, size: museFilm.spec.size}')
            log('scene unchanged: reused loaded film')
        else:
            self.rev += 1
            try:
                if self.fresh and self.first_scene == scene: info = page.evaluate('window.museReady')
                else: info = page.evaluate(LOAD_JS, scene_url(scene, self.rev))
            except Exception:
                self.page.close(); self.page = None; self.png_key = None; raise
            self.png_key = key
            page.evaluate(KEEP_JS, KEEP_FILMS); log(_load_log(t0, before))
        page.set_viewport_size({'width': W, 'height': H})
        page.evaluate("""() => { document.getElementById('stage').style.transform = 'none';
            document.querySelectorAll('body>div[style*="z-index: 2147483647"]').forEach(e => e.style.visibility = 'hidden'); }""")
        out = pathlib.Path(job['png_dir']); out.mkdir(parents=True, exist_ok=True); t1 = time.time()
        try:
            for f in job['frames']:
                page.evaluate('f => window.museFilm.renderFrame(f)', f)
                (out / f'{f:05d}.png').write_bytes(page.screenshot(clip={'x': 0, 'y': 0, 'width': W, 'height': H}, type='png'))
        finally:
            page.set_viewport_size({'width': vp[0], 'height': vp[1]})
            page.evaluate("""() => document.querySelectorAll('body>div[style*="z-index: 2147483647"]').forEach(e => e.style.visibility = '')""")
        log(f'{len(job["frames"])} png frames in {time.time() - t1:.1f}s')
        return info

# ---------------------------------------------------------------- audio (same JSON mix as the final render, cached)
def audio_key(scene, spec):
    h = hashlib.sha256(json.dumps([spec.get('audio'), spec.get('music'), spec.get('master'), spec.get('duration')], sort_keys=True).encode())
    ids = {c['asset'] for c in spec.get('audio') or []} | ({spec['music']['asset']} if spec.get('music') else set())
    for i in sorted(ids):
        p = (scene.parent / spec['assets'][i]['src'].split('?')[0]).resolve()
        h.update(f'{i}:{p.stat().st_mtime_ns if p.exists() else 0}'.encode())
    h.update((HERE / 'capture2.py').read_bytes()); h.update((ROOT / 'compiler' / 'v2' / 'audio.js').read_bytes())
    return h.hexdigest()[:16]

def section_audio(scene, spec, log=print):
    CACHE.mkdir(exist_ok=True); out = CACHE / f'{audio_key(scene, spec)}.wav'
    if out.exists(): log('audio: cached mix'); return out
    t = time.time(); tmp = out.with_suffix('.tmp.wav')
    subprocess.run([PY, str(HERE / 'capture2.py'), str(scene), '-', '--audio-only', str(tmp)], check=True, cwd=str(ROOT.parent),
                   env=dict(os.environ, MUSE_AUDIO_TMP=str(CACHE)))
    tmp.rename(out); log(f'audio: mixed from JSON in {time.time() - t:.1f}s'); return out

# ---------------------------------------------------------------- section, captions, header
def parse_section(spec, sec, times, pad):
    beats = [b for b in spec.get('beats') or [] if 'start' in b and 'end' in b]
    if times: a, b = times; label = f'{fmt(a)}-{fmt(b)}'
    else:
        lo, _, hi = sec.upper().partition('-'); hi = hi or lo
        ids = [b['id'] for b in beats]
        if lo not in ids or hi not in ids: raise SystemExit(f'unknown beat in --section {sec}')
        a = beats[ids.index(lo)]['start']; b = beats[ids.index(hi)]['end']; label = f'{lo}-{hi}' if lo != hi else lo
    a = max(0.0, a - pad); b = min(spec['duration'], b + pad)
    return a, b, label, beats

def fmt(t): return f'{int(t // 60)}:{t % 60:06.3f}'

def build_captions(spec, beats, a, b, words_file):
    words = []
    wt = json.loads(pathlib.Path(words_file).read_text()).get('beats', {}) if words_file else {}
    voice = [c for c in spec.get('audio') or [] if str(c.get('id', '')).startswith('voice')]
    for bt in beats:
        if bt['end'] < a - 5 or bt['start'] > b + 5: continue
        if wt.get(bt['id']):
            words += [(w['word'], w['t'], w['end']) for w in wt[bt['id']]]; continue
        text = ((bt.get('written') or {}).get('narration') or '').split()
        spans = [c['time'] for c in voice if bt['start'] <= (c['time'][0] + c['time'][1]) / 2 < bt['end']] or [[bt['start'], bt['end']]]
        # beat compartment words [{word,onset_s}] (beat-local: film time = beat start + onset_s, end =
        # next onset, last word ends at the voice clip / beat end); same rule as live.js captions().
        # A partial word table (count != narration tokens) falls back, so no caption text is dropped.
        bw = sorted((w for w in bt.get('words') or []
                     if isinstance(w, dict) and w.get('word') and isinstance(w.get('onset_s'), (int, float))),
                    key=lambda w: w['onset_s'])
        if bw and len(bw) == len(text):
            last_end = min(spans[-1][1], bt['end'])
            for i, w in enumerate(bw):
                s = bt['start'] + w['onset_s']
                e = bt['start'] + bw[i + 1]['onset_s'] if i + 1 < len(bw) else max(s, last_end)
                words.append((w['word'], s, e))
            continue
        total = sum(e - s for s, e in spans); chars = sum(len(w) + 1 for w in text) or 1; acc = 0
        for w in text:   # share each voice span out by word length (fallback when no word timings)
            u0, u1 = acc / chars * total, (acc + len(w) + 1) / chars * total; acc += len(w) + 1
            def at(u):
                for s, e in spans:
                    if u <= e - s: return s + u
                    u -= e - s
                return spans[-1][1]
            words.append((w, at(u0), at(u1)))
    words.sort(key=lambda x: x[1]); cues = []; cur = []
    def flush():
        if not cur: return
        lines, line = [], ''
        for w, _, _ in cur:
            if len(line) + len(w) + 1 > 42 and line: lines.append(line); line = w
            else: line = (line + ' ' + w).strip()
        lines.append(line)
        cues.append({'start': cur[0][1], 'end': cur[-1][2] + 0.25,
                     'chars': len(' '.join(x[0] for x in cur)), 'lines': lines[:2]})
        cur.clear()
    for i, wd in enumerate(words):   # subtitle conventions: <=2 lines of <=42 chars, break at sentence ends / pauses
        if cur and (wd[1] - cur[-1][2] > 0.6 or len(' '.join(x[0] for x in cur + [wd])) > 80): flush()
        cur.append(wd)
        if wd[0][-1:] in '.?!': flush()
    flush()
    # min-hold (std.legibility.caption_cps, <=17 CPS target): a cue stays up at least
    # chars/17 s (and at least 1 s), never into the next cue. Same rule as live.js captions().
    for i, c in enumerate(cues):
        c['end'] = max(c['end'], c['start'] + 1.0, c['start'] + c.pop('chars') / 17)
        if i + 1 < len(cues): c['end'] = min(c['end'], cues[i + 1]['start'])
    return [c for c in cues if c['end'] > a and c['start'] < b]

def overlay_data(scene, spec, label, a, b, beats, words, tag, ab):
    sha = hashlib.sha256(scene.read_bytes()).hexdigest()[:7]
    ver = f'json {sha}' + (f' | {tag}' if tag else '') + ' | ' + datetime.now(ZoneInfo(TZ)).strftime('%Y-%m-%d %H:%M %Z')
    return {'header': {'title': scene.name, 'version': ver, 'section': f'{label} ({fmt(a)}-{fmt(b)})', 'label': ab},
            'fps': spec.get('fps', 30), 'beats': [{'id': x['id'], 'title': x.get('title', ''), 'start': x['start'], 'end': x['end']} for x in beats],
            'captions': build_captions(spec, beats, a, b, words)}

# ---------------------------------------------------------------- jobs
def make_job(args, scene, ab=None):
    spec = scene_include.load(scene)
    a, b, label, beats = parse_section(spec, args.section, args.time, args.pad)
    return spec, {'scene': str(scene), 't0': a, 't1': b, 'fps': args.fps, 'scale': args.scale, 'quality': args.quality, 'crf': args.crf,
                  'queue_timeout': getattr(args, 'queue_timeout', None),
                  'overlay': not args.no_overlay, 'overlay_data': overlay_data(scene, spec, label, a, b, beats, args.words, args.tag, ab)}

def _queue_timeout(job):
    """Seconds to wait for the warm server to START this job before rendering cold; None = wait forever.
    The timeout covers queueing only: once the server sends 'started' (or a first log, from an older
    server) the render itself may take as long as it takes."""
    v = job.pop('queue_timeout', None)
    if v is None: v = os.environ.get('MUSE_REVIEW_QUEUE_TIMEOUT', '15')
    try: v = float(v)
    except (TypeError, ValueError): v = 15.0
    return None if v < 0 else v

def _cold(job, log, why):
    log(why + ': rendering cold in-process')
    # Unique output: a server that started this job after we gave up (older server, no 'started')
    # must not write the same file as the cold render. Callers read job['video_out'] after run_job.
    if job.get('video_out'):
        p = pathlib.Path(job['video_out']); job['video_out'] = str(p.with_name(p.stem + '.cold' + p.suffix))
    if job.get('png_dir'): job['png_dir'] = str(job['png_dir']).rstrip('/') + '.cold'
    r = Renderer()
    try: return (r.png if job.get('kind') == 'png' else r.render)(job, log)
    finally: r.b.close(); r.pw.stop()

def run_job(job, renderer=None, log=print):
    """render frames (warm renderer or via server) -> mp4"""
    if renderer: return (renderer.png if job.get('kind') == 'png' else renderer.render)(job, log)
    qt = _queue_timeout(job)
    try:
        port = json.loads(PORTFILE.read_text())['port']
        s = socket.create_connection(('127.0.0.1', port), timeout=5)
    except (FileNotFoundError, ConnectionRefusedError, KeyError, OSError):
        return _cold(job, log, 'no warm server running (start one with `review.py serve`)')
    with s:
        s.sendall((json.dumps(job) + '\n').encode())
        # qt=0 still allows a moment for the busy/started reply, then goes cold if busy.
        deadline = None if qt is None else time.time() + max(qt, 2.0)
        started = False; buf = b''
        def give_up(why):
            s.close()   # tell the server at once, so it skips this job instead of rendering it later
            return _cold(job, log, why)
        while True:
            if not started and deadline is not None:
                left = deadline - time.time()
                if left <= 0: return give_up(f'warm server queue timeout ({qt:g}s, job not started)')
                s.settimeout(left)
            else: s.settimeout(None)
            try: chunk = s.recv(65536)
            except socket.timeout:
                return give_up(f'warm server queue timeout ({qt:g}s, job not started)')
            except OSError:
                if started: raise
                return give_up('warm server connection lost before job started')
            if not chunk:
                if started: raise RuntimeError('warm server closed the connection mid-render')
                return give_up('warm server closed the connection before job started')
            buf += chunk
            while b'\n' in buf:
                line, buf = buf.split(b'\n', 1)
                if not line.strip(): continue
                m = json.loads(line)
                if 'queued' in m:
                    ahead = m.get('queue_depth', m.get('ahead', 0))
                    log(f"[server] queued: busy={bool(m.get('busy'))} queue_depth={ahead}")
                    if m.get('busy') and (qt == 0 or ahead >= 3):
                        return give_up(f'warm server busy, queue_depth={ahead}')
                if 'started' in m: started = True; log('[server] started')
                if 'log' in m: started = True; log('[server] ' + m['log'])
                if 'done' in m:
                    if not m['done']: raise RuntimeError(m.get('error'))
                    return m.get('info')

def _drop_render_locks():
    """J0081: a long-lived server must never hold a render-queue lock (plans/render*.lock). If it was started inside a
    render_slot hold it inherits that lock's fd and blocks every render for as long as it lives (02:31 EST 2026-12-11,
    ~8 min). Close every such fd first, then refuse to start, so the caller restarts it outside the slot."""
    found = []
    for fd in os.listdir('/proc/self/fd'):
        try: tgt = os.readlink(f'/proc/self/fd/{fd}')
        except OSError: continue
        if os.path.basename(tgt).startswith('render') and '.lock' in os.path.basename(tgt) and not tgt.endswith('.owner'):
            found.append((int(fd), tgt))
    for fd, _ in found:
        try: os.close(fd)
        except OSError: pass
    return found

def serve_forever():
    held = _drop_render_locks()
    if held:
        print('review server REFUSED: started holding render lock fd(s) ' + ', '.join(f'{fd}->{t}' for fd, t in held)
              + ' (closed). Start it OUTSIDE render_slot: bash plans/jobs/J0067-warm-activate/restart.sh', file=sys.stderr, flush=True)
        sys.exit(3)
    r = Renderer()                                   # Playwright sync API: bound to THIS (main) thread
    state = {'running': 0, 'waiting': 0}; state_lock = threading.Lock()
    import queue as queue_mod; jobs_q = queue_mod.Queue()
    srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); srv.bind(('127.0.0.1', 0)); srv.listen(16)
    PORTFILE.write_text(json.dumps({'port': srv.getsockname()[1], 'pid': os.getpid(), 'root': str(ROOT)}))   # root: warm_png compares players
    print('review server ready on port', srv.getsockname()[1], flush=True)
    def handle(c):
        # Accept + reply in a thread per client: a queued client hears busy/queue_depth AT ONCE and can
        # time out and render cold, instead of sitting in the listen backlog behind a long render.
        # The render itself runs on the main thread (below): Playwright's sync greenlet cannot switch
        # threads ("Cannot switch to a different thread", measured 2026-12-13).
        with c:
            f = c.makefile('rw')
            try: job = json.loads(f.readline())
            except Exception: return
            send = lambda m: (f.write(json.dumps(m) + '\n'), f.flush())
            with state_lock:
                ahead = state['running'] + state['waiting']; busy = state['running'] > 0
                state['waiting'] += 1
            try:
                send({'queued': True, 'busy': busy, 'queue_depth': ahead, 'ahead': ahead})
            except Exception:
                with state_lock: state['waiting'] -= 1
                return
            done = threading.Event(); jobs_q.put((job, send, done)); done.wait()
    def accept_loop():
        while True:
            c, _ = srv.accept()
            threading.Thread(target=handle, args=(c,), daemon=True).start()
    threading.Thread(target=accept_loop, daemon=True).start()
    while True:
        job, send, done = jobs_q.get()
        with state_lock: state['waiting'] -= 1; state['running'] += 1
        try:
            try: send({'started': True, 'queue_depth': 0})
            except Exception: continue   # client queue-timed-out and went cold: never render its job
            info = (r.png if job.get('kind') == 'png' else r.render)(job, lambda s: send({'log': s}))
            send({'done': True, 'info': info})
        except (BrokenPipeError, ConnectionResetError):
            pass                        # client left mid-render; the next job still runs
        except Exception as e:
            try: send({'done': False, 'error': repr(e)})
            except Exception: pass
        finally:
            with state_lock: state['running'] -= 1
            done.set()

def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'serve': return serve_forever()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('scene'); ap.add_argument('-o', '--out', required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--section', help='beat id or range, e.g. B009 or B021-B025')
    g.add_argument('--time', nargs=2, type=float, metavar=('A', 'B'), help='scene seconds')
    ap.add_argument('--pad', type=float, default=0.0); ap.add_argument('--fps', type=float, default=15)
    ap.add_argument('--scale', type=float, default=0.5); ap.add_argument('--quality', type=int, default=70)
    ap.add_argument('--crf', type=int, default=26); ap.add_argument('--words'); ap.add_argument('--tag', default='')
    ap.add_argument('--before', help='older scene JSON: render it too and stack BEFORE above AFTER')
    ap.add_argument('--before-shift', type=float, default=0.0, help='with --time: render BEFORE at t+shift (timelines that moved); --section resolves beats in each scene')
    ap.add_argument('--no-overlay', action='store_true'); ap.add_argument('--no-audio', action='store_true')
    ap.add_argument('--queue-timeout', type=float, default=None, metavar='S',
                    help='seconds to wait for the warm server to start this job before rendering cold (default 15, -1 = wait forever)')
    ap.add_argument('--cold', action='store_true')
    args = ap.parse_args(); T = time.time()
    scene = pathlib.Path(args.scene).resolve(); out = pathlib.Path(args.out).resolve()
    spec, job = make_job(args, scene, 'AFTER' if args.before else None)
    tmpd = pathlib.Path(tempfile.mkdtemp(prefix='muse-review-'))
    renderer = Renderer() if args.cold else None
    aud = {}
    th = None
    if not args.no_audio and (spec.get('audio') or spec.get('music')):
        th = threading.Thread(target=lambda: aud.setdefault('wav', section_audio(scene, spec))); th.start()
    job['video_out'] = str(tmpd / 'after.mp4'); run_job(job, renderer)
    vids = [job['video_out']]
    if args.before:
        bscene = pathlib.Path(args.before).resolve(); _, bj = make_job(args, bscene, 'BEFORE')
        if args.time: bj['t0'], bj['t1'] = job['t0'] + args.before_shift, job['t1'] + args.before_shift
        bj['video_out'] = str(tmpd / 'before.mp4'); run_job(bj, renderer)
        vids = [bj['video_out'], job['video_out']]
    if th: th.join()
    cmd = ['ffmpeg', '-v', 'error', '-y'] + sum((['-i', v] for v in vids), [])
    if 'wav' in aud: cmd += ['-ss', str(job['t0']), '-t', str(job['t1'] - job['t0']), '-i', str(aud['wav'])]
    if len(vids) == 2: cmd += ['-filter_complex', '[0:v][1:v]vstack=inputs=2:shortest=1[v]', '-map', '[v]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(args.crf)]
    else: cmd += ['-map', '0:v', '-c:v', 'copy']
    if 'wav' in aud: cmd += ['-map', f'{len(vids)}:a', '-c:a', 'aac', '-b:a', '128k', '-shortest']
    subprocess.run(cmd + ['-movflags', '+faststart', str(out)], check=True)
    if renderer: renderer.b.close(); renderer.pw.stop()
    print(f'wrote {out}  ({job["t1"] - job["t0"]:.1f}s of video, {time.time() - T:.1f}s wall)')

if __name__ == '__main__':
    main()
