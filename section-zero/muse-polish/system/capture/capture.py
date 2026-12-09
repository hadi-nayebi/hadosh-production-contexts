"""Headless capture of the Muse scene compiler: scene JSON -> MP4.
The MP4 is only a recording of what compiler.html draws; nothing is decided here.

usage: python capture.py SCENE_JSON OUT.mp4 [--frames A B] [--chrome PATH]
                         [--audio FILE --audio-start SECONDS]
needs: Python + Playwright, a Chromium binary (CHROME_BIN or --chrome), FFmpeg.
Files are served to the page from the system/ directory through a request route,
so the page behaves exactly as when system/ is served over HTTP.
"""
import argparse, base64, mimetypes, os, pathlib, subprocess
from urllib.parse import urlparse, unquote
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument('scene'); ap.add_argument('out')
ap.add_argument('--frames', nargs=2, type=int)
ap.add_argument('--chrome', default=os.environ.get('CHROME_BIN'))
ap.add_argument('--audio'); ap.add_argument('--audio-start', type=float, default=0.0)
ap.add_argument('--crf', default='14')
a = ap.parse_args()

root = pathlib.Path(__file__).resolve().parent.parent          # .../system
scene = pathlib.Path(a.scene).resolve()
ORIGIN = 'http://scene.local'

def serve(route):
    path = unquote(urlparse(route.request.url).path).lstrip('/')
    f = (root / path).resolve()
    if root in f.parents and f.is_file():
        route.fulfill(status=200, body=f.read_bytes(),
                      headers={'content-type': mimetypes.guess_type(str(f))[0] or 'application/octet-stream'})
    else:
        route.fulfill(status=404, body='not found')

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=a.chrome, args=['--no-sandbox', '--disable-dev-shm-usage', '--force-color-profile=srgb'])
    page = b.new_page(viewport={'width': 1280, 'height': 900})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.route(ORIGIN + '/**', serve)
    page.goto(f'{ORIGIN}/compiler/compiler.html?scene=/{scene.relative_to(root).as_posix()}')
    info = page.evaluate('window.museReady')
    f0, f1 = a.frames or info['frames']
    fps = info['fps']
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(fps), '-i', '-']
    if a.audio:
        cmd += ['-ss', f'{a.audio_start:.6f}', '-i', a.audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '160k', '-shortest']
    cmd += ['-c:v', 'libx264', '-crf', a.crf, '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1 + 1):
        data = page.evaluate('f => { museCompiler.renderFrame(f); return museCompiler.canvas.toDataURL("image/png"); }', f)
        ff.stdin.write(base64.b64decode(data.split(',', 1)[1]))
    ff.stdin.close(); ff.wait(); b.close()
    if errors: raise SystemExit('page errors: ' + '; '.join(errors))
print('captured', f0, f1, '->', a.out)
