"""U1-CAM-RIG plain-Python proof (no Blender).
Original: 'Camera | Wide → Tray' keyed on every frame 1300–1357 (58 linear keys x 6 channels) from
  cam = lerp(START, END, u(s)), rotation = look-at lerp(LOOK, TARGET, u(s)), s = frame - 1300  (cut13 choreography.set_camera, +92 retime).
Rig: one eased scalar 'dolly' on the controller empty, keyed sparsely (exact Hermite Bezier keys);
  camera Follow Path (fixed position) on straight rail START→END, aim empty Follow Path on rail LOOK→TARGET,
  both offset factors driven by 'dolly' (AVERAGE driver, no Python), camera Track To aim (-Z, up Y).
Proof: every frame 1..1357, project every object's world position (dump-FIX1) in front of the camera and within
  the frame (+100 px margin) through the stored camera and through the rig; max pixel difference must be <= 0.05 px.
Writes cam-rig-keys.json (the sparse keys the apply script writes) and prints CAM RIG PROOF PASS/FAIL."""
import json, sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from proofkit import eval_fcurve, hermite_keys, track_matrix, euler_xyz_matrix, project

START = np.array([0, -11, 8.30]); LOOK = np.array([0, 0, 1.2])
END = np.array([.1, -.74, 5.05]); TARGET = np.array([.1, -.66, .08])
F0 = 1300  # retimed first key (cut13 1208 + 92), verified against stored keys to 1e-6
TOL_PX = 0.05


def u_of(f):
    s = f - F0; x = max(0.0, s / 115); ph = min(1.0, max(0.0, s / 56))
    return (x * x * (3 - 2 * x)) * .46 + x * .54 - .54 * x * (1 - ph) ** 3


def du_of(f, h=1e-4):
    if f <= F0:
        return 0.0
    return (u_of(f + h) - u_of(f - h)) / (2 * h) if f != F0 + 56 else (u_of(f) - u_of(f - h)) / h


def main():
    keys = json.load(open(os.path.join(HERE, 'keys-FIX1-camrig.json')))
    dump = json.load(open(os.path.join(HERE, '..', 'unit1-inventory', 'inv_method', 'dump-FIX1.json')))
    cv = {(c['path'], c['index']): c['keys'] for c in keys['actions']['Camera | Wide → TrayAction']}
    objs = dump['objects'] if isinstance(dump['objects'], list) else list(dump['objects'].values())
    pts = np.array([o['world_loc'] for o in objs if o.get('world_loc') and o['type'] != 'CAMERA'])
    best = None
    for frames in ([F0, F0 + 14, F0 + 28, F0 + 42, F0 + 56, F0 + 57],
                   [F0, F0 + 8, F0 + 16, F0 + 24, F0 + 32, F0 + 40, F0 + 48, F0 + 56, F0 + 57],
                   [F0, F0 + 7, F0 + 14, F0 + 21, F0 + 28, F0 + 35, F0 + 42, F0 + 49, F0 + 56, F0 + 57]):
        uk = hermite_keys(u_of, du_of, frames)
        worst = (0, None); worst_u = 0
        for f in range(1, 1358):
            loc0 = np.array([eval_fcurve(cv[('location', i)], f) for i in range(3)])
            rot0 = np.array([eval_fcurve(cv[('rotation_euler', i)], f) for i in range(3)])
            R0 = euler_xyz_matrix(rot0)
            u = eval_fcurve(uk, f)
            worst_u = max(worst_u, abs(u - u_of(f)))
            cam = START + (END - START) * u; aim = LOOK + (TARGET - LOOK) * u
            R1 = track_matrix(cam, aim)
            p0, d0 = project(R0, loc0, pts); p1, d1 = project(R1, cam, pts)
            ok = (d0 > 0.1) & (p0[:, 0] > -100) & (p0[:, 0] < 1380) & (p0[:, 1] > -100) & (p0[:, 1] < 820)
            if ok.any():
                e = np.abs(p0[ok] - p1[ok]).max()
                if e > worst[0]:
                    worst = (e, f)
        print('keys', len(frames), 'worst px %.5f at f%s' % worst, 'worst u %.2e' % worst_u)
        if worst[0] <= TOL_PX and best is None:
            best = (frames, uk, worst, worst_u)
    if best is None:
        print('CAM RIG PROOF FAIL'); sys.exit(1)
    frames, uk, worst, worst_u = best
    # hand-off: last frame of Unit 1 (1356) and the key frame 1357 equal the stored camera (Unit 2 continues from here)
    end_err = abs(eval_fcurve(uk, 1357) - u_of(1357))
    json.dump({'job': 'U1-CAM-RIG', 'dolly_keys': uk, 'START': START.tolist(), 'END': END.tolist(),
               'LOOK': LOOK.tolist(), 'TARGET': TARGET.tolist(), 'worst_px': worst[0], 'worst_frame': worst[1],
               'worst_u': worst_u, 'n_points': int(len(pts)), 'frames_checked': [1, 1357],
               'stored_keys_replaced': 6 * 58},
              open(os.path.join(HERE, 'cam-rig-keys.json'), 'w'), indent=1)
    print('chosen keys', frames, 'worst px %.5f f%s' % worst, 'u end err %.1e' % end_err, 'points', len(pts))
    print('CAM RIG PROOF PASS')


if __name__ == '__main__':
    main()
