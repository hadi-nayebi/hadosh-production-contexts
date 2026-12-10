"""Headless capture of the Muse scene player v2: scene JSON -> MP4 (+ audio mixed from the JSON's audio list).
The MP4 is only a recording of what player.html draws and plays; nothing is decided here.

usage: python capture2.py SCENE_JSON OUT.mp4 [--frames A B] [--chrome PATH] [--png-dir DIR] [--no-audio]
"""
import argparse, json, mimetypes, os, pathlib, subprocess
from urllib.parse import urlparse, unquote
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument('scene'); ap.add_argument('out')
ap.add_argument('--frames', nargs=2, type=int)
ap.add_argument('--chrome', default=os.environ.get('CHROME_BIN'))
ap.add_argument('--png-dir'); ap.add_argument('--no-audio', action='store_true')
ap.add_argument('--crf', default='12')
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

def audio_args(base=1):
    """Mix the scene's audio list exactly as the JSON times it."""
    clips = spec.get('audio') or []
    if not clips or a.no_audio: return [], None
    ins, parts = [], []
    for i, c in enumerate(clips):
        src = (scene.parent / spec['assets'][c['asset']]['src']).resolve()
        ins += ['-i', str(src)]
        d0, d1 = c['time']; s0 = c.get('sourceStart', 0)
        parts.append(f"[{i+base}:a]aresample=48000,{'pan=stereo|c0=c0|c1=c0' if mono(src) else 'aformat=channel_layouts=stereo'},atrim={s0}:{s0 + d1 - d0},asetpts=PTS-STARTPTS,volume={c.get('gain', 1)},adelay={int(round(d0*48000))}S:all=1[a{i}]")
    mix = ''.join(f'[a{i}]' for i in range(len(clips)))
    parts.append(f"{mix}amix=inputs={len(clips)}:normalize=0:duration=longest,atrim=0:{spec['duration']}[aout]")
    return ins, ';'.join(parts)

if a.audio_only:
    ins, flt = audio_args(0)
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', flt, '-map', '[aout]', '-c:a', 'pcm_s16le', a.audio_only], check=True)
    raise SystemExit(0)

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
    fps = info['fps']
    ain, afilter = audio_args() if not a.frames else ([], None)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(fps), '-i', '-'] + ain
    if afilter: cmd += ['-filter_complex', afilter, '-map', '0:v', '-map', '[aout]', '-c:a', 'aac', '-b:a', '192k']
    cmd += ['-c:v', 'libx264', '-crf', a.crf, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
            '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-movflags', '+faststart', a.out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    stage = page.locator('#stage')
    for f in range(f0, f1 + 1):
        page.evaluate('f => window.museFilm.renderFrame(f)', f)
        png = page.screenshot(clip={'x': 0, 'y': 0, 'width': W, 'height': H}, type='png')
        if a.png_dir:
            pathlib.Path(a.png_dir).mkdir(parents=True, exist_ok=True)
            (pathlib.Path(a.png_dir) / f'{f:05d}.png').write_bytes(png)
        ff.stdin.write(png)
    ff.stdin.close(); ff.wait(); b.close()
    if errors: raise SystemExit('page errors: ' + '; '.join(errors))
print('captured', f0, f1, '->', a.out)
