"""U2-CAM-RIG authoring: Unit 2 camera dolly rig replacing the decimated keyed camera.

FIX1's camera move (f1-59, static after) was authored in unit2-ravi-v1/.../opening/stage.py
push(): pos = lerp(START, P, u(t)) + w(t)*(TOP-P) with u the Unit 1 dolly ease continued and
w a smootherstep into the overhead TOP; rotation = Track To lerp(LOOK, Q, u) with rot.x
eased by -w*0.01609519 to exactly overhead at f59. The path is curved (0.119 u off the
start->TOP straight line), so Unit 1's straight rails cannot reproduce it (measured, ~30 px).
Rig (kit/rigs.camera_dolly_rig curved variant, Blender 4.3 manual: Follow Path fixed
position, Damped Track, driver F-curve remap): camera and aim empties ride Bezier
dolly-track curves (8 segments, least-squares fit to the authored path / to the aim point
where the view ray meets the tray plane z=0.08), one eased 'dolly' controller property
keys the camera rail's arc-length fraction, the aim rail's offset factor is the same
property through a remap driver curve (the two rails advance at different rates), and the
camera Damped-Tracks the aim (Track To's world-Z up reference rolls 0.003 rad from a 1e-5
aim-x offset at f58, near the straight-down pole; Damped Track is minimal rotation).
Proof: check_cam_rig.py, worst projected px vs the FIX1 evaluated dump, every frame.
build_rig() is pure (formula only); apply_to_dicts() is what extract_spec.py calls so a
re-extraction reproduces this layer; main() applies it to the live spec files under flock.
"""
import json, math, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # project root from this file (SYS-CI-SNAPSHOT-2: frozen in CI)
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import spec_eval as E  # noqa: E402
import sparse_keys as S  # noqa: E402
P = lambda *a: os.path.join(ROOT, *a)

START = np.array([0., -11, 8.30]); LOOK = np.array([0., 0, 1.20])
PP = np.array([.1, -.74, 5.05]); QQ = np.array([.1, -.66, .08]); TOP = np.array([.1, -.58, 5.60])
F0, F1, MOVE_END = 1, 2748, 59
NSEG = 8
TOL_PX = 0.05


def pose(t):
    """Authored FIX1 camera pos + rot.x at frame t (stage.py push(), verified vs dump 3e-7)."""
    t = min(max(float(t), F0), MOVE_END)
    x = (56 + t) / 115
    u = x * x * (3 - 2 * x) * .46 + x * .54 + .54 * (1 - x) * max(0.0, (t - 2) / 57) ** 3
    a = START + (PP - START) * u
    b = LOOK + (QQ - LOOK) * u
    v = (t - 1) / 58
    w = v ** 3 * (10 - 15 * v + 6 * v * v)
    theta = math.atan2(b[1] - a[1], -(b[2] - a[2])) - w * 0.01609519
    a = a + w * (TOP - PP)
    if t >= MOVE_END:
        return TOP.copy(), 0.0
    return a, theta


def aim_pt(t):
    """Where the view ray meets the tray plane z=0.08 (the aim empty's authored path)."""
    a, th = pose(t)
    return a + (a[2] - 0.08) / math.cos(th) * np.array([0, math.sin(th), -math.cos(th)])


def lsq_rail(fn, nseg=NSEG, ns=581):
    """Bezier spline (points + tangents unknown, endpoints exact, C1 by construction)
    least-squares fitted to fn(t), t in [1, 59]. Returns [{co, hl, hr}]."""
    ts = np.linspace(1, 59, ns); ss = (ts - 1) / 58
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


def _rail_speed(rail, s):
    n = len(rail) - 1; x = min(max(s, 0.0), 1.0) * n; i = min(int(x), n - 1); u = x - i; mt = 1 - u
    p = [np.asarray(rail[i]['co'], float), np.asarray(rail[i]['hr'], float),
         np.asarray(rail[i + 1]['hl'], float), np.asarray(rail[i + 1]['co'], float)]
    d = 3 * mt * mt * (p[1] - p[0]) + 6 * mt * u * (p[2] - p[1]) + 3 * u * u * (p[3] - p[2])
    return float(np.linalg.norm(d) * n)


