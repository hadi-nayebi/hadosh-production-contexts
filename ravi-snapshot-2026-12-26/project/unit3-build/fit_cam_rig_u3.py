"""U3-CAM-RIG authoring: Unit 3 camera dolly rig replacing the per-frame keyed camera.

v6's camera ('Camera | Wide -> Tray', no constraints) is 158 LINEAR keys per channel
(location + rotation_euler.x only, x=0.1 constant, no roll) in exactly TWO moves,
verified from the accepted evaluated dump (check_dump PASS, Dec 25 2026 19:27 EST):
move 1 frames 84-169 (top-down -> 30 deg tray view), hold 170-1303, move 2 frames
1304-1375 (camera rise), hold 1376-4084. No other pose change in 4084 frames
(element-diff on the dump camera matrix; 157 distinct poses).

Rig (Unit 2 U2-CAM-RIG pattern, kit/rigs.camera_dolly_rig curved variant; Blender 4.3
manual: Follow Path fixed position, Damped Track, driver F-curve remap): camera and
aim empties ride Bezier dolly-track curves fitted per leg (least squares to the
evaluated dump camera path / to the aim point where the view ray meets the tray plane
z=0.08, the Unit 2 convention) and concatenated at the shared tray-view pose, so the
path corner at the hold is exact. One eased 'dolly' controller property keys the
camera rail's arc-length fraction over both moves with a FLAT segment across the
1135-frame hold (zero slopes at both hold keys: the pose is exactly constant while
held, so no world point can drift on screen -- Hadi's screenshot #25); the aim rail's
offset factor is the same property through a remap driver curve; the camera
Damped-Tracks the aim (minimal rotation, no roll singularity at the top-down start).
Proof: check_cam_rig_u3.py, worst projected px vs the v6 evaluated dump, every frame.
Output: unit3-build/spec-camera-fill.json (the 13 camera rows of SPEC-FILL-MAP.md plus
object/data/moves/keys); spec/ files are U3-SPEC-FILL's, never edited here.
"""
import json, math, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import spec_eval as E  # noqa: E402
P = lambda *a: os.path.join(ROOT, *a)

F0, F1 = 1, 4084
MOVES = [(84, 169), (1304, 1375)]          # verified from the evaluated dump
NSEG = [12, 10]                              # Bezier segments per leg
TOL_PX = 0.05                              # Unit 1/2 rig tolerance
AIM_Z = 0.08                               # tray plane (Unit 2 convention)
CAM = 'Camera | Wide \u2192 Tray'

_ev = json.load(open(P('unit3-build/dump/v6.json')))
assert _ev['camera_key_exact'] == CAM and _ev['n_frames'] == F1, _ev['camera_key_exact']
_ci = _ev['keys'].index(CAM)
_mw = np.memmap(P('unit3-build/dump/v6.mw.f32'), dtype=np.float32, mode='r').reshape(F1, -1, 12)
_cam = np.asarray(_mw[:, _ci, :], float)
POS = _cam[:, [3, 7, 11]]
_fwd = -_cam.reshape(F1, 3, 4)[:, :, 2]
THETA = np.arctan2(_fwd[:, 1], -_fwd[:, 2])   # rotation_euler.x, the only rotation channel


def pose(t):
    """Dump camera pos + rot.x at fractional frame t (authored LINEAR keys: exact)."""
    t = min(max(float(t), F0), F1)
    x = t - 1.0                       # frame number -> array index
    i = min(int(math.floor(x)), F1 - 2)
    u = x - i
    return POS[i] * (1 - u) + POS[i + 1] * u, THETA[i] * (1 - u) + THETA[i + 1] * u


def aim_pt(t):
    """Where the view ray meets the tray plane z=AIM_Z (the aim empty's authored path)."""
    a, th = pose(t)
    return a + (a[2] - AIM_Z) / math.cos(th) * np.array([0, math.sin(th), -math.cos(th)])


