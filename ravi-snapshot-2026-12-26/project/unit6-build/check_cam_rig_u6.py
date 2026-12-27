"""U6-CAM-RIG + U6-CAM-RIG-C34 check: rig (Blender percent domain, what
kit/rigs writes) every GEN frame 1-2323 vs the declared MF9 intended path,
hold drift, angle off mean axis, sparse_keys validate, C1+C2 verbatim vs
the pre-C34 rig is proven in fit proof (matrix diff in spec/camera.json
proof). Known-bads planted on copies must fail by name.

Intended path (rig.mf9): orbit reference pos/aim about the mean tip by
theta(f) = orbit_deg * clamp((decay_angle_deg - ang_ref(f)) /
decay_angle_deg, 0, 1); C1+C2 segment profile, C3+C4 reference swing with
theta decaying to 0. Reconstructed here from the accepted v5g dump +
spec/camera.json reference_path, independently of fit_cam_rig_u6.py.
spec_eval-domain error is reported, not gated: kit/spec_eval evaluates the
aim remap on 0..1, widening the exact-match window 100x vs Blender's
percent domain (owner KIT-REMAP-EVAL-DOMAIN)."""
import copy, json, math, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import rigs as RG, spec_eval as E, sparse_keys as S, timing  # noqa: E402
P = lambda *a: os.path.join(ROOT, *a)
GEN_END = 2323
C12_END = 1319
MOVES = [(758, 787), (1319, 1421), (1617, 1800), (2040, 2154), (2175, 2253)]
HOLDS = [(1, 758), (787, 1319), (1421, 1617), (1800, 2040), (2154, 2175),
         (2253, 2323)]


def rot_about(v, u, deg):
    t = math.radians(deg)
    return (v * math.cos(t) + np.cross(u, v) * math.sin(t)
            + u * np.dot(u, v) * (1 - math.cos(t)))


def rot_rows(v, u, deg):
    t = np.radians(deg)
    c, s = np.cos(t)[:, None], np.sin(t)[:, None]
    return (v * c + np.cross(np.broadcast_to(u, v.shape), v) * s
            + u * (v @ u)[:, None] * (1 - c))


def angle_deg(a, b):
    c = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def intended(cam):
    rig = cam['rig']
    mf9 = rig['mf9']
    tip = np.array(mf9['pivot_tip'], float)
    hub = np.array(mf9['hub'], float)
    u = np.array(mf9['orbit_axis_camera_right'], float)
    cone = (tip - hub) / np.linalg.norm(tip - hub)
    ev = json.load(open(P('unit6-build/dump/v5g.json')))
    keys = ev['keys']
    mw = np.memmap(P('unit6-build/dump/v5g.mw.f32'), dtype=np.float32,
                   mode='r').reshape(ev['n_frames'], -1, 3, 4)
    ret = json.load(open(P('work/u6-gen-inputs/retime.json')))
    mb = ret['map_B']
    W = timing.remap_fn([(i['insert_after'], i['frames'])
                         for i in mb['inserts']]
                        + [(c['remove'][0] - 1, -c['frames'])
                           for c in mb['cuts']])
    removed = set()
    for c in mb['cuts']:
        removed.update(range(c['remove'][0], c['remove'][1] + 1))
    g2s = np.zeros(GEN_END + 1, int)
    for f in range(1, ev['n_frames'] + 1):
        if f not in removed:
            g2s[W(f)] = f
    for g in range(1, GEN_END + 1):
        if g2s[g] == 0:
            g2s[g] = g2s[g - 1]
    cm = np.asarray(mw[g2s[1:] - 1, keys.index('Camera • continuous')], float)
    pos = cm[:, :, 3].copy()
    fwd = -cm[:, :, 2] / np.linalg.norm(cm[:, :, 2], axis=1)[:, None]
    aim = pos + fwd * 0.5
    for a, b in HOLDS:
        pos[a - 1:b] = pos[a - 1]
        aim[a - 1:b] = aim[a - 1]
    ang = np.degrees(np.arccos(np.clip(
        (pos - tip) @ cone / np.linalg.norm(pos - tip, axis=1), -1, 1)))
    decay = float(mf9['decay_angle_deg'])
    theta = float(mf9['orbit_deg']) * np.clip((decay - ang) / decay, 0, 1)
    ipos = tip + rot_rows(pos - tip, u, theta)
    iaim = tip + rot_rows(aim - tip, u, theta)
    # C1+C2 segment profile: held framings un-orbited from rail leg 1
    # (rail points 0 and 1 are the reviewed C1+C2 start/end)
    start = np.array(rig['camera_rail'][0]['co'], float)
    end12 = np.array(rig['camera_rail'][1]['co'], float)
    look = np.array(rig['aim_rail'][0]['co'], float)
    tgt12 = np.array(rig['aim_rail'][1]['co'], float)
    deg = float(mf9['orbit_deg'])
    a = tip + rot_about(start - tip, u, -deg)
    b = tip + rot_about(end12 - tip, u, -deg)
    look0 = tip + rot_about(look - tip, u, -deg)
    tgt0 = tip + rot_about(tgt12 - tip, u, -deg)
    rp = cam['reference_path']['keys']
    frames = np.arange(1, C12_END + 1)
    rpos = np.stack([[S.eval_fcurve(rp['location_%d' % i], int(f), 'CONSTANT')
                      for f in frames] for i in range(3)], axis=1)
    dv = b - a
    t = (rpos - a) @ dv / (dv @ dv)
    tn = np.clip((t - t[757]) / (t[786] - t[757]), 0, 1)
    tn[:758] = 0.0
    tn[786:] = 1.0
    ipos[:C12_END] = tip + rot_rows(a + tn[:, None] * dv - tip, u,
                                    np.full(C12_END, deg))
    iaim[:C12_END] = tip + rot_rows(look0 + tn[:, None] * (tgt0 - look0)
                                    - tip, u, np.full(C12_END, deg))
    return ipos, iaim, theta, ev, mw, keys, tip, hub, cone


