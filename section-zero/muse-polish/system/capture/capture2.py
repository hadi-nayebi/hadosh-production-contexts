"""Headless capture of the Muse scene player v2: scene JSON -> MP4.
The MP4 is only a recording of what the player draws and plays; nothing is decided here.
  Picture: compiler/v2/player.html renders every frame (museFilm.renderFrame) and is screenshotted.
  Sound:   compiler/v2/audio.js renders the scene's whole mix offline (MuseAudio.renderOffline: the SAME
           Web Audio graph the live player plays: clips, fades, gain keys, music bus + duck, master gain and
           the true-peak limiter). This script holds no mix maths; it only copies the rendered WAV out of the
           page and muxes it.

usage: python capture2.py SCENE_JSON OUT.mp4 [--frames A B] [--chrome PATH] [--png-dir DIR] [--no-audio] [--voice MODE]
       python capture2.py SCENE_JSON - --audio-only OUT.wav [--audio-range A B]   (sound only, 32-bit float WAV)
Asset srcs may be relative to the scene or absolute local paths (measurement tools write such scenes).
"""
import argparse, base64, json, mimetypes, os, pathlib, subprocess, tempfile
from urllib.parse import urlparse, unquote, urlencode
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_include   # root + fragment scenes (generic includes)

ap = argparse.ArgumentParser()
ap.add_argument('scene'); ap.add_argument('out')
ap.add_argument('--frames', nargs=2, type=int)
ap.add_argument('--chrome', default=os.environ.get('CHROME_BIN') or ('/opt/hatch/bin/hatch-chromium-sandbox' if os.path.exists('/opt/hatch/bin/hatch-chromium-sandbox') else None))
ap.add_argument('--png-dir'); ap.add_argument('--no-audio', action='store_true')
ap.add_argument('--crf', default='12')
ap.add_argument('--step', type=int, default=1, help='review mode: capture every Nth frame (output fps = fps/N)')
ap.add_argument('--jpeg', type=int, help='review mode: JPEG screenshots at this quality (faster than PNG)')
ap.add_argument('--audio-only', help='write only the scene sound (rendered by audio.js) to this WAV and exit')
ap.add_argument('--audio-range', nargs=2, type=float, help='with --audio-only: scene seconds A B (default whole scene)')
ap.add_argument('--only', help='comma list of frames: write PNGs to --png-dir only, no MP4')
ap.add_argument('--voice', help="voice mode for sound and word pulses (scene voice_modes key, e.g. 'mixed'); default = the scene's default mode")
a = ap.parse_args()

root = pathlib.Path(__file__).resolve().parent.parent  # .../system
scene = pathlib.Path(a.scene).resolve()
spec = scene_include.load(scene)
ORIGIN = 'https://scene.local'   # https: AudioWorklet needs a secure context
# files the page may read: the system tree, the scene itself and the exact asset files it lists
allowed = set(scene_include.fragment_files(scene)) | {(scene.parent / v['src'].split('?')[0]).resolve() for v in (spec.get('assets') or {}).values() if isinstance(v, dict) and v.get('src')}
scene_url = '/' + (scene.relative_to(root).as_posix() if root in scene.parents else scene.as_posix().lstrip('/'))
AUDIO_PAGE = b'<!doctype html><meta charset="utf-8"><script src="/compiler/v2/player.js"></script><script src="/compiler/v2/audio.js"></script>'

def serve(route):
    path = unquote(urlparse(route.request.url).path)
    if path == '/__muse_audio.html':
        return route.fulfill(status=200, body=AUDIO_PAGE, headers={'content-type': 'text/html'})
    f = (root / path.lstrip('/')).resolve()
    if not ((root in f.parents and f.is_file()) or f in allowed):
        f = pathlib.Path(path).resolve()                       # absolute local path (allow-listed only)
    if ((root in f.parents) or f in allowed) and f.is_file():
        route.fulfill(status=200, body=f.read_bytes(), headers={'content-type': mimetypes.guess_type(str(f))[0] or 'application/octet-stream'})
    else:
        route.fulfill(status=404, body='not found')

def launch(p):
    b = p.chromium.launch(executable_path=a.chrome, args=['--no-sandbox', '--disable-dev-shm-usage', '--force-color-profile=srgb',
                                                          '--disable-gpu', '--autoplay-policy=no-user-gesture-required'])
    return b

def render_audio(b, wav_out, frm=None, to=None):
    """Have the player's audio.js render the mix offline; copy the WAV bytes out of the page."""
    page = b.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.route(ORIGIN + '/**', serve)
    page.goto(f'{ORIGIN}/__muse_audio.html', timeout=180000)
    n = page.evaluate("""async ([url, frm, to, voice]) => {
        const spec = await MuseScene.resolveIncludes(await (await fetch(url)).json(), url);
        const buf = await MuseAudio.renderOffline(spec, url, { from: frm ?? 0, to: to ?? spec.duration, voice: voice || undefined });
        window.__museWav = new Uint8Array(MuseAudio.wav(buf)); return window.__museWav.length; }""", [scene_url, frm, to, a.voice])
    CH = 3 << 20
    with open(wav_out, 'wb') as f:
        for o in range(0, n, CH):
            f.write(base64.b64decode(page.evaluate("""([o, n]) => { const u = window.__museWav.subarray(o, o + n);
                let s = ''; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
                return btoa(s); }""", [o, CH])))
    page.close()
    if errors: raise SystemExit('audio page errors: ' + '; '.join(errors))
    return wav_out

def has_audio():
    return bool(spec.get('audio') or spec.get('music')) and not a.no_audio

from playwright.sync_api import sync_playwright

if a.audio_only:
    with sync_playwright() as p:
        b = launch(p)
        r = a.audio_range or (None, None)
        render_audio(b, a.audio_only, *r); b.close()
    raise SystemExit(0)

with sync_playwright() as p:
    b = launch(p)
    W, H = spec['size']
    page = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.route(ORIGIN + '/**', serve)
    query = urlencode({'capture': 1, 'scene': scene_url, 'voice': a.voice or ''})
    page.goto(f'{ORIGIN}/compiler/v2/player.html?{query}', timeout=180000)
    page.wait_for_function('window.museReady || window.museError', timeout=900000)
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
    wav = None
    if has_audio() and not a.frames:
        tmpd = pathlib.Path(os.environ.get('MUSE_AUDIO_TMP') or pathlib.Path(a.out).resolve().parent)
        wav = tempfile.NamedTemporaryFile(suffix='.wav', delete=False, dir=str(tmpd)).name
        render_audio(b, wav)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', f'{fps:g}', '-i', '-']
    if wav: cmd += ['-i', wav, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k']
    cmd += ['-c:v', 'libx264', '-crf', a.crf, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
            '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-movflags', '+faststart', a.out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1 + 1, a.step):
        page.evaluate('f => window.museFilm.renderFrame(f)', f)
        png = page.screenshot(clip={'x': 0, 'y': 0, 'width': W, 'height': H}, type='jpeg', quality=a.jpeg) if a.jpeg else page.screenshot(clip={'x': 0, 'y': 0, 'width': W, 'height': H}, type='png')
        if a.png_dir:
            pathlib.Path(a.png_dir).mkdir(parents=True, exist_ok=True)
            (pathlib.Path(a.png_dir) / f'{f:05d}.png').write_bytes(png)
        ff.stdin.write(png)
    ff.stdin.close(); ff.wait(); b.close()
    if wav: os.unlink(wav)
    if errors: raise SystemExit('page errors: ' + '; '.join(errors))
print('captured', f0, f1, '->', a.out)
