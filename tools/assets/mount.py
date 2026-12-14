"""Mount Blender renders into the asset layer: PNG -> WebP (quality 90, alpha kept), anchors -> units/.
Usage: mount.py u3 [RENDER_ROOT]   (default render root /home/claude/q4/render)
The round-3 u2city plates were retired in round 4: the 75-96 s city is now built in 3D in units/u2.
The anchors files record where the Blender camera projects each object; the coordinates the units use were
copied from them into units/*/unit.json by hand, and each node's why names its plate."""
import json, os, shutil, sys, glob
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
R = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/q4/render'
def webp(src, dst, q=90):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im = Image.open(src); im = im.convert('RGBA') if im.mode in ('RGBA', 'LA', 'P') else im.convert('RGB')
    im.save(dst, 'WEBP', quality=q, method=5)
g = sys.argv[1]; done = []
if g == 'u3':
    for nm in ['win', 'paper', 'cards', 'top'] + [f'tower{k}' for k in range(7)]:
        webp(f'{R}/u3/{nm}.png', f'{ROOT}/assets/u3/{nm}.webp'); shutil.copy(f'{R}/u3/{nm}_anchors.json', f'{ROOT}/units/u3/{nm}_anchors.json')
print('mounted', g)
