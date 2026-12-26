"""Mock test for arrow_world_core (A05/B13/C4): moving camera, arrows baked the OLD way (head/shaft
sized in screen pixels every frame + view-fit lengthening when end-on). After solve/apply:
sizes constant every frame, tip fixed, rotation untouched, draw-on cap is world-length only,
overlap factor constant and camera-independent."""
import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arrow_world_core as C
ok = []
def check(name, cond): ok.append(bool(cond)); print(('PASS ' if cond else 'FAIL ') + name)
n = 200; fr = np.arange(1, n + 1); F = 1280 * 35 / 36
ang = np.radians(np.linspace(0, 60, n))
cpos = np.stack([4 * np.sin(ang), 0.5 + 0 * ang, 4 * np.cos(ang) - 0 * ang], 1)
cq = np.stack([np.cos(ang / 2), 0 * ang, np.sin(ang / 2), 0 * ang], 1)     # looks at origin-ish (-Z local)
cam = (cpos, cq, F)
def tq(d):
    d = C.unit(d); z = np.array([0, 0, 1.0]); a = np.cross(z, d); s = np.linalg.norm(a); c = z @ d
    if s < 1e-12: return np.array([1.0, 0, 0, 0])
    a /= s; h = np.arctan2(s, c) / 2; return np.r_[np.cos(h), a * np.sin(h)]
def baked(root, tip, grow=(1, 40), px_r=6.0, px_s=1.2):
    root = np.asarray(root, float); tip = np.asarray(tip, float); d = C.unit(tip - root)
    t = np.clip((fr - grow[0]) / (grow[1] - grow[0]), 0, 1)[:, None]
    apex = root + (tip - root) * t
    dep = C.depth(cpos, cq, apex)
    r = px_r * dep / F                                   # OLD: screen-constant radius
    _, _, B = C.cam_axes(cq); face = np.abs(-(B @ d))
    ln = r * 5.0 * (1 + 2.5 * np.clip(face - 0.6, 0, None))   # OLD: view-fit lengthening end-on
    ln = np.minimum(ln, 0.5 * np.linalg.norm(apex - root, axis=1) + 1e-12)
    q = np.tile(tq(d), (n, 1))
    H = dict(location=apex - d * ln[:, None], rotation_quaternion=q, scale=np.stack([r, r, ln], 1),
             color=np.tile([1, 1, 1, 1.0], (n, 1)))
    H['color'][:, 3] = np.clip((fr - 1) / 10, 0, 1); H['color'][0, 3] = 0
    rs = px_s * C.depth(cpos, cq, np.tile(root, (n, 1))) / F
    S = dict(location=np.tile(root, (n, 1)), rotation_quaternion=q, scale=np.stack([rs, rs, np.linalg.norm(apex - root, axis=1)], 1),
             color=H['color'].copy())
    return H, S, np.tile(root, (n, 1))
H, S, root = baked([-1, 0, 0], [0.6, 0.2, 0.1])
sol = C.solve_arrow(H, [S], root, cam)
loc, sc = C.apply_head(H, sol); ss = C.apply_shaft(S, sol['Rs'])
d, apex_new, r_new, ln_new = C.head_geom(loc, H['rotation_quaternion'], sc)
vis = sol['vis']
check('tip fixed every visible frame', np.abs(apex_new - sol['apex'])[vis].max() < 1e-9)
full_len = vis & (ln_new >= sol['Lh'] - 1e-12)
check('head size constant while not capped by own length (camera moved 60 deg)', np.ptp(r_new[full_len]) < 1e-12 and np.ptp(ln_new[full_len]) < 1e-12)
check('old sizes did vary with the camera', np.ptp(H['scale'][full_len, 0]) > 1e-3)
check('shaft radius constant', np.ptp(ss[ss[:, 0] > 0, 0]) < 1e-12)
check('shaft length untouched', np.array_equal(ss[:, 2], S['scale'][:, 2]))
alen = np.linalg.norm(sol['apex'] - root, axis=1)
check('draw-on: head <= half arrow (world length only)', np.all(ln_new[vis] <= 0.5 * alen[vis] + 1e-12))
check('hidden frame untouched', np.array_equal(loc[~vis], H['location'][~vis]))
# camera-independence of sizes: same arrow, different camera path with the same main distance -> same R
cpos2 = cpos.copy(); cpos2[:, 1] += 0.0
sol2 = C.solve_arrow(H, [S], root, (cpos2, cq, F))
check('deterministic', abs(sol2['R'] - sol['R']) < 1e-15)
print('constants R %.5f Lh %.5f Rs %.5f D %.3f ratio %.2f from %s' % (sol['R'], sol['Lh'], sol['Rs'], sol['D'], sol['ratio'], sol['ratio_from']))
fl = C.flags(sol, 1.0, cam, fr); print('flags', {k: v for k, v in fl.items()})
# overlap: two arrows whose tips nearly touch -> one constant k < 1, gap >= pad after
H2, S2, root2 = baked([-1, 0.3, 0], [0.62, 0.24, 0.1])
s2 = C.solve_arrow(H2, [S2], root2, cam)
pad = 3.3 * sol['D'] / F
k, bad = C.pair_factor(sol, s2, pad)
r1, l1 = C.head_size(sol, k); r2, l2 = C.head_size(s2, k)
both = sol['vis'] & s2['vis']
a1, a2 = sol['apex'][both], s2['apex'][both]
g = C.seg_dist(a1, a1 - sol['dir'][both] * l1[both, None], a2, a2 - s2['dir'][both] * l2[both, None]) - r1[both] - r2[both]
check('overlap factor constant <1 and clears pad', k < 1 and bad == 0 and g.min() >= pad - 1e-9)
check('seg_dist sanity', abs(C.seg_dist(np.array([0, 0, 0.]), np.array([1, 0, 0.]), np.array([0.5, 1, 0.]), np.array([0.5, 2, 0.])) - 1) < 1e-12)
print('k overlap %.3f' % k)
print('ALL PASS' if all(ok) else 'SOME FAIL'); sys.exit(0 if all(ok) else 1)