def lsq_rail(fn, t0, t1, nseg, ns=581):
    """Bezier spline (points + tangents unknown, endpoints exact, C1 by construction)
    least-squares fitted to fn(t), t in [t0, t1]. Returns [{co, hl, hr}] (Unit 2 form)."""
    ts = np.linspace(t0, t1, ns); ss = (ts - t0) / (t1 - t0)
    Y = np.array([fn(t) for t in ts]); n = nseg
    A = np.zeros((ns, (n - 1) + (n + 1))); rhs = Y.copy()
    for r, s in enumerate(ss):
        x = min(s * n, n - 1e-12); i = int(x); u = x - i; mt = 1 - u
        B = np.array([mt ** 3, 3 * mt * mt * u, 3 * mt * u * u, u ** 3])
        for j, c in ((i, B[0] + B[1]), (i + 1, B[2] + B[3])):
            if j == 0:
                rhs[r] -= c * Y[0]
            elif j == n:
                rhs[r] -= c * Y[-1]
            else:
                A[r, j - 1] += c
        A[r, (n - 1) + i] += B[1] / (3 * n)
        A[r, (n - 1) + i + 1] += -B[2] / (3 * n)
    sol, *_ = np.linalg.lstsq(A, rhs, rcond=None)
    pts = [Y[0]] + [sol[j - 1] for j in range(1, n)] + [Y[-1]]
    tan = [sol[(n - 1) + j] for j in range(n + 1)]
    return [dict(co=pts[i].tolist(), hl=(pts[i] - tan[i] / (3 * n)).tolist(),
                 hr=(pts[i] + tan[i] / (3 * n)).tolist()) for i in range(n + 1)]


def _concat(leg1, leg2):
    """Two leg rails joined at the shared hold pose (corner: hl from leg 1, hr leg 2)."""
    joint = dict(co=leg1[-1]['co'], hl=leg1[-1]['hl'], hr=leg2[0]['hr'])
    return leg1[:-1] + [joint] + leg2[1:]


def _rail_speed(rail, s):
    """|d point / d s| at rail parameter s in [0,1] (segments equal in s)."""
    n = len(rail) - 1; x = min(max(s, 0.0), 1.0) * n; i = min(int(x), n - 1); u = x - i; mt = 1 - u
    p = [np.asarray(rail[i]['co'], float), np.asarray(rail[i]['hr'], float),
         np.asarray(rail[i + 1]['hl'], float), np.asarray(rail[i + 1]['co'], float)]
    d = 3 * mt * mt * (p[1] - p[0]) + 6 * mt * u * (p[2] - p[1]) + 3 * u * u * (p[3] - p[2])
    return float(np.linalg.norm(d) * n)


def _arclen_table(fn, t0, t1, ns=4001):
    """Dense samples of fn over [t0,t1] with cumulative arc length."""
    ts = np.linspace(t0, t1, ns)
    Y = np.array([fn(t) for t in ts])
    cum = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Y, axis=0), axis=1))])
    return ts, Y, cum


def _rail_by_arclen(fn, t0, t1, nseg):
    """Bezier rail fitted to fn's path parametrised by arc-length fraction, so spline
    points spread evenly along the path however eased the timing is (uniform-in-time
    knots left 0.4 mm residual where the ease bunches samples). Timing is carried by
    the dolly keys, not the rail."""
    ts, Y, cum = _arclen_table(fn, t0, t1)
    frac = cum / cum[-1]

    def fn_s(s):
        return np.array([np.interp(s, frac, Y[:, j]) for j in range(3)])

    return lsq_rail(fn_s, 0.0, 1.0, nseg), float(cum[-1])


_TABLES = {}


def _frac_at(fn, t0, t1, f):
    """Arc-length fraction of fn(t0..f) within fn(t0..t1)."""
    key = (id(fn), t0, t1)
    if key not in _TABLES:
        _TABLES[key] = _arclen_table(fn, t0, t1, ns=2001)
    ts, Y, cum = _TABLES[key]
    return float(np.interp(f, ts, cum) / cum[-1])


def _speed(fn, f):
    h = 0.25
    return float(np.linalg.norm(fn(f + h) - fn(f - h)) / (2 * h))


def _hermite_keys(fn, dfn, frames, flat=()):
    """Sparse Bezier keys through value+slope (handles at 1/3 interval: exact cubic
    Hermite). Frames in `flat` get zero slope both sides (exact hold)."""
    keys = []
    for i, f in enumerate(frames):
        y = fn(f)
        dy = 0.0 if f in flat else dfn(f)
        hl = (frames[i] - frames[i - 1]) / 3 if i > 0 else 1.0
        hr = (frames[i + 1] - frames[i]) / 3 if i < len(frames) - 1 else 1.0
        keys.append(dict(co=[float(f), float(y)], hl=[f - hl, y - dy * hl],
                         hr=[f + hr, y + dy * hr], ipo='BEZIER', h1='FREE', h2='FREE'))
    return keys


