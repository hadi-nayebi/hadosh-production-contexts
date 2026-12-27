"""U5-ARCS-DASHES-2 widths: projected line widths (px at 1280) for bend pieces,
camera location from spec/camera.json reference_path (GEN frame, rig fitted to it;
named approximation), fpx = lens/sensor*1280, width = diameter*fpx/depth with
depth <= euclidean distance, so euclidean gives a lower bound (conservative)."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S
cam = json.load(open(os.path.join(ROOT, 'unit5-build/spec/camera.json')))
arr = json.load(open(os.path.join(ROOT, 'unit5-build/spec/arrows.json')))
sets = json.load(open(os.path.join(ROOT, 'unit5-build/spec/sets.json')))
fpx = cam['data']['lens'] / cam['data']['sensor'] * 1280.0
loc = []
for i in range(3):
    curve = cam['reference_path']['keys']['location_%d' % i]
    loc.append(curve)
def campos(f):
    return np.array([S.eval_fcurve(loc[i], f) for i in range(3)])
print('fpx', round(fpx, 2))
far = np.array(sets['hubs']['Hub | distant']); local = np.array(sets['hubs']['Hub | local'])
print('hub distant', far.tolist(), 'hub local', local.tolist(), 'dist', round(float(np.linalg.norm(far-local)), 6))
# common run: segment FAR->local, frames 1814-2155, diameter 2*radius
com = arr['arcs']['common']; d = 2 * com['radius']
worst = (1e9, None)
for f in range(1814, 2156):
    c = campos(f)
    for t in np.linspace(0, 1, 41):
        p = far + t * (local - far)
        w = d * fpx / np.linalg.norm(p - c)
        if w < worst[0]: worst = (float(w), (f, round(float(t), 3), round(float(np.linalg.norm(p-c)), 4)))
print('common diameter', d, 'min width px', round(worst[0], 3), 'at frame/t/dist', worst[1],
      'radius for 1.5px at that dist', round(1.5 * worst[1][2] / fpx / 2, 7))
# arcs/glow: shaft_d at FAR end and at local hub, frames 1814-2155 / glow 1613-1654
for name, frames, pts in (('arc FAR end', range(1814, 2156), [far]),
                          ('arc local hub', range(1814, 2156), [local]),
                          ('glow near local', range(1613, 1655), [local])):
    dists = [float(np.linalg.norm(p - campos(f))) for f in frames for p in pts]
    print(name, 'camera dist min/max', round(min(dists), 4), round(max(dists), 4))
for it in arr['tip_arrows']['items']:
    dmax_far = max(float(np.linalg.norm(far - campos(f))) for f in range(1814, 2156))
    print('arc', it['id'], 'shaft_d', it['shaft_d'], 'width at FAR worst px',
          round(it['shaft_d'] * fpx / dmax_far, 3))
# mean shaft/head
m = arr['mean_arrow']
dists = [float(np.linalg.norm(local - campos(f))) for f in range(2446, 3381)]
print('mean shaft_d', m['shaft_d'], 'width at local worst px', round(m['shaft_d'] * fpx / max(dists), 3),
      'head_len', m['head_len'], 'head_base_d', m['head_base_d'])
