"""U1-TRAY-SPARSE plain-Python proof (no Blender).
Original: 'B008 | Tray • drop' keyed on every frame 1186–1244 (59 Bezier keys x 6 channels = 354 keys).
Measured from the stored keys: location Z is exactly two cubic pieces joined at f1208 (fit residual 7e-7 u, C0/C1
continuous at the join), rotation Y is exactly one quadratic (residual 1e-9 rad), location X/Y and rotation X/Z never change.
Rig: Z = 3 Bezier keys (1186, 1208, 1244), rotation Y = 2 Bezier keys (1186, 1244), handles at 1/3 of each interval with the
measured slopes (exact Hermite = the same cubic), 4 constant channels deleted and their values set on the object.
Proof: every frame 1..1356, tray origin and 8 rim points (±0.35 u) projected through the stored Unit 1 camera,
stored pose vs sparse pose, max difference <= 0.05 px. Writes tray-sparse-keys.json; prints TRAY PROOF PASS/FAIL."""
import json, sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from proofkit import eval_fcurve, euler_xyz_matrix, project

OBJ = 'B008 | Tray • drop'; J = 1208.0; F0 = 1186.0; F1 = 1244.0
TOL_PX = 0.05


def keys_from_poly(pieces):
    """pieces: [(xa, xb, poly coeffs in (x - xa))]; returns Bezier keys [x,y,2,hlx,hly,hrx,hry,0] with exact Hermite handles."""
    # knots: x, y, slope arriving (left), slope leaving (right)
    knots = []
    for i, (xa, xb, p) in enumerate(pieces):
        dp = np.polyder(p); L = xb - xa
        if i == 0:
            knots.append([xa, np.polyval(p, 0), np.polyval(dp, 0), np.polyval(dp, 0)])
        else:
            knots[-1][3] = np.polyval(dp, 0)  # leaving slope from this piece; y kept from previous piece (C0 ≤2e-7)
        knots.append([xb, np.polyval(p, L), np.polyval(dp, L), np.polyval(dp, L)])
    keys = []
    for i, (x, y, sl, sr) in enumerate(knots):
        hl = (x - knots[i - 1][0]) / 3 if i > 0 else 1.0
        hr = (knots[i + 1][0] - x) / 3 if i < len(knots) - 1 else 1.0
        keys.append([float(x), float(y), 2, float(x - hl), float(y - sl * hl), float(x + hr), float(y + sr * hr), 0])
    return keys


def main():
    d = json.load(open(os.path.join(HERE, 'keys-FIX1-camrig.json')))
    A = {(c['path'], c['index']): c['keys'] for c in d['actions'][OBJ + 'Action']}
    cam = {(c['path'], c['index']): c['keys'] for c in d['actions']['Camera | Wide → TrayAction']}
    f = np.array([k[0] for k in A[('location', 2)]]); z = np.array([k[1] for k in A[('location', 2)]])
    r = np.array([k[1] for k in A[('rotation_euler', 1)]])
    assert f[0] == F0 and f[-1] == F1 and len(f) == 59
    const = {p: A[p][0][1] for p in [('location', 0), ('location', 1), ('rotation_euler', 0), ('rotation_euler', 2)]}
    for p, v in const.items():
        assert max(abs(k[1] - v) for k in A[p]) < 1e-7, p
    m1 = f <= J; m2 = f >= J
    p1 = np.polyfit(f[m1] - F0, z[m1], 3); p2 = np.polyfit(f[m2] - J, z[m2], 3)
    pr = np.polyfit(f - F0, r, 2)
    zk = keys_from_poly([(F0, J, p1), (J, F1, p2)])
    rk = keys_from_poly([(F0, F1, pr)])
    # pin the end values to the stored keys exactly (hold value after the drop)
    zk[0][1] = z[0]; zk[-1][1] = z[-1]; rk[0][1] = r[0]; rk[-1][1] = r[-1]
    rim = np.array([[0, 0, 0]] + [[sx * .35, sy * .35, 0] for sx in (-1, 0, 1) for sy in (-1, 0, 1) if sx or sy], float)
    worst = (0, None); wz = 0; wr = 0
    for fr in range(1, 1357):
        cl = np.array([eval_fcurve(cam[('location', i)], fr) for i in range(3)])
        R = euler_xyz_matrix([eval_fcurve(cam[('rotation_euler', i)], fr) for i in range(3)])
        def pose(zv, rv):
            M = euler_xyz_matrix([const[('rotation_euler', 0)], rv, const[('rotation_euler', 2)]])
            o = np.array([const[('location', 0)], const[('location', 1)], zv])
            return rim @ M.T + o
        z0 = eval_fcurve(A[('location', 2)], fr); r0 = eval_fcurve(A[('rotation_euler', 1)], fr)
        z1 = eval_fcurve(zk, fr); r1 = eval_fcurve(rk, fr)
        wz = max(wz, abs(z0 - z1)); wr = max(wr, abs(r0 - r1))
        pa, da = project(R, cl, pose(z0, r0)); pb, db = project(R, cl, pose(z1, r1))
        ok = (da > 0.1) & (pa[:, 0] > -100) & (pa[:, 0] < 1380) & (pa[:, 1] > -100) & (pa[:, 1] < 820)
        if ok.any():
            e = np.abs(pa[ok] - pb[ok]).max()
            if e > worst[0]:
                worst = (e, fr)
    print('Z keys %d (was 59) worst dz %.2e u; rotY keys %d (was 59) worst %.2e rad; worst px %.6f at f%s'
          % (len(zk), wz, len(rk), wr, worst[0], worst[1]))
    ok = worst[0] <= TOL_PX
    json.dump({'job': 'U1-TRAY-SPARSE', 'object': OBJ, 'z_keys': zk, 'rot_y_keys': rk,
               'const': {'%s[%d]' % p: v for p, v in const.items()}, 'worst_px': worst[0], 'worst_frame': worst[1],
               'worst_dz': wz, 'worst_drot': wr, 'stored_keys_replaced': 354, 'new_keys': len(zk) + len(rk)},
              open(os.path.join(HERE, 'tray-sparse-keys.json'), 'w'), indent=1)
    print('TRAY PROOF PASS' if ok else 'TRAY PROOF FAIL'); sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
