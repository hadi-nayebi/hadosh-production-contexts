"""REFERENCE TEST ONLY - not used by any render or by the player.
Independent ffmpeg/numpy re-implementation of the scene mix, kept to cross-check compiler/v2/audio.js
(the one real mix). Use:  python tools/audio_mix_reference_ffmpeg.py SCENE_JSON - --audio-only REF.wav
then compare with  capture/capture2.py SCENE_JSON - --audio-only OUT.wav  (loudness should agree within 0.5 LU).
Known, expected differences: ffmpeg rounds clip starts to whole samples (Web Audio starts sub-sample
accurately), uses a different resampler for 24 kHz takes, and evaluates gainKeys per audio frame.
Original docstring follows.
"""
"""Headless capture of the Muse scene player v2: scene JSON -> MP4 (+ audio mixed from the JSON's audio list).
The MP4 is only a recording of what player.html draws and plays; nothing is decided here.

usage: python capture2.py SCENE_JSON OUT.mp4 [--frames A B] [--chrome PATH] [--png-dir DIR] [--no-audio]
       python capture2.py SCENE_JSON - --audio-only OUT.wav   (audio mix only; playwright not needed)

Audio clip fields (generic, same meaning as in player.html):
  asset, time:[a,b] (scene s), sourceStart (s into the asset), gain (linear),
  fadeIn / fadeOut (s, at the clip's start / end), fadeCurve ("equalPower" default = quarter-sine
  gain curve, ffmpeg afade curve=qsin; "linear" = ffmpeg curve=tri),
  gainKeys [[t, g], ...] (t in SCENE seconds, g linear; piecewise-linear, held flat before the
  first / after the last key; multiplied with gain and the fades).

Music bus (top-level "music", generic; IDENTICAL maths in player.html, see its header):
  music = {asset, gain (linear bed level), grid {bpm, beats_per_bar, beat_s, bar_s, downbeat_s, ...},
           edits [{bars:[a,b], at, pre_s?, xfade_beats?, cue? {out_from, in_s?}}], gainKeys? [[t,g],...] (bus level ride), fadeOut? {at, dur, curve}, duck? {...}}
  Segment k plays file time  fa - pre .. fb + post  placed so that bar a's downbeat is at timeline `at`
    (fa = downbeat_s + (a-1)*bar_s, fb = downbeat_s + b*bar_s; pre = pre_s, default half the crossfade into it;
     post = half the crossfade into the next segment, or to the end of the timeline for the last one).
  Joins: equal-power crossfade of xfade_beats*beat_s (of the incoming segment) centred on the join downbeat;
    gain curves = 64-point quarter-sine tables, linearly interpolated (exactly what Web Audio's
    setValueCurveAtTime does), outgoing = mirror of incoming.
  Envelope E(t), sampled at duck.rate_hz on t_i = i / rate_hz (0 .. duration) and linearly interpolated between
    samples (again exactly setValueCurveAtTime):  E = gain * gainKeys(t) * 10^(D(t)/20) * fadeOut(t)
    D(t) (sidechain-style auto-duck, dB): spans = time ranges of every clip in "audio" (duck.source "audio"),
      merged when the gap between them is < hold_s; per span [s,e]: 0 dB before s-preroll_s, linear in dB down to
      depth_db at s-preroll_s+attack_s, held to e, linear back to 0 dB at e+release_s; D = min over spans.
    fadeOut(t): 1 before at, quarter-sine sin(pi/2 * (at+dur-t)/dur) during, 0 after.
Master (top-level "master", generic): mix -> volume gain_db -> resample to 48k*oversample -> alimiter (limit =
  ceiling_db, attack_ms, release_ms, no auto-level, latency compensated) -> resample 48 kHz. Static gain = measured two-pass loudness
  normalisation (ITU-R BS.1770 / EBU R128); oversampled brick-wall limiter keeps true peak under the target.
  (The browser preview approximates the limiter with a DynamicsCompressor; this capture is the reference.)
"""
import argparse, atexit, json, mimetypes, os, pathlib, subprocess, tempfile, wave
import numpy as np
from urllib.parse import urlparse, unquote

