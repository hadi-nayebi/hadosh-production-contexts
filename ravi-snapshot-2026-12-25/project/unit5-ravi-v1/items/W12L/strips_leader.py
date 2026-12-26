"""Before/after strips: top row Cut 16 (film frame 10157 + f - 1), bottom row v1 (same unit frame f, shifted by pauses). Labels = unit frame + word."""
import os, subprocess as sp, numpy as np
from PIL import Image, ImageDraw
P = os.path.expanduser('~/workspace/projects/section-zero-blender/'); W = P + 'unit5-ravi-v1/'
FILM = P + 'cut16-build/out/Direction-Units-01-06-Cut-16.mp4'; V1 = W + 'deliver/Unit-05-Ravi-v1.mp4'
shift = lambda f: 0 if f <= 821 else (6 if f <= 1439 else 10)
FIX = {'U5-12-speedboat-tag': [408, 409, 410, 411, 413, 417, 426], 'U5-14-houseboat-tag': [457, 458, 459, 460, 462, 466, 475]}
def grab(path, idx0):   # 0-based frame index
    r = sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', '%.5f' % ((idx0 + 0.5) / 30), '-i', path, '-vf', 'scale=400:-2', '-vframes', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    return Image.frombytes('RGB', (400, 226 if len(r.stdout) == 400*226*3 else 225), r.stdout)
os.makedirs(W + 'deliver/strips', exist_ok=True)
for name, fs in FIX.items():
    top = [grab(FILM, 10157 + f - 1) for f in fs]; bot = [grab(V1, f + shift(f) - 1) for f in fs]
    h = top[0].height; img = Image.new('RGB', (400 * len(fs), 2 * h + 40), 'white'); d = ImageDraw.Draw(img)
    for i, f in enumerate(fs):
        img.paste(top[i], (400 * i, 20)); img.paste(bot[i], (400 * i, 40 + h))
        d.text((400 * i + 6, 4), f'Cut 16  F{f}', fill='black'); d.text((400 * i + 6, 24 + h), f'v1  F{f} (out {f + shift(f)})', fill='black')
    img.save(W + f'deliver/strips/{name}.png'); print(name)
