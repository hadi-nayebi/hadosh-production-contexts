#!/usr/bin/env python3
"""review_serve.py REVIEW_PY [--portfile F] [--name N] — the warm review server, fixed (LIVE-PROMO-PREP-V2, 2026-12-13).

Runs the generic `review.py serve` protocol (one JSON job line in, {"log"}/{"done"} lines out; clients unchanged) with
three fixes found by the 08:10-08:30 EST renderer diagnosis (plans/context/reports/LIVE-PROMO-PREP-V2.md § renderer):

 1. ONE SERVER PER LANE. render_services.sh starts two of these: the heavy server (port file /tmp/muse-review-server.json,
    as before) and a fast server (/tmp/muse-review-fast.json); render_slot.sh points fast-lane commands at the fast one.
    Before, every review.py job of BOTH lanes queued on one page behind one lock, so a fast-lane check spent its 120 s cap
    waiting behind heavy-lane renders (measured 13:24-13:26 UTC: 65 s in socket read before the server even started).
 2. ABANDONED JOBS STOP. When the client goes away (render_slot's 120 s kill, Ctrl-C) the old server kept rendering the
    dead job to the end, blocking the next one (cascade of fast-lane kills, render_slot.log 07:11, 08:09). Now every frame
    checks the client socket and the job is dropped at EOF.
 3. THE PAGE DRAWS WITH THE JOB'S OWN PLAYER. The old page always ran pipeline/wt's compiler/v2/player.js, whatever tree
    the job's scene came from (live's player.js differs from wt's on 2026-12-13), so review clips were not the job's
    film. The page now loads <job tree>/compiler/v2/player.html through /fs and reloads only when the tree's player
    files change. Plus: an unchanged scene (same files + mtimes) is not re-loaded between jobs (load measured 39-57 s
    under load, frames 0.5-0.7 s each).
REVIEW_PY = the review.py whose helpers (serve route, overlay, LOAD_JS) are used; video-agnostic like review.py.
"""
import argparse, hashlib, importlib.util, json, os, pathlib, select, socket, sys, threading, time

ap = argparse.ArgumentParser(); ap.add_argument('review_py'); ap.add_argument('serve', nargs='?');   # literal 'serve': cmdline then matches older render_services copies' 'review.py serve' check
ap.add_argument('--portfile'); ap.add_argument('--name', default='heavy')
A = ap.parse_args()
if A.portfile: os.environ['MUSE_REVIEW_PORTFILE'] = A.portfile
rp = pathlib.Path(A.review_py).resolve(); sys.path.insert(0, str(rp.parent))
spec = importlib.util.spec_from_file_location('review', rp); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
import scene_include

def player_root(scene):
    for p in pathlib.Path(scene).resolve().parents:
        if (p / 'compiler/v2/player.html').is_file(): return p
    return R.ROOT

def player_key(root):
    h = hashlib.sha1()
    for n in sorted(os.listdir(root / 'compiler/v2')):
        f = root / 'compiler/v2' / n
        if f.is_file() and f.suffix in ('.js', '.html', '.css'): h.update(n.encode()); h.update(f.read_bytes())
    return h.hexdigest()

def scene_key(scene, spec):
    files = [pathlib.Path(x) for x in scene_include.fragment_files(scene)] + [
        (scene.parent / a['src'].split('?')[0]) for a in (spec.get('assets') or {}).values()
        if isinstance(a, dict) and a.get('src') and '://' not in a['src']]
    return (str(scene),) + tuple((str(f), f.stat().st_mtime_ns if f.exists() else 0) for f in files)

class Cancelled(Exception): pass

