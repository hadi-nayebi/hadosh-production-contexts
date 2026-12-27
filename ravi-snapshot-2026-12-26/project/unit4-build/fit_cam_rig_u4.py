"""U4-RIG-FILLS (camera part): Unit 4 camera dolly rig replacing the per-frame keyed camera.
Port of unit3-build/fit_cam_rig_u3.py (U3-CAM-RIG, reviewed). Plain Python, no Blender.

Nothing here is copied from notes: the moves and holds are DETECTED from the accepted v3 evaluated
dump (unit4-build/dump/v3.mw.f32, v3-acceptance PASS; Picture-04-Ravi-v3.blend sha e6ecc3aa...):
a frame belongs to a move when the camera world matrix differs from the next frame's (> 1e-7).
On v3 that gives move 1 frames 1-97 (the unit opens mid-ease: settle into the tray view), hold
97-1842, move 2 frames 1842-1962 (pan/yaw + rise, still moving at the last frame: it carries on
into Unit 5). v3's camera ('Camera | Wide -> Tray', no constraints) is per-frame LINEAR keys on
location + rotation_euler x/z (rotation y ~0, i.e. never any roll).

Constraint choice (measured, not inherited): Unit 3 used Damped Track because its move ended
looking straight down. Unit 4 never looks straight down (|fwd.z| <= 0.90) but move 2 YAWS, and the
keyed Euler XYZ camera with y=0 keeps its x axis horizontal. Damped Track (minimal rotation from
-Z) would roll the frame during a yawed tilt; Track To with world-Z up keeps x horizontal, which is
exactly the keyed camera. So constraint = TRACK_TO (kit/rigs.camera_dolly_rig default, up Y,
use_target_z False). Known-bad 'damped track' in check_cam_rig_u4.py proves the difference.

Rig (Unit 2/3 pattern, kit/rigs.camera_dolly_rig curved variant): camera and aim empties ride
Bezier dolly-track rails fitted per move (least squares by arc length) to the dump camera path and
to the aim point where the view ray meets the tray floor plane (z measured from the dump: hub_u4
floor), concatenated at the shared hold pose. One eased 'dolly' property keys the camera rail's
arc-length fraction with a FLAT segment across the hold (zero slope both hold keys: pose exactly
constant, nothing drifts on screen); the aim rail factor is the same property through a remap
driver curve. Proof: worst projected px vs the v3 dump camera, every object origin, every frame.
Output: unit4-build/spec-camera-fill.json (spec/ is never edited here).
"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'kit'))
sys.path.insert(0, HERE)
import spec_eval as E  # noqa: E402
P = lambda *a: os.path.join(ROOT, *a)

DUMP = P('unit4-build/dump')
REQUIRED_BLEND_SHA = 'e6ecc3aafe98557c0d0aa69472a14cc98b487729cd687cd3354fb0f38dc24901'
TOL_PX = 0.05                              # Unit 1/2/3 rig tolerance
MOVE_EPS = 1e-7                            # matrix element change that counts as camera motion
C1 = (1, 680)

_ev = json.load(open(os.path.join(DUMP, 'v3.json')))
assert _ev['sha256_before'] == REQUIRED_BLEND_SHA == _ev['sha256_after'], 'not the accepted v3 dump'
CAM = _ev['camera_key_exact']
F0, F1 = _ev['frames']
assert F1 - F0 + 1 == _ev['n_frames'] == 1962, _ev['frames']
W, H = (int(x) for x in _ev['res'])
_K = len(_ev['keys'])
_ci = _ev['keys'].index(CAM)
_mw = np.memmap(os.path.join(DUMP, 'v3.mw.f32'), dtype='<f4', mode='r').reshape(_ev['n_frames'], _K, 12)
_cam = np.asarray(_mw[:, _ci, :], float)
POS = _cam[:, [3, 7, 11]]
_R = _cam.reshape(-1, 3, 4)[:, :, :3]
_fwd = -_R[:, :, 2]
# Euler XYZ with y = 0 (verified below): fwd = (-sin g sin a, cos g sin a, -cos a)
ALPHA = np.arccos(np.clip(-_fwd[:, 2], -1, 1))
GAMMA = np.unwrap(np.arctan2(-_fwd[:, 0], _fwd[:, 1]))


def detect_moves(cam=_cam, f0=F0, eps=MOVE_EPS):
    """Moves = maximal runs of frames whose camera matrix differs from the next frame's.
    Returns [(first, last)] where last is the first frame of the following pose (inclusive span)."""
    d = np.abs(np.diff(cam, axis=0)).max(axis=1) > eps
    runs, i, n = [], 0, len(d)
    while i < n:
        if d[i]:
            j = i
            while j + 1 < n and d[j + 1]:
                j += 1
            runs.append((f0 + i, f0 + j + 1))
            i = j + 1
        else:
            i += 1
    return runs


MOVES = detect_moves()
assert len(MOVES) >= 1, 'camera never moves'


def _no_roll():
    """Keyed camera has no roll: its x axis stays horizontal every frame (Track To's up rule)."""
    return float(np.abs(_R[:, 2, 0]).max())


assert _no_roll() < 1e-6, ('camera rolls; Track To cannot reproduce it', _no_roll())


def holds(moves=MOVES):
    """Held spans (constant pose) between/around the moves, inclusive frames."""
    out, prev = [], F0
    for a, b in moves:
        if a > prev:
            out.append((prev, a))
        prev = b
    if prev < F1:
        out.append((prev, F1))
    return out


def _aim_z():
    import hub_u4
    return hub_u4.measure()['floor_z']


AIM_Z = None


def pose(t):
    """Dump camera pos + (alpha, gamma) at fractional frame t (authored LINEAR keys per frame: exact)."""
    t = min(max(float(t), F0), F1)
    x = t - F0
    i = min(int(math.floor(x)), F1 - F0 - 1)
    u = x - i
    return (POS[i] * (1 - u) + POS[i + 1] * u, ALPHA[i] * (1 - u) + ALPHA[i + 1] * u,
            GAMMA[i] * (1 - u) + GAMMA[i + 1] * u)


def aim_pt(t):
    """Where the view ray meets the floor plane z=AIM_Z (the aim empty's authored path)."""
    a, al, g = pose(t)
    fwd = np.array([-math.sin(g) * math.sin(al), math.cos(g) * math.sin(al), -math.cos(al)])
    assert fwd[2] < -1e-3, ('view ray never reaches the floor', t)
    return a + (a[2] - AIM_Z) / -fwd[2] * fwd


def _knot_rail(pts):
    """Bezier rail with one knot per frame of the move, passing EXACTLY through the dump value at every frame;
    Catmull-Rom handles (central difference / 6, one-sided / 3 at the ends) so the rail is C1 and follows the
    per-frame path. Exact-at-every-frame replaces Unit 3's least-squares fit: Unit 4 move 2 turns sharply right
    after a near-zero-speed start (f1850-1857), where 12-60 arc-length-uniform segments still left 0.7-7 mm of
    shape error and 0.04-0.18 deg of aim error (diag logged in the code-done report)."""
    P = [np.asarray(p, float) for p in pts]; n = len(P); out = []
    for i in range(n):
        if i == 0:
            t = (P[1] - P[0]) / 3.0
        elif i == n - 1:
            t = (P[-1] - P[-2]) / 3.0
        else:
            t = (P[i + 1] - P[i - 1]) / 6.0
        out.append(dict(co=P[i].tolist(), hl=(P[i] - t).tolist(), hr=(P[i] + t).tolist()))
    return out


def _concat(legs):
    """Leg rails joined at the shared hold poses (corner: hl from the earlier leg, hr the later)."""
    out = list(legs[0])
    for leg in legs[1:]:
        joint = dict(co=out[-1]['co'], hl=out[-1]['hl'], hr=leg[0]['hr'])
        out = out[:-1] + [joint] + leg[1:]
    return out


def _knot_fracs(rail, first, last, res):
    """Arc-length fraction of every knot in the SAME table Follow Path uses (spec_eval._rail_table, Blender's
    resolution_u sampling): knot k is sample k*res, so rail_point(frac_k) returns knot k exactly."""
    samples, fr = E._rail_table(rail, first, last, res)
    return [float(fr[k * res]) for k in range(len(rail))]


def _lin_keys(xs, ys):
    """LINEAR keys: the value at every key x is exact (no Bezier root solve; the U3 float32 NaN came from a
    Bezier driver curve evaluated exactly at a key x)."""
    return [dict(co=[float(x), float(y)], hl=[float(x) - 1.0 / 3, float(y)], hr=[float(x) + 1.0 / 3, float(y)],
                 ipo='LINEAR', h1='FREE', h2='FREE') for x, y in zip(xs, ys)]


REMAP_MIN_GAP = 1.5e-4   # 0..1 domain; x DOLLY_SCALE 100 -> 0.015 > sparse_keys.INSERT_THRESH 0.01 (Blender merges closer keys)


def _sparse_remap(xs, ys, joints=(), gap=REMAP_MIN_GAP):
    """Aim remap keys (dolly fraction -> aim fraction) as cubic Hermite BEZIER keys at the per-knot data, thinned
    so every x gap >= `gap`: Blender merges driver keys closer than 0.01 on the percent domain, and at the ease
    ends of Unit 4's moves the camera creeps (5e-5 u/frame) while the view still turns, so consecutive knot
    fractions are ~1e-6 apart. Slopes dy/dx are fitted per side from the knots of the SAME move only (`joints` =
    knot indices shared by two moves, the hold pose): FREE handles carry move 1's end slope on the left and move
    2's start slope on the right, so the hold never mixes two moves' ratios. First/last/joint knots always kept."""
    n = len(xs)
    must = {0, n - 1} | set(joints)
    keep = []
    for i in range(n):
        if i in must:
            while keep and keep[-1] not in must and xs[i] - xs[keep[-1]] < gap:
                keep.pop()
            keep.append(i)
        elif not keep or xs[i] - xs[keep[-1]] >= gap:
            keep.append(i)
    bounds = sorted(must)

    def seg_of(i, side):
        """[lo, hi] knot range of the move on `side` of knot i."""
        if side < 0:
            lo = max([j for j in bounds if j < i] or [0]); return lo, i
        hi = min([j for j in bounds if j > i] or [n - 1]); return i, hi

    def slope(i, side):
        lo, hi = seg_of(i, side)
        if hi <= lo:
            return 0.0
        # least-squares line through the knots of this move within a small x window on this side of i
        w = [j for j in range(lo, hi + 1) if abs(xs[j] - xs[i]) <= gap]
        if len(w) < 2:
            w = [lo, hi] if side > 0 else [lo, hi]
            w = [i, i + 1] if side > 0 else [i - 1, i]
        X = np.array([xs[j] - xs[i] for j in w]); Y = np.array([ys[j] - ys[i] for j in w])
        # quadratic fit through (0,0) when enough points: slope at i = linear coefficient
        if len(w) >= 3:
            A = np.stack([X, X * X], 1); c, *_ = np.linalg.lstsq(A, Y, rcond=None); return float(c[0])
        return float(Y.sum() / X.sum()) if X.sum() else 0.0

    # unknown slopes: one per kept key, two (left/right) at joints and ends; initial guess from local fits
    idx, nu = {}, 0
    for j, i in enumerate(keep):
        if i in must:
            idx[(j, -1)], idx[(j, 1)] = nu, nu + 1; nu += 2
        else:
            idx[(j, -1)] = idx[(j, 1)] = nu; nu += 1
    guess = np.zeros(nu)
    for (j, side), u in idx.items():
        i = keep[j]
        guess[u] = slope(i, side) if (0 < i < n - 1 or (i == 0 and side > 0) or (i == n - 1 and side < 0)) \
            else slope(i, -side)
    rows, rhs = [], []
    for j in range(len(keep) - 1):        # dropped knots inside each span pin the Hermite (linear in slopes)
        k0, k1 = keep[j], keep[j + 1]; h = xs[k1] - xs[k0]
        for i in range(k0 + 1, k1):
            t = (xs[i] - xs[k0]) / h
            h00, h10, h01, h11 = 2*t**3 - 3*t**2 + 1, t**3 - 2*t**2 + t, -2*t**3 + 3*t**2, t**3 - t**2
            r = np.zeros(nu); r[idx[(j, 1)]] += h10 * h; r[idx[(j + 1, -1)]] += h11 * h
            rows.append(r); rhs.append(ys[i] - h00 * ys[k0] - h01 * ys[k1])
    lam = 1e-3
    for (j, side), u in idx.items():      # weak pull to the local slope (spans with no dropped knots)
        k1 = keep[min(j + 1, len(keep) - 1)]; k0 = keep[max(j - 1, 0)]
        h = (xs[k1] - xs[k0]) / 2 or gap
        r = np.zeros(nu); r[u] = lam * h; rows.append(r); rhs.append(lam * h * guess[u])
    m, *_ = np.linalg.lstsq(np.array(rows), np.array(rhs), rcond=None)
    out = []
    for j, i in enumerate(keep):
        x, y = xs[i], ys[i]
        dl, dr = m[idx[(j, -1)]], m[idx[(j, 1)]]
        hl = (x - xs[keep[j - 1]]) / 3 if j > 0 else gap / 3
        hr = (xs[keep[j + 1]] - x) / 3 if j < len(keep) - 1 else gap / 3
        out.append(dict(co=[float(x), float(y)], hl=[float(x - hl), float(y - dl * hl)],
                        hr=[float(x + hr), float(y + dr * hr)], ipo='BEZIER', h1='FREE', h2='FREE'))
    import sparse_keys as SK
    SK.validate_key_xs([k['co'][0] * 100.0 for k in out], 'aim remap keys (percent domain)')
    return out


def build_rig(nseg=None, key_step=1, res=16):
    """nseg/key_step kept for the known-bad probes only (key_step > 1 drops frames from the keys)."""
    global AIM_Z
    if AIM_Z is None:
        AIM_Z = _aim_z()
    cam_legs, aim_legs, frames, knot = [], [], [], []
    for a, b in MOVES:
        fs = list(range(a, b + 1))
        cam_legs.append(_knot_rail([pose(f)[0] for f in fs]))
        aim_legs.append(_knot_rail([aim_pt(f) for f in fs]))
        base = knot[-1] if knot else 0          # a later leg's first knot IS the previous leg's last (hold pose)
        frames += fs; knot += [base + i for i in range(len(fs))]
    cam_rail, aim_rail = _concat(cam_legs), _concat(aim_legs)
    assert len(cam_rail) == knot[-1] + 1 == len(aim_rail)
    start, end = pose(MOVES[0][0])[0], pose(MOVES[-1][1])[0]
    look, target = aim_pt(MOVES[0][0]), aim_pt(MOVES[-1][1])
    dfr = _knot_fracs(cam_rail, start, end, res)
    afr = _knot_fracs(aim_rail, look, target, res)
    if any(b2 <= a2 for a2, b2 in zip(dfr, dfr[1:])):
        raise ValueError('camera rail fraction not strictly increasing: the aim remap would not be a function')
    hold_ends = {h for hs in holds() for h in hs}
    keep = [i for i, f in enumerate(frames) if (f - frames[0]) % key_step == 0 or i == len(frames) - 1
            or f in hold_ends]
    # equal values on both hold-end keys (same knot): LINEAR between them is exactly constant (zero drift)
    dolly_keys = _lin_keys([frames[i] for i in keep], [dfr[knot[i]] for i in keep])
    joints = sorted({knot[i] for i in range(1, len(frames)) if knot[i] == knot[i - 1]})
    remap_keys = _sparse_remap(dfr, afr, joints)
    return dict(controller='Camera rig | controller', prop='dolly',
                start=start.tolist(), end=end.tolist(), look=look.tolist(),
                target=target.tolist(), track='TRACK_NEGATIVE_Z', up='UP_Y',
                constraint='TRACK_TO', rail_resolution=res, aim_z=AIM_Z,
                camera_rail=cam_rail, aim_rail=aim_rail,
                dolly_keys=dolly_keys, aim_remap_keys=remap_keys)


def rig_matrix_blender(rig, f):
    """Rig camera world matrix at f evaluated on the domain kit/rigs.camera_dolly_rig actually writes to Blender:
    controller keyed in PERCENT (scale_dolly_keys), camera rail driver = identity_remap_keys (0,0)-(100,1), aim
    rail driver = scale_remap_keys(aim_remap_keys). Needed because sparse_keys' exact-match window (0.0001 in key
    x, Blender's BEZT_BINARYSEARCH exact threshold) applies to the SCALED keys in Blender; evaluating the 0..1
    spec keys directly (kit/spec_eval.camera_rig_matrix) widens it 100x and snaps a dolly value up to 1e-4 from a
    key to that key's y -- measured on this rig at f95/f96 (aim off 6.5 mm, 0.08 px) where Blender would not.
    Rails, Follow Path table and Track To are spec_eval's own functions (one source)."""
    import rigs as RG
    import sparse_keys as SK
    r = rig
    pct = SK.eval_fcurve(RG.scale_dolly_keys(r['dolly_keys']), f, 'CONSTANT')
    res = r.get('rail_resolution', 64)
    cf = SK.eval_fcurve(RG.identity_remap_keys(), pct, 'CONSTANT')
    pos = E.rail_point(r['camera_rail'], cf, r['start'], r['end'], res)
    rk = r.get('aim_remap_keys')   # kit/rigs: no remap -> identity remap on the aim rail too
    af = SK.eval_fcurve(RG.scale_remap_keys(rk) if rk else RG.identity_remap_keys(), pct, 'CONSTANT')
    aim = E.rail_point(r['aim_rail'], af, r['look'], r['target'], res)
    if r.get('constraint') == 'DAMPED_TRACK':
        return E.damped_track(pos, aim)
    return E.track_to(pos, aim)


def _point_idx():
    return np.array([i for i, n in enumerate(_ev['keys'])
                     if n != CAM and not n.startswith('Clear plate | ')])


def _proj(M, pts, ln):
    rel = (np.linalg.inv(M) @ np.concatenate([pts, np.ones((len(pts), 1))], 1).T).T
    z = -rel[:, 2]; fpx = ln / 36.0 * max(W, H)
    with np.errstate(divide='ignore', invalid='ignore'):
        return np.stack([W / 2 + fpx * rel[:, 0] / z, H / 2 - fpx * rel[:, 1] / z], 1), z


def proof(rig, frames=None, lens=35.0, rig_lens=None, model='blender'):
    """Worst projected px, rig camera vs v3 evaluated dump camera, every object origin (Clear plates
    excluded) in front and within frame+100 px, every frame F0-F1. Also the C1 (1-680) worst."""
    idx = _point_idx()
    cam_spec = dict(rig=rig)
    worst, worst_f, npts, c1w, c1f = 0.0, None, 0, 0.0, None
    for f in (frames or range(F0, F1 + 1)):
        A = np.eye(4); A[:3, :] = _cam[f - F0].reshape(3, 4)
        B = rig_matrix_blender(rig, f) if model == 'blender' else E.camera_rig_matrix(cam_spec, f)
        if not np.isfinite(B).all():
            return dict(worst_px=float('inf'), worst_frame=f, points=npts, frames=[F0, F1], tol_px=TOL_PX)
        m = np.asarray(_mw[f - F0], float)[idx]
        pts = m[:, [3, 7, 11]]
        fin = np.isfinite(pts).all(1)
        p0, z0 = _proj(A, pts, lens); p1, _ = _proj(B, pts, lens if rig_lens is None else rig_lens)
        ok = fin & (z0 > 0.1) & (p0[:, 0] > -100) & (p0[:, 0] < W + 100) & \
            (p0[:, 1] > -100) & (p0[:, 1] < H + 100)
        if ok.any():
            npts = max(npts, int(ok.sum()))
            e = float(np.abs(p0[ok] - p1[ok]).max())
            if e > worst:
                worst, worst_f = e, f
            if C1[0] <= f <= C1[1] and e > c1w:
                c1w, c1f = e, f
    return dict(worst_px=worst, worst_frame=worst_f, points=npts, frames=[F0, F1], tol_px=TOL_PX,
                c1_worst_px=c1w, c1_worst_frame=c1f, model=model)


def hold_drift_px(rig):
    """Screen travel (px) across each held span, rig camera, EVERY frame of the span, of every object
    origin that is in frame at the span's first frame (positions frozen at that frame: fixed world
    points). Zero by construction (flat dolly); measured, not assumed."""
    idx = _point_idx(); out = []
    for a, b in holds():
        pts = np.asarray(_mw[a - F0], float)[idx][:, [3, 7, 11]]
        M0 = rig_matrix_blender(rig, a)
        p0, z0 = _proj(M0, pts, 35.0)
        ok = np.isfinite(pts).all(1) & (z0 > 0.1) & (np.abs(p0[:, 0] - W / 2) < W / 2 + 100) & \
            (np.abs(p0[:, 1] - H / 2) < H / 2 + 100)
        d = 0.0
        for f in range(a, b + 1):
            p, _ = _proj(rig_matrix_blender(rig, f), pts[ok], 35.0)
            d = max(d, float(np.abs(p - p0[ok]).max()))
        out.append(dict(span=[a, b], points=int(ok.sum()), drift_px=d))
    return out


METHOD = ('Bezier dolly-track rails (camera + aim, Follow Path fixed position, resolution_u 64) fitted '
          'per move to the v3 evaluated dump and concatenated at the shared hold pose, driven by one eased '
          'dolly property with a flat segment across each hold, aim offset through a remap driver curve, '
          'camera Track To the aim (world-Z up: the keyed camera never rolls and move 2 yaws, so Damped '
          'Track would roll the frame). Blender 4.3 manual: Follow Path, Track To, Drivers; Unit 2/3 '
          'U2-CAM-RIG / U3-CAM-RIG pattern. Moves detected from the dump camera matrix, never from notes.')


def fill():
    dv = json.load(open(os.path.join(DUMP, 'dump-v3.json')))
    assert dv['scene']['camera'] == CAM
    cam_obj = [o for o in dv['objects'] if o.get('name') == CAM]
    assert len(cam_obj) == 1 and not cam_obj[0]['constraints'], cam_obj
    data = cam_obj[0]['data']
    rig = build_rig()
    pr = proof(rig)
    assert pr['worst_px'] <= TOL_PX, pr
    pm = proof(rig, model='spec_eval')
    hd = hold_drift_px(rig)
    assert all(h['drift_px'] == 0.0 for h in hd), hd
    fc = {(c['path'], c['idx']): c for c in cam_obj[0]['anim']['fcurves']}
    data_anim = [dict(path=c['path'], nkeys=c['nkeys'], span=c['span'], interp=c['interp'],
                      intervals=c['intervals'], v_first=c['v_first'], v_last=c['v_last'])
                 for c in (data.get('anim') or {}).get('fcurves', [])]
    what = ['settle into the tray view (unit opens mid-ease)', 'pan/yaw and rise toward Unit 5 (moving at the last frame)']
    return dict(
        _status='U4-RIG-FILLS camera fill for spec/camera.json; copy rows verbatim '
                '(reframe/proof.worst_px stay roundtrip rows). spec/ is never edited here.',
        object=CAM,
        data=dict(name=data['name'], lens=data['lens'], sensor=data['sensor'], type=data['type'],
                  clip=data['clip'], shift=data['shift'], dof=data['dof']),
        data_anim_not_in_rig=dict(
            note='camera DATA is animated in v3 (DOF f-stop + focus distance pulls); the rig replaces the '
                 'object transform only. kit/build_unit.L6_camera creates fresh camera data, so these '
                 'channels must come through anim.json (or a later build step); not this job\'s scope.',
            fcurves=data_anim),
        rig=dict(method=METHOD,
                 moves=[dict(what=what[i] if i < len(what) else 'move', frames=list(m))
                        for i, m in enumerate(MOVES)],
                 holds=[list(h) for h in holds()],
                 detected_by='fit_cam_rig_u4.detect_moves: camera world matrix differs from next frame (> %g), v3.mw.f32' % MOVE_EPS,
                 keys='v3 camera action: location x/y/z + rotation_euler x/z, %d LINEAR keys/channel '
                      '(dump-v3.json); replaced by this rig' % fc[('location', 0)]['nkeys'],
                 knots='one rail knot per move frame (%d), exact through the dump' % len(rig['camera_rail']),
                 **rig),
        proof=dict(pr, by='unit4-build/check_cam_rig_u4.py', hold_drift=hd,
                   spec_eval_mirror=dict(pm, gap='kit/spec_eval.camera_rig_matrix evaluates the 0..1 remap keys '
                                         'unscaled, so its 1e-4 exact-match window is 100x wider than Blender sees on '
                                         'the percent domain kit/rigs writes; it snaps f95/f96 aim to the hold key. '
                                         'Blender-domain model (rig_matrix_blender) is the proof; check_expect / '
                                         'build_unit post-build camera asserts use spec_eval and would flag these '
                                         'frames falsely until spec_eval evaluates on the scaled domain (kit fix, '
                                         'not this job).'),
                   no_roll_max_abs_xaxis_z=_no_roll()))


def main():
    out = fill()
    path = P('unit4-build/spec-camera-fill.json')
    tmp = path + '.tmp'
    json.dump(out, open(tmp, 'w'), indent=1); os.replace(tmp, path)
    pr = out['proof']
    print('U4 CAM RIG fill written; spec_eval-mirror worst %.4f px at f%s;' % (pr['spec_eval_mirror']['worst_px'], pr['spec_eval_mirror']['worst_frame']),
          ' moves %s holds %s; worst %.4f px at f%s (C1 worst %.4f at f%s; tol %.2f), '
          'hold drift %s' % (MOVES, holds(), pr['worst_px'], pr['worst_frame'], pr['c1_worst_px'],
                              pr['c1_worst_frame'], TOL_PX, [h['drift_px'] for h in pr['hold_drift']]))


if __name__ == '__main__':
    main()
