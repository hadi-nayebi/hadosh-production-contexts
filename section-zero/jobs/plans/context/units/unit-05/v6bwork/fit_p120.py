#!/usr/bin/env python3
"""v6b P120 camera match (fix round 1, fresh_check_v6_independent.md OFF P120). Fits ONE pinhole camera (rotation,
position, focal) so our 3D speed arrows (data_u05_v6.json vec = size,history,speed x scale, origin at 0) project onto
the speed print's arrows (cut frame 321.3 s, ref/speed_photo_cut321.jpg, 1280x713): origin pixel = 3D origin,
tip pixels measured by hand on 3x gridded crops. Arrows are matched by colour = data 'film_word' (the print's tag).
Then each fitted 3D tip is moved to the closest point on the camera ray through its printed tip, so the rendered
arrows lie on the printed arrows exactly; the move per tip is recorded (fit_p120.json) = honest residual."""
import json, os, numpy as np
from scipy.optimize import least_squares
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.dirname(H)
D = json.load(open(os.path.join(U, 'v6work', 'data_u05_v6.json'))); S = D['scale']
W, Hh = 1280, 713
O_PX = (499, 239)
TIPS = {'runabout': (300, 97), 'speedboat': (478, 64), 'hovercraft': (563, 102), 'yacht': (637, 203), 'longship': (697, 214),
        'trireme': (776, 180), 'kayak': (430, 282), 'canoe': (458, 343), 'coracle': (450, 352), 'houseboat': (488, 446),
        'cutter': (495, 443), 'galleon': (818, 282), 'carrack': (855, 325)}
MATCH = os.environ.get('MATCH', 'film_word')
ent = {w[MATCH]: w for w in D['words']}
names = list(TIPS)
P = np.array([[ent[n]['size'] * S, ent[n]['history'] * S, ent[n]['speed'] * S] for n in names])
uv = np.array([TIPS[n] for n in names], float)
def rot(r):
    th = np.linalg.norm(r)
    if th < 1e-12: return np.eye(3)
    k = r / th; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K
def proj(x, X):
    R = rot(x[:3]); t = x[3:6]; f = x[6]
    Xc = (R @ X.T).T + t            # camera coords: +z forward (OpenCV), y down
    return np.c_[W / 2 + f * Xc[:, 0] / Xc[:, 2], Hh / 2 + f * Xc[:, 1] / Xc[:, 2]], Xc
def res(x):
    p, _ = proj(x, np.vstack([P, [0, 0, 0]])); tgt = np.vstack([uv, O_PX])
    w = np.ones(len(tgt)); w[-1] = 4.0
    return ((p - tgt) * w[:, None]).ravel()
best = None
for rx in np.linspace(-2.5, 2.5, 5):
    for ry in np.linspace(-2.5, 2.5, 5):
        for rz in np.linspace(-2.5, 2.5, 5):
            x0 = np.array([rx, ry, rz, 0, 0, 8, 900.])
            try: r = least_squares(res, x0, bounds=([-7, -7, -7, -50, -50, 1, 200], [7, 7, 7, 50, 50, 80, 6000]))
            except Exception: continue
            _, Xc = proj(r.x, P)
            if (Xc[:, 2] <= 0.2).any(): continue
            if best is None or r.cost < best.cost: best = r
x = best.x; p, Xc = proj(x, P); err = np.linalg.norm(p - uv, axis=1)
po, _ = proj(x, np.zeros((1, 3)))
R = rot(x[:3]); t = x[3:6]; f = x[6]
C = -R.T @ t                                  # camera centre in world
snapped = {}; moves = {}
for i, n in enumerate(names):
    u, v = uv[i]; d_c = np.array([(u - W / 2) / f, (v - Hh / 2) / f, 1.0]); d_w = R.T @ d_c; d_w /= np.linalg.norm(d_w)
    q = C + d_w * np.dot(P[i] - C, d_w); snapped[n] = q.tolist(); moves[n] = float(np.linalg.norm(q - P[i]))
# origin: also snap to its ray
u, v = O_PX; d_w = R.T @ np.array([(u - W / 2) / f, (v - Hh / 2) / f, 1.0]); d_w /= np.linalg.norm(d_w); O = C + d_w * np.dot(-C, d_w)
# blender camera: forward = R^T z, up = -(R^T y)
fwd = R.T @ np.array([0, 0, 1.]); up = -(R.T @ np.array([0, 1., 0]))
out = dict(names=names, tips_px=TIPS, origin_px=O_PX, fit_err_px={n: round(float(e), 1) for n, e in zip(names, err)}, fit_err_mean=round(float(err.mean()), 1),
           fit_err_max=round(float(err.max()), 1), origin_fit_px=po[0].round(1).tolist(), eye=C.tolist(), target=(C + fwd * 10).tolist(), up=up.tolist(), f_px=float(f),
           lens_mm=float(f * 36 / W), origin=O.tolist(), tips3d=snapped, tip_move=moves, len_mean=float(np.linalg.norm(P, axis=1).mean()),
           cols={n: ent[n]['col'] for n in names})
json.dump(out, open(os.path.join(H, 'fit_p120.json'), 'w'), indent=1)
print('cost', best.cost, 'mean err px', out['fit_err_mean'], 'max', out['fit_err_max'], 'origin fit', out['origin_fit_px'], 'lens', round(out['lens_mm'], 1))
print('tip moves (world units; mean arrow length %.2f):' % out['len_mean'], {k: round(v, 2) for k, v in moves.items()})