def _hermite_keys(fn, dfn, frames):
    """Sparse Bezier keys through value+slope (handles at 1/3 interval: exact cubic Hermite)."""
    keys = []
    for i, f in enumerate(frames):
        y, dy = fn(f), dfn(f)
        hl = (frames[i] - frames[i - 1]) / 3 if i > 0 else 1.0
        hr = (frames[i + 1] - frames[i]) / 3 if i < len(frames) - 1 else 1.0
        keys.append(dict(co=[float(f), float(y)], hl=[f - hl, y - dy * hl],
                         hr=[f + hr, y + dy * hr], ipo='BEZIER', h1='FREE', h2='FREE'))
    return keys


def build_rig():
    cam_rail = lsq_rail(lambda t: pose(t)[0])
    aim_rail = lsq_rail(aim_pt)
    start, end = pose(1)[0], TOP
    look, target = aim_pt(1), aim_pt(59)
    # arc-length fractions under the same sampling spec_eval/Blender use (resolution 64)
    def arcfracs(rail, a, b):
        samples, fr = E._rail_table(rail, a, b, 64)
        length = float(np.linalg.norm(np.diff(samples, axis=0), axis=1).sum())
        # parameter s of each frame -> fraction: invert by nearest sample parameter
        ss = np.linspace(0, 1, len(samples))
        return (lambda s: float(np.interp(s, ss, fr))), length
    cam_frac, cam_len = arcfracs(cam_rail, start, end)
    aim_frac, aim_len = arcfracs(aim_rail, look, target)
    dolly = lambda f: cam_frac((min(max(f, 1), 59) - 1) / 58)
    aimf = lambda f: aim_frac((min(max(f, 1), 59) - 1) / 58)
    key_frames = [1, 5, 9, 13, 17, 21, 25, 29, 33, 37, 41, 45, 49, 53, 57, 59]
    dolly_keys = _hermite_keys(
        dolly, lambda f: _rail_speed(cam_rail, (min(max(f, 1), 59) - 1) / 58) / (cam_len * 58),
        key_frames)
    pairs = [(dolly(f), aimf(f)) for f in range(1, 60)]
    remap = lambda x: float(np.interp(x, [p[0] for p in pairs], [p[1] for p in pairs]))

    def remap_deriv(x):
        f = float(np.interp(x, [p[0] for p in pairs], list(range(1, 60))))
        s = (f - 1) / 58
        return (_rail_speed(aim_rail, s) / aim_len) / (_rail_speed(cam_rail, s) / cam_len)
    remap_keys = _hermite_keys(remap, remap_deriv,
                               [dolly(f) for f in (1, 5, 9, 13, 17, 21, 25, 29, 33, 37, 41, 45,
                                                   49, 53, 55, 57, 58, 59)])
    return dict(controller='Camera rig | controller', prop='dolly',
                start=start.tolist(), end=end.tolist(), look=look.tolist(), target=target.tolist(),
                track='TRACK_NEGATIVE_Z', constraint='DAMPED_TRACK', rail_resolution=64,
                camera_rail=cam_rail, aim_rail=aim_rail,
                dolly_keys=dolly_keys, aim_remap_keys=remap_keys)


