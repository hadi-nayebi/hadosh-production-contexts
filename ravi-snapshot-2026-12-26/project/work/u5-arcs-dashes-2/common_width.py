"""U5-ARCS-DASHES-2 common-run width: GEN tube diameter 2*radius (spec) projected
on the v7 centreline/camera (GEN is the same segment rigidly rotated with the
camera path; rig refit deviation named). Samples inside the picture, alpha>0.05."""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'unit3-build'))
import check_screen_floors as C
arr = json.load(open(os.path.join(ROOT, 'unit5-build/spec/arrows.json')))
radius = arr['arcs']['common']['radius']
dump = C.load_dump(os.path.join(ROOT, 'unit5-build/dump'), 'v7', ['Common run'])
inv, fpx_unit = C._camera(dump)
j = dump['pos']['Common run']
mw, col, pres = dump['mw'][:, j], dump['col'][:, j], dump['pres'][:, j]
a = mw[:, :, 3]; b = a + mw[:, :, 2]
ts = np.linspace(0, 1, 17)
pts = a[:, None, :] + ts[None, :, None] * (b - a)[:, None, :]
px, valid = C.project(inv, fpx_unit, pts, 1280.0, 720.0)
rel = np.einsum('fij,fpj->fpi', inv[:, :3, :3], pts) + inv[:, None, :3, 3]
depth = -rel[:, :, 2]
inside = valid & (px[:, :, 0] >= 0) & (px[:, :, 0] <= 1280) & (px[:, :, 1] >= 0) & (px[:, :, 1] <= 720)
judged = inside & (col[:, 3] > 0.05)[:, None] & (depth > 0.1)
width = np.where(judged, 2 * radius * fpx_unit[:, None] * 1280.0 / depth, np.nan)
k = np.nanargmin(width); f, s = np.unravel_index(k, width.shape)
print('radius', radius, 'diameter', 2 * radius)
print('min width px', round(float(width[f, s]), 3), 'v7 frame', int(f + 1), 't', round(float(ts[s]), 3),
      'depth', round(float(depth[f, s]), 4))
print('frames below 1.5px', int((np.nanmin(width, axis=1) < 1.5).sum()),
      'of', int((col[:, 3] > 0.05).sum()))
for target in (1.5, 1.6):
    print('radius for', target, 'px at worst depth', round(target * depth[f, s] / (fpx_unit[f] * 1280) / 2, 7))
