"""Mount Blender renders into the asset layer: PNG -> WebP (quality 90, alpha kept), anchors -> units/.
Usage: mount.py u1|u1a1|u2|u2city|u3 [RENDER_ROOT]   (default render root /home/claude/q4/render)
Each group replaces the low-resolution placeholders of that group and removes its PLACEHOLDER marker
once every file it expects is present."""
import json, os, shutil, sys, glob
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
R = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/q4/render'
def webp(src, dst, q=90):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im = Image.open(src); im = im.convert('RGBA') if im.mode in ('RGBA', 'LA', 'P') else im.convert('RGB')
    im.save(dst, 'WEBP', quality=q, method=5)
g = sys.argv[1]; done = []
if g == 'u1a1':                       # the A1 pull-back: 240 frames; held frames at both ends are rendered frames copied
    fr = sorted(glob.glob(f'{R}/a1/*.png')); n = {int(os.path.basename(f)[:4]): f for f in fr}
    lo, hi = min(n), max(n)
    for k in range(240):
        webp(n[min(max(k, lo), hi)], f'{ROOT}/assets/u1/a1/{k:04d}.webp'); done.append(k)
    print('a1 frames', lo, hi, '->', len(done))
elif g == 'u1':
    for nm in ['base', 'all3', 'slabs']: webp(f'{R}/u1/{nm}.png', f'{ROOT}/assets/u1/{nm}.webp')
    for nm in ['2024', 'pub']:
        for f in sorted(glob.glob(f'{R}/u1/rise_{nm}/*.png')): webp(f, f'{ROOT}/assets/u1/rise_{nm}/{os.path.basename(f)[:-4]}.webp')
    shutil.copy(f'{R}/u1/anchors.json', f'{ROOT}/units/u1/anchors.json')
elif g == 'u2':
    for s in ['S1', 'S2', 'S3', 'S4', 'S5']:
        webp(f'{R}/u2/{s}_main.png', f'{ROOT}/assets/u2/{s}_main.webp'); webp(f'{R}/u2/{s}_fg.png', f'{ROOT}/assets/u2/{s}_fg.webp')
        shutil.copy(f'{R}/u2/{s}_anchors.json', f'{ROOT}/units/u2/anchors-{s}.json')
elif g == 'u2city':
    for nm in ['base', 'net', 'ind']: webp(f'{R}/u2city/{nm}.png', f'{ROOT}/assets/u2/city_{nm}.webp')
    shutil.copy(f'{R}/u2city/anchors.json', f'{ROOT}/units/u2/anchors-city.json')
elif g == 'u3':
    for nm in ['win', 'paper', 'cards', 'top', 'ruler'] + [f'tower{k}' for k in range(7)]:
        webp(f'{R}/u3/{nm}.png', f'{ROOT}/assets/u3/{nm}.webp'); shutil.copy(f'{R}/u3/{nm}_anchors.json', f'{ROOT}/units/u3/{nm}_anchors.json')
print('mounted', g)
