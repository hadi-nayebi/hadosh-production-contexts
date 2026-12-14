"""The city from above for 75-94 s (beats b11, b12), as layers the player adds together (review 2, blocker 5).

Source: tools/blender/u2_city.py, rendered from the player's own camera at 76.4 s (pos and target in its anchors.json),
2880x1620 = the frame at that moment at 1.5x, so the push to 91.6 s (1.25x closer) still draws at least 1:1.

Layers written to assets/u2/ (webp):
  city_base   the city by moonlight, drawn normally
  city_net1/2/3  the amber token network, split into three rings around the point under the hanging cube
              (weights sum to 1 everywhere, soft 200 px edges), so the light can spread outward street by street
  city_pool   the warm light of the hanging cube on the roofs below it
  city_ind    the industrial district lit cold blue
  every light layer is black where it adds nothing; the player draws it with blend 'lighter'
  python3 tools/assets/city_layers.py [render_dir]"""
import os, sys, json
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); os.chdir(ROOT)
SRC = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/q4/render/u2city2/'
A = json.load(open(os.path.join(SRC, 'anchors.json')))
def load(n): return np.asarray(Image.open(os.path.join(SRC, n + '.png')).convert('RGB')).astype(np.float32)
def save(a, n, q=90): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f'assets/u2/{n}.webp', quality=q, method=6)
def smooth(v): v = np.clip(v, 0, 1); return v * v * (3 - 2 * v)
save(load('base'), 'city_base', 92)
net = load('net'); H, W = net.shape[:2]
cx, cy = A['cube_base'][:2]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot(xx - cx, yy - cy)
w1 = 1 - smooth((r - 520) / 200); w3 = smooth((r - 1150) / 200); w2 = np.clip(1 - w1 - w3, 0, 1)
for k, wk in ((1, w1), (2, w2), (3, w3)): save(net * wk[..., None], f'city_net{k}')
save(net, 'city_net')   # the whole network, for the step on 'cognitive'
save(load('pool'), 'city_pool'); save(load('ind'), 'city_ind')
json.dump(A, open('tools/blender/u2_city_anchors.json', 'w'), indent=1)
print('city layers written', W, H, 'cube base at', cx, cy)