def proof(rig, frames=None):
    """Worst projected px, rig camera vs FIX1 evaluated dump camera, every object origin
    (Clear plates excluded) in front and within frame+100 px, frames 1-2748."""
    ev = json.load(open(P('unit2-build/dump/fix1.json')))
    kidx = {n: i for i, n in enumerate(ev['keys'])}
    cam_name = 'Camera | Wide → Tray'
    idx = np.array([i for n, i in kidx.items()
                    if n != cam_name and not n.startswith('Clear plate | ')])
    mw = np.memmap(P('unit2-build/dump/fix1.mw.f32'), dtype=np.float32, mode='r').reshape(F1, -1, 12)
    cam_spec = dict(rig=rig)
    worst, worst_f, npts = 0.0, None, 0
    for f in (frames or range(F0, F1 + 1)):
        A = np.eye(4); A[:3, :] = np.asarray(mw[f - 1, kidx[cam_name], :], float).reshape(3, 4)
        B = E.camera_rig_matrix(cam_spec, f)
        if not np.isfinite(B).all():
            return dict(worst_px=float('inf'), worst_frame=f, points=npts, frames=[F0, F1], tol_px=TOL_PX)
        pts = np.stack([mw[f - 1, idx, 3], mw[f - 1, idx, 7], mw[f - 1, idx, 11]], 1).astype(float)

        def proj(M):
            rel = (np.linalg.inv(M) @ np.concatenate([pts, np.ones((len(pts), 1))], 1).T).T
            z = -rel[:, 2]; fpx = 35.0 / 36.0 * 1280
            return np.stack([640 + fpx * rel[:, 0] / z, 360 - fpx * rel[:, 1] / z], 1), z
        p0, z0 = proj(A); p1, _ = proj(B)
        ok = (z0 > 0.1) & (p0[:, 0] > -100) & (p0[:, 0] < 1380) & (p0[:, 1] > -100) & (p0[:, 1] < 820)
        if ok.any():
            npts = max(npts, int(ok.sum()))
            e = float(np.abs(p0[ok] - p1[ok]).max())
            if e > worst:
                worst, worst_f = e, f
    return dict(worst_px=worst, worst_frame=worst_f, points=npts, frames=[F0, F1], tol_px=TOL_PX)


METHOD = ('Bezier dolly-track rails (camera + aim, Follow Path fixed position, resolution_u 64) '
          'driven by one eased dolly property, aim offset through a remap driver curve, camera '
          'Damped Track to the aim (Blender 4.3 manual: Follow Path, Damped Track, Drivers); '
          'rails least-squares fitted to the authored stage.py push() path, aim = view ray on '
          'the tray plane z=0.08. Straight rails cannot hold this curved move (0.119 u off line)')


def apply_to_dicts(camera, anim, intended):
    """Spec-layer edit, shared by main() and extract_spec.py. Returns the proof dict."""
    rig = build_rig()
    pr = proof(rig)
    assert pr['worst_px'] <= TOL_PX, pr
    camera.update(job='U2-CAM-RIG', rig=rig, proof=dict(pr, by='unit2-build/check_cam_rig.py'),
                  method=METHOD)
    for c in anim['channels'] + anim['static']:
        if c['owner'] == camera['object']:
            c['replaced_by'] = 'U2-CAM-RIG'
    anim['pending'] = [x for x in anim.get('pending', []) if not x.startswith('U2-CAM-RIG')]
    for d in intended['differences']:
        if d['id'] == 'U2-CAM-RIG':
            d.update(status='applied', jobs=['U2-CAM-RIG'], frames=[1, MOVE_END],
                     worst_px=pr['worst_px'], worst_frame=pr['worst_frame'],
                     what='camera dolly rig replacing decimated keyed camera: Bezier camera/aim '
                          'rails, one dolly property + aim remap driver, Damped Track; worst '
                          '%.4f px vs FIX1 keyed camera every frame 1-2748 (tol 0.05 px); '
                          'camera channels kept in anim.json as the reference, replaced_by=U2-CAM-RIG'
                          % pr['worst_px'])
    return pr


def main():
    import fcntl
    names = ('camera', 'anim', 'intended-differences')
    locks = [open(P('unit2-build/spec', n + '.json.lock'), 'w') for n in names]
    for lk in locks:
        fcntl.flock(lk, fcntl.LOCK_EX)
    try:
        layers = {n: json.load(open(P('unit2-build/spec', n + '.json'))) for n in names}
        pr = apply_to_dicts(layers['camera'], layers['anim'], layers['intended-differences'])
        for n, d in layers.items():
            json.dump(d, open(P('unit2-build/spec', n + '.json'), 'w'), indent=1)
    finally:
        for lk in locks:
            lk.close()
    print('U2-CAM-RIG applied; worst %.4f px at f%s (tol %.2f)' % (pr['worst_px'], pr['worst_frame'], TOL_PX))


if __name__ == '__main__':
    main()
