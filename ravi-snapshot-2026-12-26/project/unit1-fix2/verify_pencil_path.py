"""U1-PENCIL-PATH plain-Python proof + spec writer (no Blender).

Stored (FIX1): 'B004 | Pencil • tip drives the stroke' (empty, child of 'B004 | Prompt card') has 85 Bezier keys on
location and rotation (f523-646): 2 approach keys, one key per stroke point (80, at f531+92i/79, location = the
stroke curve's point i exactly), 3 exit keys. Stroke 'B004 | A single idea' (POLY, 80 points, bevel mapping
RESOLUTION) reveals by bevel_factor_end, 2 LINEAR keys 531:0 -> 623:1.

Rig (kit/rigs.py stroke_follower):
  * one property ["draw"] on the stroke object, 2 LINEAR keys (531:0, 623:1) = the stored bevel keys;
  * bevel_factor_end <- driver AVERAGE(draw)  (mapping RESOLUTION unchanged => stroke picture identical);
  * pencil un-parented, Follow Path on the stroke curve (Fixed Position, Curve Radius on, Follow Curve off);
    offset_factor <- driver AVERAGE(draw) through a remap driver curve (9 Bezier keys): Follow Path measures by
    arc length, RESOLUTION by point index; the remap converts index fraction -> arc fraction of this polyline;
  * pencil own location = offset from the path point (approach/exit keys shifted by the constant path point,
    0 while drawing), rotation_euler[1] 7 keys (approach / flat / exit), rotation_euler[2] static 20 deg;
  * heading: pencil delta_rotation_euler[2] <- driver(draw), Generator  -25 deg * draw   (Rz(d)Rz(b) = Rz(b+d));
  * tilt: 'Cedar pencil' delta_rotation_euler[1] <- driver(draw), Built-in Function SIN amp -9 deg, phase pi
    (Ry(d)Ry(90) = Ry(90+d), about the tip) — the cut13 formulas  Y = -21 - 9 sin(pi u), Z = 20 - 25 u.
Proof: every frame 500..1120 (card visible to 1113): pencil tip and eraser end projected through the stored camera,
  new vs FIX1; tip vs stroke end (RESOLUTION) while drawing. Writes spec/u1-pencil-path.json.
"""
import json, os, sys, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
from proofkit import eval_fcurve as eval_list, euler_xyz_matrix, project, hermite_keys
import sparse_keys as sk

PEN = 'B004 | Pencil • tip drives the stroke'; STROKE = 'B004 | A single idea'; CARD = 'B004 | Prompt card'
CEDAR = 'Cedar pencil'; CAMN = 'Camera | Wide → Tray'
F_A, F_B = 531, 623
K_REMAP = 9
ERASER = 2.05        # Cedar pencil local z of the eraser end (Eraser mesh at z 1.938 + cap)
TOL_TIP_INK = 0.05   # px, pencil tip on the ink end while drawing
TOL_KEPT = 1e-3      # px, approach / exit / hold frames identical