def _eval_keys(keys, xv, snap=1e-4):
    """Vectorised hermite eval of dx/3-handle keys (dolly/remap as fitted),
    with Blender's exact-match snap: xv within snap of a key x returns that
    key's y (sparse_keys.eval_fcurve semantics, percent domain snap 1e-4).
    Falls back to eval_fcurve if handles are not at dx/3."""
    xs = np.array([k['co'][0] for k in keys], float)
    ys = np.array([k['co'][1] for k in keys], float)
    for i, k in enumerate(keys):
        dxl = (xs[i] - xs[i - 1]) / 3.0 if i > 0 else 1.0 / 3.0
        dxr = (xs[i + 1] - xs[i]) / 3.0 if i < len(keys) - 1 else 1.0 / 3.0
        if (abs(k['hl'][0] - (xs[i] - dxl)) > 1e-9
                or abs(k['hr'][0] - (xs[i] + dxr)) > 1e-9):
            return np.array([S.eval_fcurve(keys, float(x), 'CONSTANT')
                             for x in xv])
    sl = np.array([[(k['co'][1] - k['hl'][1]) / (k['co'][0] - k['hl'][0]),
                    (k['hr'][1] - k['co'][1]) / (k['hr'][0] - k['co'][0])]
                   for k in keys])
    xv = np.array(xv, float)
    i = np.clip(np.searchsorted(xs, xv, side='right') - 1, 0, len(xs) - 2)
    h = xs[i + 1] - xs[i]
    u = np.clip((xv - xs[i]) / h, 0, 1)
    out = ((2 * u**3 - 3 * u**2 + 1) * ys[i]
           + (u**3 - 2 * u**2 + u) * h * sl[i, 1]
           + (-2 * u**3 + 3 * u**2) * ys[i + 1]
           + (u**3 - u**2) * h * sl[i + 1, 0])
    out = np.where(xv <= xs[0], ys[0], out)
    out = np.where(xv >= xs[-1], ys[-1], out)
    j = np.clip(np.searchsorted(xs, xv), 0, len(xs) - 1)
    snap_mask = np.abs(xs[j] - xv) <= snap
    out = np.where(snap_mask, ys[j], out)
    j2 = np.clip(j - 1, 0, len(xs) - 1)
    snap2 = np.abs(xs[j2] - xv) <= snap
    out = np.where(snap2, ys[j2], out)
    return out