ap = argparse.ArgumentParser()
ap.add_argument('scene'); ap.add_argument('out')
ap.add_argument('--frames', nargs=2, type=int)
ap.add_argument('--chrome', default=os.environ.get('CHROME_BIN'))
ap.add_argument('--png-dir'); ap.add_argument('--no-audio', action='store_true')
ap.add_argument('--crf', default='12')
ap.add_argument('--step', type=int, default=1, help='review mode: capture every Nth frame (output fps = fps/N)')
ap.add_argument('--jpeg', type=int, help='review mode: JPEG screenshots at this quality (faster than PNG)')
ap.add_argument('--audio-only', help='write only the JSON audio mix to this WAV and exit')
ap.add_argument('--only', help='comma list of frames: write PNGs to --png-dir only, no MP4')
a = ap.parse_args()

root = pathlib.Path(__file__).resolve().parent.parent  # .../system
scene = pathlib.Path(a.scene).resolve()
spec = json.loads(scene.read_text())
ORIGIN = 'http://scene.local'

def serve(route):
    path = unquote(urlparse(route.request.url).path).lstrip('/')
    f = (root / path).resolve()
    if (root in f.parents) and f.is_file():
        route.fulfill(status=200, body=f.read_bytes(), headers={'content-type': mimetypes.guess_type(str(f))[0] or 'application/octet-stream'})
    else:
        route.fulfill(status=404, body='not found')

def mono(f):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=channels', '-of', 'csv=p=0', str(f)])
    return int(out.strip()) == 1

def gain_expr(keys, d0):
    """gainKeys [[t,g],...] (scene time) -> ffmpeg volume expression in clip-local t (t + d0 = scene time)."""
    keys = sorted(keys); T = f"(t+{d0})"
    e = f"{keys[-1][1]}"
    for (t0, g0), (t1, g1) in reversed(list(zip(keys, keys[1:]))):
        e = f"if(lt({T},{t1}),{g0}+({g1}-{g0})*({T}-{t0})/{max(1e-6, t1 - t0)},{e})"
    return f"if(lt({T},{keys[0][0]}),{keys[0][1]},{e})"  # used inside '...' quotes, so commas need no escaping

SR = 48000

def eq_curve(up, n=64):
    """64-point quarter-sine gain table (Web Audio setValueCurveAtTime equivalent)."""
    x = np.arange(n) / (n - 1)
    return np.sin(np.pi / 2 * (x if up else 1 - x))

def curve_at(table, u):
    """value of a curve table at normalised position u (0..1), linear interpolation between table points."""
    return np.interp(np.clip(u, 0, 1) * (len(table) - 1), np.arange(len(table)), table)

def music_segments(m, dur):
    """[(timeline start, timeline end, file start, fade-in (t0,t1) or None, fade-out (t0,t1) or None)]
    edits[k].cue = {out_from, in_s?}: segment k-1 fades out from its downbeat out_from to 0 at edits[k].at, segment k
    fades in over in_s (default 0.01 s) centred on its `at` (CUE EDIT; same maths as audio.js musicSegments)."""
    g, E = m['grid'], m['edits']; out = []
    xf = [e.get('xfade_beats', 1) * g['beat_s'] for e in E]
    def win(k):
        e = E[k]
        if e.get('cue'): h = e['cue'].get('in_s', 0.01) / 2; return (e['at'] - h, e['at'] + h)
        return (e['at'] - xf[k] / 2, e['at'] + xf[k] / 2)
    for k, e in enumerate(E):
        a_, b_ = e['bars']; fa = g['downbeat_s'] + (a_ - 1) * g['bar_s']; fb = g['downbeat_s'] + b_ * g['bar_s']
        fin = win(k) if k else None
        pre = e.get('pre_s', e['at'] - fin[0] if k else 0.0)
        t0 = e['at'] - pre; t_join_end = e['at'] + (fb - fa)
        nx = E[k + 1] if k + 1 < len(E) else None
        fout = None if nx is None else (nx['cue']['out_from'], nx['at']) if nx.get('cue') else (t_join_end - xf[k + 1] / 2, t_join_end + xf[k + 1] / 2)
        t1 = fout[1] if fout else dur
        out.append((t0, t1, fa - pre, fin, fout))
    return out

def duck_spans(clips, hold):
    sp = sorted([c['time'][0], c['time'][1]] for c in clips)
    out = []
    for s0, s1 in sp:
        if out and s0 - out[-1][1] < hold: out[-1][1] = max(out[-1][1], s1)
        else: out.append([s0, s1])
    return out