def build_rig():
    cam_fn = lambda t: pose(t)[0]
    cam_legs = [_rail_by_arclen(cam_fn, a, b, n) for (a, b), n in zip(MOVES, NSEG)]
    aim_legs = [_rail_by_arclen(aim_pt, a, b, n) for (a, b), n in zip(MOVES, NSEG)]
    cam_rail = _concat(cam_legs[0][0], cam_legs[1][0])
    aim_rail = _concat(aim_legs[0][0], aim_legs[1][0])
    cam_lens = [c[1] for c in cam_legs]; aim_lens = [c[1] for c in aim_legs]
    cam_total, aim_total = sum(cam_lens), sum(aim_lens)
    start, end = pose(MOVES[0][0])[0], pose(MOVES[1][1])[0]
    look, target = aim_pt(MOVES[0][0]), aim_pt(MOVES[1][1])

    def frac(fn, lens, total, f):
        (a0, a1), (b0, b1) = MOVES
        if f <= a1:
            return _frac_at(fn, a0, a1, max(f, a0)) * lens[0] / total
        if f >= b0:
            return (lens[0] + _frac_at(fn, b0, b1, min(f, b1)) * lens[1]) / total
        return lens[0] / total

    dolly = lambda f: frac(cam_fn, cam_lens, cam_total, f)
    aimf = lambda f: frac(aim_pt, aim_lens, aim_total, f)
    ddolly = lambda f: _speed(cam_fn, f) / cam_total

    def key_frames(a, b, step=2):
        ks = list(range(a, b + 1, step))
        if ks[-1] != b:
            ks.append(b)
        return ks

    frames = key_frames(*MOVES[0]) + key_frames(*MOVES[1])
    dolly_keys = _hermite_keys(dolly, ddolly, frames, flat=(MOVES[0][1], MOVES[1][0]))
    move_frames = list(range(MOVES[0][0], MOVES[0][1] + 1)) + \
        list(range(MOVES[1][0], MOVES[1][1] + 1))
    pairs = [(dolly(f), aimf(f)) for f in move_frames]
    remap = lambda x: float(np.interp(x, [p[0] for p in pairs], [p[1] for p in pairs]))

    def remap_deriv(x):
        f = float(np.interp(x, [p[0] for p in pairs], move_frames))
        return (_speed(aim_pt, f) / aim_total) / (_speed(cam_fn, f) / cam_total)

    # Interior remap keys sampled half a frame off the dolly keys: dolly at an integer
    # frame then never exactly equals a remap key x (float32 endpoint evaluation of
    # the driver curve returned NaN at one such coincidence, f122). Endpoints 0/1 are
    # exact (constant extrapolation returns the end key).
    xs = [0.0]
    for f in frames:
        x = dolly(f + 0.5)
        if xs[-1] < x < 1.0:
            xs.append(x)
    xs.append(1.0)
    remap_keys = _hermite_keys(remap, remap_deriv, xs)
    return dict(controller='Camera rig | controller', prop='dolly',
                start=start.tolist(), end=end.tolist(), look=look.tolist(),
                target=target.tolist(), track='TRACK_NEGATIVE_Z',
                constraint='DAMPED_TRACK', rail_resolution=64,
                camera_rail=cam_rail, aim_rail=aim_rail,
                dolly_keys=dolly_keys, aim_remap_keys=remap_keys)


def proof(rig, frames=None, lens=35.0, rig_lens=None):
    """Worst projected px, rig camera vs v6 evaluated dump camera, every object origin
    (Clear plates excluded) in front and within frame+100 px, frames 1-4084."""
    kidx = {n: i for i, n in enumerate(_ev['keys'])}
    idx = np.array([i for n, i in kidx.items()
                    if n != CAM and not n.startswith('Clear plate | ')])
    cam_spec = dict(rig=rig)
    worst, worst_f, npts = 0.0, None, 0
    for f in (frames or range(F0, F1 + 1)):
        A = np.eye(4); A[:3, :] = _cam[f - 1].reshape(3, 4)
        B = E.camera_rig_matrix(cam_spec, f)
        if not np.isfinite(B).all():
            return dict(worst_px=float('inf'), worst_frame=f, points=npts,
                        frames=[F0, F1], tol_px=TOL_PX)
        pts = np.stack([_mw[f - 1, idx, 3], _mw[f - 1, idx, 7], _mw[f - 1, idx, 11]],
                       1).astype(float)

        def proj(M, ln):
            rel = (np.linalg.inv(M) @ np.concatenate([pts, np.ones((len(pts), 1))], 1).T).T
            z = -rel[:, 2]; fpx = ln / 36.0 * 1280
            return np.stack([640 + fpx * rel[:, 0] / z, 360 - fpx * rel[:, 1] / z], 1), z

        p0, z0 = proj(A, lens); p1, _ = proj(B, lens if rig_lens is None else rig_lens)
        ok = (z0 > 0.1) & (p0[:, 0] > -100) & (p0[:, 0] < 1380) & \
            (p0[:, 1] > -100) & (p0[:, 1] < 820)
        if ok.any():
            npts = max(npts, int(ok.sum()))
            e = float(np.abs(p0[ok] - p1[ok]).max())
            if e > worst:
                worst, worst_f = e, f
    return dict(worst_px=worst, worst_frame=worst_f, points=npts,
                frames=[F0, F1], tol_px=TOL_PX)