def rig_matrices(rig, domain='blender'):
    res = rig.get('rail_resolution', 64)
    cs, cfr = E._rail_table(rig['camera_rail'], rig['start'], rig['end'], res)
    as_, afr = E._rail_table(rig['aim_rail'], rig['look'], rig['target'], res)

    def pt(samples, fr, frac):
        frac = min(max(float(frac), 0.0), 1.0)
        i = min(max(int(np.searchsorted(fr, frac, side='right')) - 1, 0),
                len(samples) - 2)
        span = fr[i + 1] - fr[i]
        u = 0.0 if span <= 0 else (frac - fr[i]) / span
        return samples[i] + u * (samples[i + 1] - samples[i])

    frames = np.arange(1, GEN_END + 1, dtype=float)
    if domain == 'blender':
        pct = _eval_keys(RG.scale_dolly_keys(rig['dolly_keys']), frames)
        dolly = pct / 100.0
        aimf = _eval_keys(RG.scale_remap_keys(rig['aim_remap_keys']), pct)
    else:
        dolly = _eval_keys(rig['dolly_keys'], frames)
        aimf = _eval_keys(rig['aim_remap_keys'], dolly)
    return [E.track_to(pt(cs, cfr, d), pt(as_, afr, a))
            for d, a in zip(dolly, aimf)]


_CACHE = {}


def _intended_cached(cam):
    # plants mutate dolly/remap/start, never the intended path inputs
    # (mf9 orbit/decay, rail leg 1, reference_path): cache across plants
    if 'intended' not in _CACHE:
        _CACHE['intended'] = intended(cam)
    return _CACHE['intended']


def check(cam):
    rig = cam.get('rig')
    if not isinstance(rig, dict):
        return ['camera.rig missing or not an object: %r' % (rig,)], {}
    fails, notes = [], {}
    try:
        S.validate_keys(rig['dolly_keys'], 'dolly_keys')
        S.validate_keys(RG.scale_dolly_keys(rig['dolly_keys']),
                        'dolly_keys percent')
        S.validate_keys(RG.scale_remap_keys(rig['aim_remap_keys']),
                        'aim_remap_keys percent')
    except Exception as e:  # noqa: BLE001
        fails.append('sparse_keys validate: %r' % (e,))
    mf9 = rig.get('mf9') or {}
    if mf9.get('scope_gen') != [1, GEN_END]:
        fails.append('mf9 scope_gen %r != [1, %d]'
                     % (mf9.get('scope_gen'), GEN_END))
    ipos, iaim, theta, ev, mw, keys, tip, hub, cone = _intended_cached(cam)
    ang_start = angle_deg(np.array(rig['start'], float) - tip, cone)
    notes['angle_start_deg'] = round(float(ang_start), 4)
    if ang_start < 25.0 - 1e-6:
        fails.append('MF9 angle off mean axis %.4f deg < 25' % ang_start)
    iang = np.degrees(np.arccos(np.clip(
        (ipos - tip) @ cone / np.linalg.norm(ipos - tip, axis=1), -1, 1)))
    notes['angle_min_intended_deg'] = round(float(iang.min()), 4)
    notes['theta_last_nonzero_gen'] = int(np.max(np.nonzero(theta < -1e-9)) + 1)
    if iang.min() < 25.0 - 1e-6:
        fails.append('intended angle min %.4f deg < 25' % iang.min())
    # subject points: tip, hub, heads, drawn layout origins (3 frames)
    pts = [tip, hub]
    for k in keys:
        if k.startswith('Head | ') or k == 'House mean • head':
            pts.append(np.asarray(mw[349, keys.index(k)], float)[:, 3])
    layout = list(json.load(open(P('unit6-build/spec/layout.json')))['objects'])
    col = np.memmap(P('unit6-build/dump/v5g.col.f32'), dtype=np.float32,
                    mode='r').reshape(ev['n_frames'], -1, 4)
    seen = set()
    for fr in (349, 1500, 2100):
        for n in layout:
            if (n in keys and n not in seen
                    and not n.startswith('Distant | hearth')
                    and col[fr, keys.index(n), 3] > 0.01):
                seen.add(n)
                pts.append(np.asarray(mw[fr, keys.index(n)], float)[:, 3])
    pts = np.array(pts)

    def px_err(M, Mi):
        qs, ok = [], None
        for X in (M, Mi):
            rel = (np.linalg.inv(X)[:3, :3] @ (pts - X[:3, 3]).T).T
            qs.append(np.stack(
                [640 + 1244.444444 * rel[:, 0] / -rel[:, 2],
                 360 - 1244.444444 * rel[:, 1] / -rel[:, 2]], 1))
            if X is M:
                ok = -rel[:, 2] > 0.03
        ok = (ok & (qs[1][:, 0] > -100) & (qs[1][:, 0] < 1380)
              & (qs[1][:, 1] > -100) & (qs[1][:, 1] < 820))
        return float(np.linalg.norm(qs[0][ok] - qs[1][ok], axis=1).max())

    mats = rig_matrices(rig, 'blender')
    mats_se = rig_matrices(rig, 'spec_eval')
    worst = (0.0, None)
    worst_se = (0.0, None)
    drift, prev = 0.0, {}
    for f in range(1, GEN_END + 1):
        Mi = E.track_to(ipos[f - 1], iaim[f - 1])
        e = px_err(mats[f - 1], Mi)
        if e > worst[0]:
            worst = (e, f)
        e2 = px_err(mats_se[f - 1], Mi)
        if e2 > worst_se[0]:
            worst_se = (e2, f)
        for hd in HOLDS:
            if hd[0] <= f <= hd[1]:
                if hd in prev:
                    drift = max(drift, float(np.linalg.norm(
                        mats[f - 1][:3, 3] - prev[hd])))
                prev[hd] = mats[f - 1][:3, 3].copy()
    notes['worst_projected_err_px'] = round(worst[0], 4)
    notes['worst_frame'] = worst[1]
    notes['worst_projected_err_px_spec_eval'] = round(worst_se[0], 4)
    notes['worst_frame_spec_eval'] = worst_se[1]
    notes['hold_camera_drift_world'] = drift
    notes['subject_points'] = len(pts)
    notes['dolly_keys'] = len(rig['dolly_keys'])
    notes['aim_remap_keys'] = len(rig['aim_remap_keys'])
    notes['rail_points'] = len(rig['camera_rail'])
    if worst[0] > 0.05:
        fails.append('worst projected error %.4f px at f%d > 0.05'
                     % (worst[0], worst[1]))
    if drift > 1e-12:  # float noise in hermite eval; 1e-12 world = 0 px
        fails.append('hold drift %.3e world (camera moves in a hold)' % drift)
    dolly = _eval_keys(rig['dolly_keys'],
                       np.arange(1, GEN_END + 1, dtype=float))
    if np.diff(dolly).min() < -1e-9:
        fails.append('dolly not monotonic: min step %.3e'
                     % np.diff(dolly).min())
    if dolly[-1] < 1.0 - 1e-9:
        fails.append('dolly ends %.6f < 1 (rig frozen before GEN %d)'
                     % (dolly[-1], GEN_END))
    return fails, notes


