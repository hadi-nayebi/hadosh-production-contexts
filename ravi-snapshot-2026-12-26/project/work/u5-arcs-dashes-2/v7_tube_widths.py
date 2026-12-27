"""U5-ARCS-DASHES-2: v7 unit-tube bend pieces (Common run, Glow run, Arc segment 32,
Mean shaft) measured directly: diameter = 2*xy column norm, centreline loc->loc+R.z,
width px = diameter*fpx/depth at centreline samples inside the picture, v7 camera.
GEN rebuilds the same world geometry rigidly rotated with the camera path, so these
widths carry to GEN up to the camera-rig refit deviation."""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'unit3-build'))
import check_screen_floors as C
meta = json.load(open(os.path.join(ROOT, 'unit5-build/dump/v7.json')))
keys = meta['keys']
names = ['Common run', 'Glow run | canoe', 'Glow run | houseboat', 'Arc | canoe 32',
         'Arc | houseboat 32', 'Mean • shaft']
dump = C.load_dump(os.path.join(ROOT, 'unit5-build/dump'), 'v7', names)
inv, fpx_unit = C._camera(dump)
W, H = 1280.0, 720.0
fpx = fpx_unit * W
for n in names:
    j = dump['pos'][n]
    mw, col, pres = dump['mw'][:, j], dump['col'][:, j], dump['pres'][:, j]
    scale = np.linalg.norm(mw[:, :, :3], axis=1)  # column norms
    drawn = (pres == 1) & (scale.max(axis=1) > 1e-3) & (col[:, 3] > 0.05)
    diam = 2 * scale[:, 0]
    a = mw[:, :, 3]
    b = a + mw[:, :, 2]
    ts = np.linspace(0, 1, 9)
    pts = a[:, None, :] + ts[None, :, None] * (b - a)[:, None, :]
    px, valid = C.project(inv, fpx_unit, pts, W, H)
    # depth: camera-space -z of each sample
    rel = np.einsum('fij,fpj->fpi', inv[:, :3, :3], pts) + inv[:, None, :3, 3]
    depth = -rel[:, :, 2]
    inside = valid & (px[:, :, 0] >= 0) & (px[:, :, 0] <= W) & (px[:, :, 1] >= 0) & (px[:, :, 1] <= H)
    width = np.where(inside & drawn[:, None] & (depth > 0.1), diam[:, None] * fpx[:, None] / depth, np.nan)
    if np.all(np.isnan(width)):
        print(n, 'no judged sample; drawn frames', int(drawn.sum()))
        continue
    k = np.nanargmin(width)
    f, s = np.unravel_index(k, width.shape)
    print(n, 'drawn', int(drawn.sum()), 'min width px', round(float(width[f, s]), 3),
          'at v7 frame', int(f + 1), 't', round(float(ts[s]), 3),
          'diameter', round(float(diam[f]), 6), 'depth', round(float(depth[f, s]), 4))