def hold_drift_px(rig):
    """Screen travel (px) of the tray-origin point across each held span, rig camera.
    Zero by construction (flat dolly); measured, not assumed."""
    pt = np.array([0.1, -0.58, AIM_Z])
    spans = [(F0, MOVES[0][0] - 1), (MOVES[0][1], MOVES[1][0]),
             (MOVES[1][1], F1)]
    out = []
    for a, b in spans:
        ps = [E.project(E.camera_rig_matrix(dict(rig=rig), f), pt)
              for f in (a, (a + b) // 2, b)]
        out.append(dict(span=[a, b],
                        drift_px=float(max(np.linalg.norm(p - ps[0]) for p in ps))))
    return out


METHOD = ('Bezier dolly-track rails (camera + aim, Follow Path fixed position, '
          'resolution_u 64) fitted per move to the v6 evaluated dump and concatenated '
          'at the shared tray-view pose, driven by one eased dolly property with a flat '
          'segment across the 170-1303 hold, aim offset through a remap driver curve, '
          'camera Damped Track to the aim (Blender 4.3 manual: Follow Path, Damped '
          'Track, Drivers; Unit 2 U2-CAM-RIG pattern). Exactly two moves verified from '
          'the dump: 84-169 top-down to tray view, 1304-1375 rise; pose exactly '
          'constant in holds, so the origin cannot drift on screen (screenshot #25)')


def fill():
    """spec-camera-fill.json content: the camera rows U3-SPEC-FILL copies into
    spec/camera.json (SPEC-FILL-MAP.md camera rows; reframe/proof.worst_px are
    roundtrip rows, not this job's)."""
    dv = json.load(open(P('unit3-build/dump/dump-v6.json')))
    assert dv['scene']['camera'] == CAM
    cam_obj = [o for o in dv['objects'] if o.get('name') == CAM]
    assert len(cam_obj) == 1 and not cam_obj[0]['constraints'], cam_obj
    data = cam_obj[0]['data']
    rig = build_rig()
    pr = proof(rig)
    assert pr['worst_px'] <= TOL_PX, pr
    return dict(
        _status='U3-CAM-RIG fill for spec/camera.json; copy rows verbatim '
                '(reframe_for_map_true_xy and proof.worst_px stay roundtrip rows)',
        object=CAM,
        data=dict(name=data['name'], lens=data['lens'], sensor=data['sensor'],
                  type=data['type'], clip=data['clip'], shift=data['shift'],
                  dof=data['dof']),
        rig=dict(method=METHOD,
                 moves=[dict(what='tilt top-down -> 30 deg tray view',
                             frames=list(MOVES[0])),
                        dict(what='camera rise', frames=list(MOVES[1]))],
                 keys='158 LINEAR keys/channel, spans 84-169 + 1304-1375 '
                      '(keys-v6.json camera action); replaced by this rig',
                 **rig),
        proof=dict(pr, by='unit3-build/check_cam_rig_u3.py',
                   hold_drift=hold_drift_px(rig)))


def main():
    out = fill()
    path = P('unit3-build/spec-camera-fill.json')
    json.dump(out, open(path, 'w'), indent=1)
    pr = out['proof']
    print('U3-CAM-RIG fill written; worst %.4f px at f%s (tol %.2f), hold drift %s'
          % (pr['worst_px'], pr['worst_frame'], TOL_PX,
             [round(h['drift_px'], 6) for h in pr['hold_drift']]))


if __name__ == '__main__':
    main()