def main():
    d = json.load(open(os.path.join(HERE, 'keys-FIX1-camrig.json')))
    A = lambda n: {(c['path'], c['index']): c['keys'] for c in d['actions'][n]}
    P = A(PEN + 'Action'); C = A(CARD + 'Action'); CAM = A(CAMN + 'Action'); B = A(STROKE + 'Action')
    o = d['objects']
    assert o[PEN]['parent'] == CARD and o[STROKE]['parent'] == CARD and o[CEDAR]['parent'] == PEN
    assert o[PEN]['parentinv'] == [1.0, 0, 0, 0, 0, 1.0, 0, 0, 0, 0, 1.0, 0, 0, 0, 0, 1.0]
    assert o[STROKE]['parentinv'] == o[PEN]['parentinv'] and o[STROKE]['loc'] == [0, 0, 0] and o[STROKE]['rot'] == [0, 0, 0]
    assert abs(o[CEDAR]['rot'][1] - math.pi / 2) < 1e-6
    sp = d['curves'][STROKE]['splines'][0]
    assert sp['type'] == 0 and sp['pntsu'] == 80 and set(sp['radius']) == {1.0}
    pts = np.array([p[:3] for p in sp['points']])
    bk = B[('bevel_factor_end', 0)]
    assert [(k[0], k[1], k[2]) for k in bk] == [(F_A, 0.0, 1), (F_B, 1.0, 1)]
    L = [P[('location', i)] for i in range(3)]; R = [P[('rotation_euler', i)] for i in range(3)]
    fr = [k[0] for k in L[0]]
    assert len(fr) == 85 and all(abs(fr[2 + i] - (F_A + 92 * i / 79)) < 1e-4 for i in range(80))
    assert np.abs(np.array([[L[c][2 + i][1] for c in range(3)] for i in range(80)]) - pts).max() == 0.0
    assert all(k[1] == 0.0 for k in R[0])

    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); acc = np.concatenate([[0], np.cumsum(seg)]); Lt = acc[-1]
    accf = acc / Lt

    def res_point(dv):
        x = min(max(dv, 0), 1) * 79; i = min(int(x), 78); t = x - i; return pts[i] + (pts[i + 1] - pts[i]) * t

    def arc_point(s):   # Blender anim_path: arc-length lookup, linear within a POLY segment
        s = min(max(s, 0), 1) * Lt; i = int(np.searchsorted(acc, s, side='right') - 1); i = min(max(i, 0), 78)
        return pts[i] + (pts[i + 1] - pts[i]) * ((s - acc[i]) / seg[i])

    def M_exact(dv):
        x = min(max(dv, 0), 1) * 79; i = min(int(x), 78); t = x - i; return accf[i] + (accf[i + 1] - accf[i]) * t

    def dM(dv, h=1 / 79):
        a, b = max(dv - h, 0), min(dv + h, 1); return (M_exact(b) - M_exact(a)) / (b - a)

    # ---- spec keys (kit dict format)
    draw_keys = [sk.key(F_A, 0.0, 'LINEAR'), sk.key(F_B, 1.0, 'LINEAR')]
    remap = [sk.key(k[0], k[1], 'BEZIER', hl=(k[3], k[4]), hr=(k[5], k[6])) for k in
             hermite_keys(M_exact, dM, list(np.linspace(0, 1, K_REMAP)))]
    remap[0]['hl'] = [sk.f32(-1 / 3 / (K_REMAP - 1)), remap[0]['co'][1]]
    remap[-1]['hr'] = [sk.f32(1 + 1 / 3 / (K_REMAP - 1)), remap[-1]['co'][1]]
    KEEP = [0, 1, 2, 81, 82, 83, 84]
    D_A, D_B = (F_B - F_A) / 3.0, (F_B - F_A) / 3.0

    def shifted(src, off_a, off_b):
        out = []
        for j in KEEP:
            k = src[j]; off = off_a if j <= 2 else off_b
            hl = (k[3], k[4] - off); hr = (k[5], k[6] - off)
            if j == 2: hr = (F_A + D_A, k[1] - off)     # flat while drawing
            if j == 81: hl = (F_B - D_B, k[1] - off)
            out.append(sk.key(k[0], k[1] - off, 'BEZIER', hl=hl, hr=hr))
        return out
    loc_keys = [shifted(L[c], pts[0][c], pts[-1][c]) for c in range(3)]
    dZ = lambda dv: -math.radians(25) * dv
    dY = lambda dv: -math.radians(9) * math.sin(math.pi * dv)
    roty_keys = shifted(R[1], 0.0, 0.0)
    rotz_static = math.radians(20)
    # rotation Z: approach keys = 20 deg, exit keys - dZ(1) = 20 deg -> static
    assert all(abs(R[2][j][1] - rotz_static) < 1e-6 for j in (0, 1, 2)) and all(abs(R[2][j][1] - dZ(1) - rotz_static) < 1e-6 for j in (81, 82, 83, 84))
    for c in range(2):   # x/y approach offsets are 0: drop leading zero keys (constant extrapolation holds 0)
        if all(abs(k['co'][1]) < 1e-9 and abs(k['hl'][1]) < 1e-9 and abs(k['hr'][1]) < 1e-9 for k in loc_keys[c][:3]):
            loc_keys[c] = loc_keys[c][2:]
    scale_keys = [[sk.key(k[0], k[1], 'BEZIER', hl=(k[3], k[4]), hr=(k[5], k[6])) for k in P[('scale', i)]] for i in range(3)]

    # ---- model
    def card(f):
        loc = [eval_list(C[('location', i)], f) for i in range(3)]; rot = [eval_list(C[('rotation_euler', i)], f) for i in range(3)]
        sc = [eval_list(C[('scale', i)], f) for i in range(3)]
        M = np.eye(4); M[:3, :3] = euler_xyz_matrix(rot) @ np.diag(sc); M[:3, 3] = loc; return M

    def cam(f):
        return (euler_xyz_matrix([eval_list(CAM[('rotation_euler', i)], f) for i in range(3)]),
                np.array([eval_list(CAM[('location', i)], f) for i in range(3)]))

    def Ry(a): return euler_xyz_matrix([0, a, 0])
    def Rz(a): return euler_xyz_matrix([0, 0, a])

    def old_pts(f):
        Mc = card(f); loc = np.array([eval_list(L[c], f) for c in range(3)])
        rot = [eval_list(R[c], f) for c in range(3)]; s = np.array([eval_list(P[('scale', i)], f) for i in range(3)])
        Mp = np.eye(4); Mp[:3, :3] = euler_xyz_matrix(rot) @ np.diag(s); Mp[:3, 3] = loc
        Mw = Mc @ Mp; Mced = Mw.copy(); Mced[:3, :3] = Mw[:3, :3] @ Ry(math.pi / 2)
        return (Mw @ [0, 0, 0, 1])[:3], (Mced @ [0, 0, ERASER, 1])[:3]

    def new_pts(f):
        dv = sk.eval_fcurve(draw_keys, f)
        vec = arc_point(sk.eval_fcurve(remap, dv))
        Mc = card(f)                                         # curve world = card world (identity local, parentinv)
        T = np.eye(4); T[:3, 3] = vec                        # Follow Path (radius 1, no follow): totmat = T(vec)
        own = np.array([sk.eval_fcurve(loc_keys[c], f) if loc_keys[c] else 0.0 for c in range(3)])
        s = np.array([sk.eval_fcurve(scale_keys[i], f) for i in range(3)])
        rotb = [0.0, sk.eval_fcurve(roty_keys, f), rotz_static]
        Mp = np.eye(4); Mp[:3, :3] = Rz(dZ(dv)) @ euler_xyz_matrix(rotb) @ np.diag(s); Mp[:3, 3] = own   # drot @ rot
        Mw = Mc @ T @ Mp
        Mced = Mw.copy(); Mced[:3, :3] = Mw[:3, :3] @ (Ry(dY(dv)) @ Ry(math.pi / 2))
        ink = (Mc @ np.append(res_point(sk.eval_fcurve(draw_keys, f)), 1))[:3]
        return (Mw @ [0, 0, 0, 1])[:3], (Mced @ [0, 0, ERASER, 1])[:3], ink

    rep = dict(tip_vs_old={}, eraser_vs_old={}, tip_vs_ink=0.0, kept_worst=0.0)
    worst = dict(tip=(0, None), er=(0, None), ink=(0, None), kept=(0, None))
    for f in range(500, 1121):
        Rc, lc = cam(f)
        t0, e0 = old_pts(f); t1, e1, ink = new_pts(f)
        p, _ = project(Rc, lc, np.array([t0, e0, t1, e1, ink]))
        et = np.abs(p[0] - p[2]).max(); ee = np.abs(p[1] - p[3]).max()
        if et > worst['tip'][0]: worst['tip'] = (et, f)
        if ee > worst['er'][0]: worst['er'] = (ee, f)
        if F_A <= f <= F_B:
            ei = np.abs(p[2] - p[4]).max()
            if ei > worst['ink'][0]: worst['ink'] = (ei, f)
        else:
            ek = max(et, ee)
            if ek > worst['kept'][0]: worst['kept'] = (ek, f)
    # FIX1's own tip-to-ink gap, for reference
    old_gap = 0.0
    for f in range(F_A, F_B + 1):
        Rc, lc = cam(f); t0, _ = old_pts(f); ink = (card(f) @ np.append(res_point((f - F_A) / 92), 1))[:3]
        p, _ = project(Rc, lc, np.array([t0, ink])); old_gap = max(old_gap, np.abs(p[0] - p[1]).max())
    nkeys_old = sum(len(P[(pth, i)]) for pth in ('location', 'rotation_euler', 'scale') for i in range(3)) + 2
    nkeys_new = sum(len(k) for k in loc_keys) + len(roty_keys) + sum(len(k) for k in scale_keys) + len(draw_keys)
    ok = worst['ink'][0] <= TOL_TIP_INK and worst['kept'][0] <= TOL_KEPT
    print('time keys %d -> %d (+%d remap keys on the driver curve: polyline geometry, not time)' % (nkeys_old, nkeys_new, len(remap)))
    print('tip on ink end worst %.4f px f%s (FIX1 own gap %.4f px)' % (worst['ink'][0], worst['ink'][1], old_gap))
    print('tip new vs FIX1 worst %.4f px f%s; eraser end new vs FIX1 worst %.4f px f%s' % (worst['tip'] + worst['er']))
    print('approach/exit/hold frames worst %.6f px f%s' % worst['kept'])
    spec = {
        'job': 'U1-PENCIL-PATH', 'kit': 'kit/rigs.py stroke_follower(scene, spec)',
        'replaces': {'anim.json channels': [[PEN, 'location', 0], [PEN, 'location', 1], [PEN, 'location', 2],
                     [PEN, 'rotation_euler', 1], [PEN, 'rotation_euler', 2], [PEN, 'scale', 0], [PEN, 'scale', 1],
                     [PEN, 'scale', 2], [STROKE + ' (curve data)', 'bevel_factor_end', 0]],
                     'layout.json': PEN + ' parent ' + CARD + ' -> none (Follow Path carries the card transform)'},
        'stroke': STROKE, 'pencil': PEN, 'tilt_child': CEDAR, 'card': CARD,
        'draw': {'prop': 'draw', 'keys': draw_keys, 'extrapolation': 'CONSTANT'},
        'bevel': {'mapping_end': 'RESOLUTION', 'remove_fcurve': 'bevel_factor_end'},
        'follow': {'use_fixed_location': True, 'use_curve_radius': True, 'use_curve_follow': False,
                   'remap_keys': remap, 'unparent': True},
        'pencil_channels': [
            {'path': 'location', 'index': c, 'keys': loc_keys[c]} for c in range(3) if loc_keys[c]] + [
            {'path': 'rotation_euler', 'index': 1, 'keys': roty_keys}] + [
            {'path': 'scale', 'index': i, 'keys': scale_keys[i]} for i in range(3)],
        'pencil_static': {'location': [0.0, 0.0, 0.0], 'rotation_euler': [0.0, None, rotz_static]},
        'heading': {'owner': PEN, 'path': 'delta_rotation_euler', 'index': 2, 'modifier': 'GENERATOR',
                    'coefficients': [0.0, -math.radians(25)]},
        'tilt': {'owner': CEDAR, 'path': 'delta_rotation_euler', 'index': 1, 'modifier': 'FNGENERATOR',
                 'function_type': 'SIN', 'amplitude': -math.radians(9), 'phase_multiplier': math.pi,
                 'phase_offset': 0.0, 'value_offset': 0.0},
        'proof': {'frames': [500, 1120], 'tip_on_ink_px': worst['ink'][0], 'fix1_tip_ink_gap_px': old_gap,
                  'tip_vs_fix1_px': worst['tip'][0], 'eraser_vs_fix1_px': worst['er'][0],
                  'kept_frames_px': worst['kept'][0], 'time_keys': [nkeys_old, nkeys_new], 'remap_keys': len(remap),
                  'pass': bool(ok)},
        'picture_change': 'pencil only, f532-622: tip moves onto the ink end (was up to %.3f px off); stroke identical' % old_gap,
    }
    os.makedirs(os.path.join(HERE, 'spec'), exist_ok=True)
    json.dump(spec, open(os.path.join(HERE, 'spec', 'u1-pencil-path.json'), 'w'), indent=1)
    print('PENCIL PROOF', 'PASS' if ok else 'FAIL')
    return ok


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