def music_envelope(m, clips, dur):
    """(t_i, E_i): the bus gain envelope sampled at duck.rate_hz (see header)."""
    d = m.get('duck') or {}; rate = d.get('rate_hz', 100)
    t = np.arange(int(np.floor(dur * rate)) + 1) / rate
    D = np.zeros_like(t)
    if d:
        for s0, s1 in duck_spans([c for c in clips], d.get('hold_s', 0)):
            a0 = s0 - d['preroll_s']; a1 = a0 + d['attack_s']; r1 = s1 + d['release_s']
            v = np.where(t < a0, 0.0, np.where(t < a1, d['depth_db'] * (t - a0) / d['attack_s'],
                np.where(t <= s1, d['depth_db'], np.where(t < r1, d['depth_db'] * (1 - (t - s1) / d['release_s']), 0.0))))
            D = np.minimum(D, v)
    E = m.get('gain', 1.0) * 10 ** (D / 20)
    if m.get('gainKeys'): E = E * np.interp(t, [k[0] for k in m['gainKeys']], [k[1] for k in m['gainKeys']])
    fo = m.get('fadeOut')
    if fo:
        u = np.clip((fo['at'] + fo['dur'] - t) / fo['dur'], 0, 1)
        E = E * np.where(t < fo['at'], 1.0, np.sin(np.pi / 2 * u))
    return t, E

def music_bus(m, clips, dur):
    """render the music bus (float32 stereo, 48 kHz) exactly as the JSON describes it."""
    src = (scene.parent / spec['assets'][m['asset']]['src']).resolve()
    raw = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(src), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']), np.float32).reshape(-1, 2)
    N = int(round(dur * SR)); bus = np.zeros((N, 2), np.float32); up, dn = eq_curve(True), eq_curve(False)
    for t0, t1, f0, fin, fout in music_segments(m, dur):
        i0, i1 = max(0, int(round(t0 * SR))), min(N, int(round(t1 * SR)))
        j0 = int(round((f0 + (i0 / SR - t0)) * SR)); seg = raw[j0:j0 + (i1 - i0)]
        tt = (i0 + np.arange(len(seg))) / SR; gsg = np.ones(len(seg))
        if fin: gsg *= np.where(tt < fin[0], 0, curve_at(up, (tt - fin[0]) / (fin[1] - fin[0])))
        if fout: gsg *= np.where(tt > fout[1], 0, np.where(tt < fout[0], 1, curve_at(dn, (tt - fout[0]) / (fout[1] - fout[0]))))
        bus[i0:i0 + len(seg)] += seg * gsg[:, None].astype(np.float32)
    te, E = music_envelope(m, clips, dur)
    bus *= np.interp(np.arange(N) / SR, te, E)[:, None].astype(np.float32)
    return bus