class Renderer(R.Renderer):
    def _page(self, scene, vp):
        root = player_root(scene); pk = (str(root), player_key(root))
        self.fresh = False
        if self.page is None or self.vp != vp or getattr(self, 'pkey', None) != pk:
            self.fresh = True; self.film_key = None; self.png_key = None
            if self.page: self.page.close()
            self.page = self.b.new_page(viewport={'width': vp[0], 'height': vp[1]}, device_scale_factor=1)
            self.page.route(R.ORIGIN + '/**', R.serve); self.vp = vp; self.first_scene = scene; self.pkey = pk
            self.page.goto(f'{R.ORIGIN}/fs{root.as_posix()}/compiler/v2/player.html?capture=1&scene={R.scene_url(scene, 0)}')
            self.page.wait_for_function('window.museReady || window.museError', timeout=600000)
            err = self.page.evaluate('window.museError || null')
            if err: self.page.close(); self.page = None; raise RuntimeError('scene error: ' + str(err))
            self.page.add_script_tag(content=(R.HERE / 'review-overlay.js').read_text())
        return self.page

    def render(self, job, log=print, cancelled=lambda: False):
        scene = pathlib.Path(job['scene']).resolve(); spec = scene_include.load(scene)
        W, H = spec['size']; s = job['scale']; vp = (int(W * s) // 2 * 2, int(H * s) // 2 * 2)
        before = dict(R.STATS); t0 = time.time(); page = self._page(scene, vp); self.png_key = None
        key = scene_key(scene, spec)
        try:
            if self.fresh and self.first_scene == scene: info = page.evaluate('window.museReady')
            elif getattr(self, 'film_key', None) == key:
                info = page.evaluate('({fps: museFilm.fps, frames: museFilm.frames, size: museFilm.spec.size})'); log('scene unchanged: reused loaded film')
            else: self.rev += 1; info = page.evaluate(R.LOAD_JS, R.scene_url(scene, self.rev))
        except Exception:
            self.page.close(); self.page = None; self.film_key = None; raise
        self.film_key = key
        page.evaluate(f"document.getElementById('stage').style.transform = 'scale({vp[0] / W})'")
        page.evaluate(R.KEEP_JS, R.KEEP_FILMS); log(R._load_log(t0, before) + f' | player {self.pkey[0]}')
        a, b = job['t0'], job['t1']; rfps = job['fps']
        if job.get('overlay', True): page.evaluate('d => museReview.init(d)', job['overlay_data'])
        else: page.evaluate("() => { if (window.museReview) museReview.init({header:{title:'',version:'',section:''},fps:30,beats:[],captions:[]}); document.querySelectorAll('body>div[style*=\"z-index: 2147483647\"]').forEach(e => e.remove()) }")
        n = int(round((b - a) * rfps))
        ff = R.subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(rfps), '-i', '-',
                                 '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(job['crf']), '-pix_fmt', 'yuv420p',
                                 '-movflags', '+faststart', job['video_out']], stdin=R.subprocess.PIPE)
        t1 = time.time()
        try:
            for k in range(n):
                if cancelled(): raise Cancelled(f'client gone after {k}/{n} frames: job dropped')
                t = a + k / rfps
                page.evaluate('t => window.museFilm.renderTime(t)', t)
                if job.get('overlay', True): page.evaluate('t => museReview.update(t)', t)
                ff.stdin.write(page.screenshot(type='jpeg', quality=job['quality']))
        finally:
            ff.stdin.close(); ff.wait()
        log(f'{n} frames in {time.time() - t1:.1f}s ({(time.time() - t1) / max(1, n):.3f}s/frame)')
        return info

    def png(self, job, log=print, cancelled=lambda: False):
        return R.Renderer.png(self, job, log)

    def pngt(self, job, log=print, cancelled=lambda: False):
        """Full-size PNG frames at arbitrary scene TIMES (renderTime), for identity checks across timelines whose shift is
        not a whole frame. Same page setup as png() (viewport = scene size, stage unscaled, overlay hidden). Writes
        <png_dir>/<i>.png and returns {"sha": [...]}."""
        scene = pathlib.Path(job['scene']).resolve(); spec = scene_include.load(scene); W, H = spec['size']
        vp = self.vp or (int(W * 0.5) // 2 * 2, int(H * 0.5) // 2 * 2)
        before = dict(R.STATS); t0 = time.time(); page = self._page(scene, vp); key = scene_key(scene, spec)
        if self.fresh and self.first_scene == scene: pass
        elif getattr(self, 'film_key', None) != key:
            self.rev += 1
            try: page.evaluate(R.LOAD_JS, R.scene_url(scene, self.rev))
            except Exception: self.page.close(); self.page = None; self.film_key = None; raise
        self.film_key = key; self.png_key = None; log(R._load_log(t0, before) + f' | player {self.pkey[0]}')
        page.set_viewport_size({'width': W, 'height': H})
        page.evaluate("""() => { document.getElementById('stage').style.transform = 'none';
            document.querySelectorAll('body>div[style*="z-index: 2147483647"]').forEach(e => e.style.visibility = 'hidden'); }""")
        out = pathlib.Path(job['png_dir']); out.mkdir(parents=True, exist_ok=True); shas = []; t1 = time.time()
        try:
            for i, t in enumerate(job['times']):
                if cancelled(): raise Cancelled(f'client gone after {i} frames')
                page.evaluate('t => window.museFilm.renderTime(t)', t)
                b = page.screenshot(clip={'x': 0, 'y': 0, 'width': W, 'height': H}, type='png')
                (out / f'{i:04d}.png').write_bytes(b); shas.append(hashlib.sha256(b).hexdigest())
        finally:
            page.set_viewport_size({'width': vp[0], 'height': vp[1]})
            page.evaluate("""() => document.querySelectorAll('body>div[style*="z-index: 2147483647"]').forEach(e => e.style.visibility = '')""")
        log(f'{len(shas)} png frames (times) in {time.time() - t1:.1f}s')
        return {'sha': shas}

def client_gone(c):
    try:
        r, _, _ = select.select([c], [], [], 0)
        return bool(r) and c.recv(1, socket.MSG_PEEK) == b''
    except OSError: return True

def main():
    held = R._drop_render_locks()
    if held:
        print('review server REFUSED: started holding render lock fds', held, file=sys.stderr, flush=True); sys.exit(3)
    r = Renderer()
    srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); srv.bind(('127.0.0.1', 0)); srv.listen(8)
    pf = pathlib.Path(os.environ.get('MUSE_REVIEW_PORTFILE') or R.PORTFILE)
    pf.write_text(json.dumps({'port': srv.getsockname()[1], 'pid': os.getpid(), 'root': str(R.ROOT), 'lane': A.name,
                              'server': 'tools/review_serve.py', 'player': 'per job'}))
    print(f'review server [{A.name}] ready on port', srv.getsockname()[1], flush=True)
    while True:
        c, _ = srv.accept()
        with c:
            f = c.makefile('rw'); t = time.time()
            try:
                job = json.loads(f.readline())
                send = lambda m: (f.write(json.dumps(m) + '\n'), f.flush())
                fn = {'png': r.png, 'pngt': r.pngt}.get(job.get('kind'), r.render)
                info = fn(job, lambda s: send({'log': s}), lambda: client_gone(c))
                send({'done': True, 'info': info})
                print(time.strftime('%H:%M:%S'), A.name, 'job done', round(time.time() - t, 1), 's', job.get('scene'), flush=True)
            except Cancelled as e:
                print(time.strftime('%H:%M:%S'), A.name, 'CANCELLED', e, flush=True)
            except Exception as e:
                print(time.strftime('%H:%M:%S'), A.name, 'job error', repr(e)[:300], flush=True)
                try: f.write(json.dumps({'done': False, 'error': repr(e)}) + '\n'); f.flush()
                except Exception: pass

if __name__ == '__main__':
    main()