def main():
    cam = json.load(open(P('unit6-build/spec/camera.json')))
    fails, notes = check(cam)
    for k, v in notes.items():
        print(k, v)
    print('FAIL', fails) if fails else print('PASS')
    # known-bads on copies
    bad = copy.deepcopy(cam)  # un-rotate start: back on the mean axis
    mf9 = bad['rig']['mf9']
    tip = np.array(mf9['pivot_tip'], float)
    u = np.array(mf9['orbit_axis_camera_right'], float)
    bad['rig']['start'] = (tip + rot_about(
        np.array(bad['rig']['start'], float) - tip, u,
        -mf9['orbit_deg'])).tolist()
    f1, _ = check(bad)
    print('plant on-axis fails:', [x for x in f1 if 'MF9 angle' in x])
    assert any('MF9 angle' in x for x in f1)
    bad2 = copy.deepcopy(cam)  # dolly creep through the long hold
    for k in bad2['rig']['dolly_keys']:
        if k['co'][0] == 1617:
            k['co'][1] += 0.001
            k['hl'][1] += 0.001
            k['hr'][1] += 0.001
    f2, _ = check(bad2)
    print('plant dolly-creep fails:', f2)
    assert any('hold drift' in x or 'projected error' in x for x in f2)
    bad3 = copy.deepcopy(cam)  # rig frozen after C1+C2 (pre-C34 shape)
    bad3['rig']['dolly_keys'] = [k for k in bad3['rig']['dolly_keys']
                                 if k['co'][0] <= C12_END]
    f3, _ = check(bad3)
    print('plant frozen-after-1319 fails:', f3)
    assert any('frozen' in x or 'projected error' in x for x in f3)
    bad4 = copy.deepcopy(cam)  # sparse gap <= 0.01 on percent domain
    bad4['rig']['aim_remap_keys'].insert(
        1, dict(co=[0.00005, 0.00005], hl=[0.0, 0.0], hr=[0.0001, 0.0001],
                ipo='LINEAR', h1='FREE', h2='FREE'))
    f4, _ = check(bad4)
    print('plant sparse-gap fails:', f4)
    assert any('sparse_keys validate' in x for x in f4)
    f5, _ = check(dict(cam, rig='TODO_DUMP:rig'))
    print('plant TODO rig fails:', f5)
    assert f5 and 'not an object' in f5[0]
    print('plants PASS')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