def audio_args(base=1):
    """Mix the scene's audio list (+ the music bus, + master) exactly as the JSON describes it."""
    clips = spec.get('audio') or []
    if (not clips and not spec.get('music')) or a.no_audio: return [], None
    ins, parts = [], []
    for i, c in enumerate(clips):
        src = (scene.parent / spec['assets'][c['asset']]['src']).resolve()
        ins += ['-i', str(src)]
        d0, d1 = c['time']; s0 = c.get('sourceStart', 0)
        fl = [f"[{i+base}:a]aresample=48000", 'pan=stereo|c0=c0|c1=c0' if mono(src) else 'aformat=channel_layouts=stereo',
              f"atrim={s0}:{s0 + d1 - d0}", 'asetpts=PTS-STARTPTS', f"volume={c.get('gain', 1)}"]
        curve = 'tri' if c.get('fadeCurve') == 'linear' else 'qsin'
        if c.get('fadeIn'): fl.append(f"afade=t=in:st=0:d={c['fadeIn']}:curve={curve}")
        if c.get('fadeOut'): fl.append(f"afade=t=out:st={max(0, d1 - d0 - c['fadeOut'])}:d={c['fadeOut']}:curve={curve}")
        if c.get('gainKeys'): fl.append(f"volume='{gain_expr(c['gainKeys'], d0)}':eval=frame")
        fl.append(f"adelay={int(round(d0*48000))}S:all=1[a{i}]")
        parts.append(','.join(fl))
    n = len(clips)
    if spec.get('music'):
        bus = music_bus(spec['music'], clips, spec['duration'])
        tmp = tempfile.NamedTemporaryFile(suffix='.wav', delete=False, dir=os.environ.get('MUSE_AUDIO_TMP') or str(pathlib.Path(a.out if a.out != '-' else a.audio_only).resolve().parent)); tmp.close()
        atexit.register(os.unlink, tmp.name)
        with wave.open(tmp.name, 'wb') as w:   # 32-bit PCM keeps the bus lossless enough (-190 dB) for the mix
            w.setnchannels(2); w.setsampwidth(4); w.setframerate(SR)
            w.writeframes((np.clip(bus, -1, 1) * 2147483647).astype('<i4').tobytes())
        ins += ['-i', tmp.name]; parts.append(f"[{n + base}:a]aformat=sample_fmts=fltp:channel_layouts=stereo[a{n}]"); n += 1
    mix = ''.join(f'[a{i}]' for i in range(n))
    chain = f"{mix}amix=inputs={n}:normalize=0:duration=longest,atrim=0:{spec['duration']}"
    ms = spec.get('master')
    if ms:
        L = ms.get('limiter') or {}
        chain += f",volume={ms.get('gain_db', 0)}dB"
        if L:
            os_ = L.get('oversample', 4)
            chain += (f",aresample={SR * os_},alimiter=limit={10 ** (L['ceiling_db'] / 20):.6f}:attack={L.get('attack_ms', 5)}"
                      f":release={L.get('release_ms', 50)}:level=0:latency=1,aresample={SR}")
    parts.append(chain + '[aout]')
    return ins, ';'.join(parts)

if a.audio_only:
    ins, flt = audio_args(0)
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', flt, '-map', '[aout]', '-c:a', 'pcm_s24le', a.audio_only], check=True)
    raise SystemExit(0)

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=a.chrome, args=['--no-sandbox', '--disable-dev-shm-usage', '--force-color-profile=srgb', '--disable-gpu'])
    W, H = spec['size']
    page = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.route(ORIGIN + '/**', serve)
    page.goto(f'{ORIGIN}/compiler/v2/player.html?capture=1&scene=/{scene.relative_to(root).as_posix()}')
    page.wait_for_function('window.museReady || window.museError', timeout=180000)
    if page.evaluate('window.museError || null'): raise SystemExit('scene error: ' + page.evaluate('window.museError'))
    info = page.evaluate('window.museReady')
    if a.only:
        for f in map(int, a.only.split(',')):
            page.evaluate('f => window.museFilm.renderFrame(f)', f)
            pathlib.Path(a.png_dir).mkdir(parents=True, exist_ok=True)
            (pathlib.Path(a.png_dir) / f'{f:05d}.png').write_bytes(page.screenshot(clip={'x': 0, 'y': 0, 'width': W, 'height': H}, type='png'))
        b.close(); raise SystemExit(0)
    f0, f1 = a.frames or (0, info['frames'] - 1)
    fps = info['fps'] / a.step
    ain, afilter = audio_args() if not a.frames else ([], None)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', f'{fps:g}', '-i', '-'] + ain
    if afilter: cmd += ['-filter_complex', afilter, '-map', '0:v', '-map', '[aout]', '-c:a', 'aac', '-b:a', '192k']
    cmd += ['-c:v', 'libx264', '-crf', a.crf, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
            '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-movflags', '+faststart', a.out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    stage = page.locator('#stage')
    for f in range(f0, f1 + 1, a.step):
        page.evaluate('f => window.museFilm.renderFrame(f)', f)
        png = page.screenshot(clip={'x': 0, 'y': 0, 'width': W, 'height': H}, type='jpeg', quality=a.jpeg) if a.jpeg else page.screenshot(clip={'x': 0, 'y': 0, 'width': W, 'height': H}, type='png')
        if a.png_dir:
            pathlib.Path(a.png_dir).mkdir(parents=True, exist_ok=True)
            (pathlib.Path(a.png_dir) / f'{f:05d}.png').write_bytes(png)
        ff.stdin.write(png)
    ff.stdin.close(); ff.wait(); b.close()
    if errors: raise SystemExit('page errors: ' + '; '.join(errors))
print('captured', f0, f1, '->', a.out)
