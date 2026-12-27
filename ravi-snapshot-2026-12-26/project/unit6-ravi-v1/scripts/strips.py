"""Before/after strips: top Cut 16 (film frame 13232+f-1), bottom v1 (unit frame f mapped through the pauses)."""
import os, subprocess as sp
from PIL import Image, ImageDraw
P = os.path.expanduser('~/workspace/projects/section-zero-blender/'); W = P + 'unit6-ravi-v1/'
FILM = P + 'cut16-build/out/Direction-Units-01-06-Cut-16.mp4'; V1 = W + 'deliver/Unit-06-Ravi-v1.mp4'
m = lambda f: f if f <= 365 else (f + 17 if f <= 1613 else f + 6)
FIX = {'U6-04-id-labels-grow': [54, 58, 62, 66, 81], 'U6-07-role-labels-grow': [225, 229, 233, 270, 278],
 'U6-11-drums-glow-properties': [440, 455, 461, 475], 'U6-20-arrowheads-glow-directions': [970, 982, 988, 1002],
 'U6-21-transport-on-goods': [1050, 1056, 1063, 1070], 'U6-22-sport-on-sport': [1113, 1120, 1124, 1132],
 'U6-25-both-glow': [1230, 1241, 1247, 1261], 'U6-32-step-flare-direction': [1530, 1539, 1545, 1559],
 'U6-37-house-label-grow': [1913, 1917, 1921, 1925, 1940], 'U6-38-house-glow-live': [2010, 2017, 2023, 2037],
 'U6-41-average-glint': [2250, 2270, 2286, 2296]}
def grab(path, idx0):
    r = sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', '%.5f' % ((idx0 + 0.5) / 30), '-i', path, '-vf', 'scale=400:226', '-vframes', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    return Image.frombytes('RGB', (400, 226), r.stdout)
os.makedirs(W + 'deliver/strips', exist_ok=True)
for name, fs in FIX.items():
    top = [grab(FILM, 13232 + f - 1) for f in fs]; bot = [grab(V1, m(f) - 1) for f in fs]
    h = 226; img = Image.new('RGB', (400 * len(fs), 2 * h + 40), 'white'); d = ImageDraw.Draw(img)
    for i, f in enumerate(fs):
        img.paste(top[i], (400 * i, 20)); img.paste(bot[i], (400 * i, 40 + h))
        d.text((400 * i + 6, 4), f'Cut 16  F{f}', fill='black'); d.text((400 * i + 6, 24 + h), f'v1  F{f} (video {(m(f)-1)/30:.2f} s)', fill='black')
    img.save(W + f'deliver/strips/{name}.png'); print(name)
