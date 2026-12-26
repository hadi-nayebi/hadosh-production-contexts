"""Mock test (no Blender) for b_u6_core: moving camera, objects built with the OLD build.py/stage.py formulas."""
import numpy as np, b_u6_core as K
F = 1280 * 35 / 36; n = 200; f = np.arange(n)
# camera: orbits 40 deg and dollies out
th = np.radians(40) * f / n; dist = 4 + 6 * f / n
C = np.stack([np.sin(th) * dist, -np.cos(th) * dist, 0.3 + 0 * f], 1)
def look(c):  # quaternion whose -Z looks at origin, +Y up-ish
    b = K.unit(c); x = K.unit(np.cross([0, 0, 1], b)); y = np.cross(b, x)
    m = np.stack([x, y, b], 1); w = np.sqrt(max(1e-12, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    return np.array([w, (m[2, 1] - m[1, 2]) / (4 * w), (m[0, 2] - m[2, 0]) / (4 * w), (m[1, 0] - m[0, 1]) / (4 * w)])
Q = np.array([look(c) for c in C]); B = K.back(Q)
assert np.allclose(B, K.unit(C), atol=1e-9)
ok = 0
# --- B7: old point radius u = r*depth/F, core toward camera
p = np.tile([0.3, 0.2, 0.1], (n, 1)); r = 6 + 2 * np.exp(-((f - 120) / 10.) ** 2)
u = r * K.depth(C, Q, p) / F; ss = np.stack([u] * 3, 1); cl = p + B * (u * .88)[:, None]; cs = ss * .44
vis = (f > 20) & (f < 180); alpha = np.clip((f - 20) / 10, 0, 1) * np.clip((180 - f) / 10, 0, 1)
nsl, nss, ncl, ncs, rep = K.b7_point(p, ss, cl, cs, vis, alpha, C, Q)
Dr = rep[0]['D_ref']; assert np.allclose(nss[vis, 0], (r * Dr / F)[vis]), 'world radius'
assert np.ptp(K.unit(ncl[vis] - p[vis]), 0).max() < 1e-12 and rep[0]['old_core_vs_camera_deg'] < 1e-4
assert np.array_equal(nss[~vis], ss[~vis]); ok += 1
px_old = (ss[vis, 0] / K.depth(C, Q, p)[vis]) * F; px_new = nss[vis, 0] / K.depth(C, Q, p)[vis] * F
print('B7 PASS: world radius const (pulse kept); px old', px_old.min().round(2), px_old.max().round(2), 'new', px_new.min().round(2), px_new.max().round(2))
# --- B8: vessel at screen(x,y,1.4), rotation A@pose@turn
def screen(i, x, y, z):
    L = K.qrot(Q[i], [1, 0, 0]); U = K.qrot(Q[i], [0, 1, 0]); return C[i] + (L * (x - 640) / F + U * (360 - y) / F - B[i]) * z
loc = np.array([screen(i, 1121, 345, 1.4) for i in f]); turn = .11 + .05 * np.sin(f * .1)
rot = K.qmul(Q, np.stack([np.cos(turn / 2), 0 * f, np.sin(turn / 2), 0 * f], 1)); sc = np.tile([.001] * 3, (n, 1))
M = np.zeros(3); vis2 = (f > 50) & (f < 190); al2 = vis2 * 1.0
parts = {'houseboat | rim': dict(loc=loc, rot=rot, scale=sc, vis=vis2), 'houseboat | gold': dict(loc=loc, rot=rot, scale=sc, vis=vis2 & (f > 55))}
new, rep8 = K.b8_vessel(parts, vis2, al2, C, Q, M)
nl = new['houseboat | rim']['loc'][vis2]; assert np.ptp(nl, 0).max() < 1e-9, 'world fixed'
assert np.allclose(new['houseboat | rim']['loc'][vis2 & (f > 55)], new['houseboat | gold']['loc'][vis2 & (f > 55)])
rel = K.qrot(K.qconj(Q[vis2]), nl - C[vis2]); assert np.ptp(rel, 0).max() > 1e-3, 'no longer rides camera'
r0 = rep8[0]['ref']; d_ref = K.depth(C[r0:r0+1], Q[r0:r0+1], M[None])[0]
assert abs(K.depth(C[r0:r0+1], Q[r0:r0+1], nl[:1])[0] - d_ref) < 1e-9; ok += 1
print('B8 PASS: vessel world-fixed at mean depth', round(d_ref, 3), 'k', round(rep8[0]['k'], 3), 'min depth', round(min(x['min_depth'] for x in rep8[0]['roles'].values()), 3))
# --- B12: old build.py travel model
Mv = np.array([0.1, 0.2, 0.3]); O1 = np.array([2.0, 6.0, 1.0]); delta = np.array([0.05, -0.02, 0.04]); factor = 9.0
t = np.linspace(0, 1, n); reach = np.clip((t - .3) / .4, 0, 1); reach = reach**3 * (10 + reach * (6 * reach - 15))
ratio = K.ratio(reach); prog = reach * ratio; scale = ratio * (K.WIDE / K.NEAR + (factor - K.WIDE / K.NEAR) * reach)
start = Mv + (O1 - Mv) * prog[:, None]; end = start + delta * scale[:, None]
sol = K.b12_solve(start, end, np.ones(n, bool))
assert sol['model_err'] < 1e-6 and abs(sol['factor'] - factor) < 1e-9
assert np.allclose(sol['reach'], reach[sol['i0']:sol['i1'] + 1], atol=1e-9)
endn = K.b12_map(sol, end[sol['i0']:sol['i1'] + 1]); sn = sol['s_new']
assert np.allclose(endn - sol['start_new'], delta * sn[:, None]), 'new end law'
assert np.allclose(sol['start_new'], sol['X'] + (Mv - sol['X']) * sn[:, None])
st_full = start.copy(); st_full[sol['i0']:sol['i1'] + 1] = sol['start_new']
step = np.linalg.norm(np.diff(st_full, axis=0), axis=1)
assert step.max() < 0.2 and np.linalg.norm(st_full[sol['i0'] - 1] - Mv) < 1e-12; ok += 1
print('B12 PASS: factor', factor, 'k range', sol['k'].min().round(3), sol['k'].max().round(3), 'old vs new tail max shift', np.linalg.norm(sol['start_new'] - sol['start_old'], axis=1).max().round(3))
print('ALL', ok, '/ 3 PASS')
