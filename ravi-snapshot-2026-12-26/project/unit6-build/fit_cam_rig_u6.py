"""U6-CAM-RIG: sparse camera rig for Unit 6 C1+C2 (GEN 1-1319), MF9 off-axis.

Method (Unit 5 pattern unit5-build/fit_cam_rig_u5.py, reviewed right way;
kit/rigs.camera_dolly_rig curved variant, Blender 4.3 manual Follow Path
fixed position + Track To): one eased 'dolly' controller drives a Bezier
camera rail and an aim rail through a remap driver curve, Track To target.

Reference (spec/camera.json reference_path, accepted v5g dump): camera holds
GEN 1-758, moves 759-787, holds 787-1319, exactly on the mean-arrow axis
(hub -> Mean head -> camera are collinear, angle 0 deg), so cones point at
the lens and read end-on as balls (MF9, work/u6-gen-inputs/README.md).

MF9 intended difference (declared, measured below): the whole rig (camera
rail + aim rail) is rotated rigidly by 25 deg about the mean tip, around the
reference camera-right axis (pitch orbit: camera raised above the axis).
Distance camera->tip and tip-at-frame-centre are preserved exactly; the
angle at the tip between tip->camera and the cone direction hub->tip goes
0 -> 25 deg. Options measured on drawn-object origins (v5g 1-1322, layout
objects + fleet/mean heads, excl. the Distant hearth pair which sits at the
camera, depth 0.036, unprojectable in the reference too): pure side orbit
puts Drum 1/3 origins out of frame for ~540 frames, pitch the other way
puts drum lamps out; pitch -25 (this rig) keeps every drawn subject origin
in frame with a larger minimum margin than the reference. Cost, declared:
the hub (arrow convergence / grid centre) projects above the top edge
(y ~ -119 px at 1280x720) instead of frame centre; the mean shaft reads
diagonally up-screen to it. A diagonal orbit + 10% dolly-back would bring
the hub to y ~ -36 px at 9% smaller subject; not built (subject size and
centre preserved instead), reported for Hadi's draft judgment.

Dolly keys are a greedy hermite fit to the reference move profile
(reference_path location keys, normalised between the held framings), not
the spec-fill placeholder linear 758->1319 creep (that moved through the
whole C2 hold). Held framings are exact; hold drift 0 px by construction
and measured. Later chunks C3/C4 (GEN 1320-2323, camera swing) are TODO
owner U6-CAM-RIG-C34: this rig holds the C2 framing past 1319 (CONSTANT
extrapolation) until that job extends the rails.

C1+C2 history above (U6-CAM-RIG, --c12). Default run is U6-CAM-RIG-C34:
extend the rig to GEN 2323 (see build_full), --merge writes
spec/camera.json rig + intended declaration. Proof:
unit6-build/check_cam_rig_u6.py.
"""
import json, math, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import spec_eval as E, sparse_keys as S  # noqa: E402
P = lambda *a: os.path.join(ROOT, *a)
GEN_END = 1319
HOLD1 = (1, 758)
MOVE = (758, 787)
HOLD2 = (787, GEN_END)
MF9_DEG = 25.0


def refuse(msg):
    raise SystemExit('U6-CAM-RIG refuse: ' + msg)


def load_inputs():
    cam_p = P('unit6-build/spec/camera.json')
    if not os.path.isfile(cam_p):
        refuse('missing input unit6-build/spec/camera.json')
    cam = json.load(open(cam_p))
    rig0 = cam.get('rig')
    if not isinstance(rig0, dict):
        refuse('spec/camera.json rig missing or not an object: %r' % (rig0,))
    for k in ('start', 'end', 'look', 'target'):
        v = rig0.get(k)
        if not (isinstance(v, list) and len(v) == 3
                and all(isinstance(x, (int, float)) and not isinstance(x, bool)
                        and math.isfinite(x) for x in v)):
            refuse('spec/camera.json rig.%s not a finite 3-vector: %r' % (k, v))
    rp = cam.get('reference_path', {}).get('keys')
    if not isinstance(rp, dict) or not all(
            isinstance(rp.get('location_%d' % i), list) and rp['location_%d' % i]
            for i in range(3)):
        refuse('spec/camera.json reference_path.keys.location_0/1/2 missing or empty')
    hub_p = P('unit6-build/spec-hub-fill.json')
    if not os.path.isfile(hub_p):
        refuse('missing input unit6-build/spec-hub-fill.json')
    hubs = json.load(open(hub_p)).get('hubs')
    if not isinstance(hubs, dict) or 'Hub | local' not in hubs:
        refuse('spec-hub-fill.json hubs.Hub | local missing')
    dump_p = P('unit6-build/dump/v5g.json')
    if not os.path.isfile(dump_p):
        refuse('missing accepted dump unit6-build/dump/v5g.json')
    ev = json.load(open(dump_p))
    if 'Mean • head' not in ev.get('keys', []):
        refuse('dump v5g.json keys has no Mean • head (mean tip)')
    return cam, np.array(hubs['Hub | local'], float), ev


def dump_tip(ev):
    keys = ev['keys']
    mw = np.memmap(P('unit6-build/dump/v5g.mw.f32'), dtype=np.float32,
                   mode='r').reshape(ev['n_frames'], -1, 12)
    tip = np.asarray(mw[0, keys.index('Mean • head')], float).reshape(3, 4)[:, 3]
    heads = {}
    for k in keys:
        if k.startswith('Head | '):
            heads[k] = np.asarray(mw[0, keys.index(k)], float).reshape(3, 4)[:, 3]
    return tip, heads


def rot_about(v, u, deg):
    t = math.radians(deg)
    return (v * math.cos(t) + np.cross(u, v) * math.sin(t)
            + u * np.dot(u, v) * (1 - math.cos(t)))


def angle_deg(a, b):
    c = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def framing_census(ev, cam_pos_of_frame, aim):
    """Drawn subject origins in/out of 1280x720 over v5g 1-1322 (C1+C2).
    Subject = spec layout objects + mean/fleet heads, excl. Distant hearth
    pair (at the camera, depth 0.036, unprojectable in reference too)."""
    keys = ev['keys']
    layout = list(json.load(open(P('unit6-build/spec/layout.json')))['objects'])
    names = [n for n in layout if n in keys
             and not n.startswith('Distant | hearth')]
    names += ['Mean • head'] + [k for k in keys if k.startswith('Head | ')]
    idx = [keys.index(n) for n in names]
    nfr = 1322
    mw = np.memmap(P('unit6-build/dump/v5g.mw.f32'), dtype=np.float32,
                   mode='r').reshape(ev['n_frames'], -1, 12)
    col = np.memmap(P('unit6-build/dump/v5g.col.f32'), dtype=np.float32,
                    mode='r').reshape(ev['n_frames'], -1, 4)
    pres = np.memmap(P('unit6-build/dump/v5g.pres.u8'), dtype=np.uint8,
                     mode='r').reshape(ev['n_frames'], -1)
    pos = np.asarray(mw[:nfr, idx, :], float).reshape(nfr, -1, 3, 4)[:, :, :, 3]
    drawn = (pres[:nfr, idx] > 0) & (col[:nfr, idx, 3] > 0.01)
    worst = [1e18, -1e18, 1e18, -1e18]
    out = tot = 0
    for f in range(nfr):
        cm = E.track_to(cam_pos_of_frame(f), aim)
        pts = pos[f][drawn[f]]
        if not len(pts):
            continue
        rel = (np.linalg.inv(cm)[:3, :3] @ (pts - cm[:3, 3]).T).T
        ok = -rel[:, 2] > 0.01
        q = np.stack([640 + 1244.444444 * rel[ok, 0] / -rel[ok, 2],
                      360 - 1244.444444 * rel[ok, 1] / -rel[ok, 2]], axis=1)
        tot += len(q)
        out += int(((q[:, 0] < 0) | (q[:, 0] > 1280)
                    | (q[:, 1] < 0) | (q[:, 1] > 720)).sum())
        worst[0] = min(worst[0], q[:, 0].min()); worst[1] = max(worst[1], q[:, 0].max())
        worst[2] = min(worst[2], q[:, 1].min()); worst[3] = max(worst[3], q[:, 1].max())
    margin = min(worst[0], 1280 - worst[1], worst[2], 720 - worst[3])
    return dict(bbox=[round(float(x), 1) for x in worst], out=out, total=tot,
                min_margin_px=round(float(margin), 1))


def hermite_keys(xs, ys, slopes):
    out = []
    for i, (x, y) in enumerate(zip(xs, ys)):
        dxl = (x - xs[i - 1]) / 3.0 if i > 0 else 1.0 / 3.0
        dxr = (xs[i + 1] - x) / 3.0 if i < len(xs) - 1 else 1.0 / 3.0
        out.append(dict(co=[float(x), float(y)],
                        hl=[float(x - dxl), float(y - slopes[i] * dxl)],
                        hr=[float(x + dxr), float(y + slopes[i] * dxr)],
                        ipo='BEZIER', h1='FREE', h2='FREE'))
    return out


def fit_dolly(cam, a, b):
    """Greedy hermite fit to reference move profile; returns (keys, worst
    |t_fit - t_ref_norm| over GEN 1-1319). Holds exact 0 / 1."""
    rp = cam['reference_path']['keys']
    frames = np.arange(1, GEN_END + 1)
    pos = np.stack([[S.eval_fcurve(rp['location_%d' % i], int(f), 'CONSTANT')
                     for f in frames] for i in range(3)], axis=1)
    d = b - a
    t = (pos - a) @ d / (d @ d)
    t0, t1 = t[MOVE[0] - 1], t[MOVE[1] - 1]
    tn = np.clip((t - t0) / (t1 - t0), 0.0, 1.0)
    tn[:MOVE[0]] = 0.0
    tn[MOVE[1] - 1:] = 1.0

    def slope(f):
        if f <= MOVE[0] or f >= MOVE[1]:
            return 0.0
        return float((tn[f] - tn[f - 2]) / 2.0)  # central diff, tn index f-1

    xs = [1, MOVE[0], MOVE[1], GEN_END]
    for _ in range(40):
        ys = [float(tn[x - 1]) for x in xs]
        keys = hermite_keys(xs, ys, [slope(x) for x in xs])
        fit = np.array([S.eval_fcurve(keys, int(f), 'CONSTANT') for f in frames])
        err = np.abs(fit - tn)
        worst_f = int(frames[int(np.argmax(err))])
        if err.max() <= 2e-4 or worst_f in xs:
            return keys, float(err.max()), tn
        xs = sorted(xs + [worst_f])
    refuse('dolly fit did not converge')


def straight_rail(p, q):
    p, q = np.asarray(p, float), np.asarray(q, float)
    return [dict(co=p.tolist(), hl=p.tolist(), hr=(p + (q - p) / 3).tolist()),
            dict(co=q.tolist(), hl=(q - (q - p) / 3).tolist(), hr=q.tolist())]


def build():
    cam, hub, ev = load_inputs()
    rig0 = cam['rig']
    a, b = np.array(rig0['start'], float), np.array(rig0['end'], float)
    look0, target0 = np.array(rig0['look'], float), np.array(rig0['target'], float)
    tip, heads = dump_tip(ev)
    axis = (hub - tip) / np.linalg.norm(hub - tip)   # tip -> hub
    cone = -axis                                     # hub -> tip (cone dir)
    ang_before = angle_deg(a - tip, cone)
    # reference camera basis: right vector is the pitch-orbit axis
    right = E.track_to(a, hub)[:3, 0]
    up = E.track_to(a, hub)[:3, 1]
    R = lambda p, u, deg: tip + rot_about(np.asarray(p, float) - tip, u, deg)

    # --- options, measured (framing census, drawn origins v5g 1-1322) ---
    camidx = ev['keys'].index('Camera • continuous')
    mw = np.memmap(P('unit6-build/dump/v5g.mw.f32'), dtype=np.float32,
                   mode='r').reshape(ev['n_frames'], -1, 12)
    refpos = np.asarray(mw[:1322, camidx, :], float).reshape(-1, 3, 4)[:, :, 3]
    options = {}
    for label, u, deg, k in [('reference', right, 0.0, 1.0),
                             ('pitch-25_k1.0_recommended', right, -MF9_DEG, 1.0),
                             ('pitch+25_k1.0', right, MF9_DEG, 1.0),
                             ('side+25_k1.0', up, MF9_DEG, 1.0),
                             ('side-25_k1.0', up, -MF9_DEG, 1.0)]:
        options[label] = framing_census(
            ev, lambda f, u=u, deg=deg, k=k: tip + k * rot_about(refpos[f] - tip, u, deg),
            tip)
        print('option', label, options[label])

    # --- recommended rig: rigid -25 deg pitch rotation about the tip ---
    start, end = R(a, right, -MF9_DEG), R(b, right, -MF9_DEG)
    look, target = R(look0, right, -MF9_DEG), R(target0, right, -MF9_DEG)
    dolly_keys, dolly_err, _tn = fit_dolly(cam, a, b)
    aim_remap_keys = [dict(co=[0.0, 0.0], hl=[-1 / 3, 0.0], hr=[1 / 3, 0.0],
                           ipo='LINEAR', h1='FREE', h2='FREE'),
                      dict(co=[1.0, 1.0], hl=[2 / 3, 1.0], hr=[4 / 3, 1.0],
                           ipo='LINEAR', h1='FREE', h2='FREE')]
    S.validate_keys(dolly_keys, 'dolly_keys')
    S.validate_keys(aim_remap_keys, 'aim_remap_keys')
    ang_after = angle_deg(start - tip, cone)
    head_angs = {n: round(angle_deg(start - h, (h - hub) / np.linalg.norm(h - hub)), 2)
                 for n, h in sorted(heads.items())}
    cm1 = E.track_to(start, look)
    hub_px = E.project(cm1, hub)
    rig = dict(
        method='Bezier dolly-track rails + Track To (Unit 5 U5-CAM-RIG pattern); '
               'MF9 rigid -25deg pitch orbit about mean tip, aim rail rotated with '
               'camera rail so tip stays frame centre',
        moves=[dict(what='hold', frames=list(HOLD1)),
               dict(what='move', frames=list(MOVE)),
               dict(what='hold', frames=list(HOLD2))],
        controller='Camera rig | controller', prop='dolly',
        start=start.tolist(), end=end.tolist(),
        look=look.tolist(), target=target.tolist(),
        track='TRACK_NEGATIVE_Z', up='UP_Y', constraint='TRACK_TO',
        rail_resolution=64,
        camera_rail=straight_rail(start, end),
        aim_rail=straight_rail(look, target),
        dolly_keys=dolly_keys, aim_remap_keys=aim_remap_keys,
        mf9=dict(
            intended_difference='camera moved off mean-arrow axis (MF9): rigid '
                                '-25deg pitch orbit about mean tip; subject centre '
                                'and camera-tip distance preserved; hub/grid centre '
                                'moves from frame centre to above top edge',
            pivot_tip=tip.tolist(), hub=hub.tolist(),
            orbit_axis_camera_right=right.tolist(), orbit_deg=-MF9_DEG,
            angle_off_mean_axis_deg_before=round(float(ang_before), 4),
            angle_off_mean_axis_deg_after=round(float(ang_after), 4),
            angle_at_fleet_heads_deg_after=head_angs,
            hub_px_after=[round(float(x), 1) for x in hub_px],
            framing_options=options,
            scope_gen=[1, GEN_END],
            todo_later_chunks='C3 GEN 1320-1835 + C4 GEN 1836-2323 camera swing '
                              'not fitted; rig holds C2 framing past 1319; '
                              'owner U6-CAM-RIG-C34'),
    )
    fill = dict(job='U6-CAM-RIG',
                _status='rig fill C1+C2 GEN 1-1319; merge rig keys only into '
                        'spec/camera.json after REV-U6-SPEC-FILL closes',
                intended_difference_entry=dict(
                    object='Camera • continuous', channel='matrix',
                    span_gen=[1, GEN_END], kind='intended',
                    reason='MF9 camera -25deg pitch orbit about mean tip: angle '
                           'off mean axis 0.0001 -> 25.0 deg, tip centre and '
                           'camera-tip distance preserved, hub above top edge; '
                           'compare must judge GEN camera against rig.mf9 '
                           'intended path, not reference_path'),
                rig=rig,
                proof=dict(by='U6-CAM-RIG',
                           check='unit6-build/check_cam_rig_u6.py',
                           dolly_fit_worst_t_err=dolly_err))
    return cam, fill


def main_c12():
    cam, fill = build()
    if '--merge' in sys.argv:
        cam['rig'] = fill['rig']
        cam['_status'] = ('rig fitted U6-CAM-RIG Dec 26 2026 C1+C2 GEN 1-1319, '
                          'MF9 -25deg pitch orbit about mean tip; C3/C4 TODO '
                          'owner U6-CAM-RIG-C34')
        cam['proof'] = fill['proof']
        json.dump(cam, open(P('unit6-build/spec/camera.json'), 'w'), indent=1)
        print('merged rig into unit6-build/spec/camera.json')
    else:
        os.makedirs(P('unit6-build/spec-pending'), exist_ok=True)
        json.dump(fill, open(P('unit6-build/spec-pending/camera-rig-fill.json'), 'w'),
                  indent=1)
        print('wrote unit6-build/spec-pending/camera-rig-fill.json')
    r = fill['rig']
    print('start', [round(x, 6) for x in r['start']], 'end', [round(x, 6) for x in r['end']])
    print('angle before/after deg', r['mf9']['angle_off_mean_axis_deg_before'],
          r['mf9']['angle_off_mean_axis_deg_after'])
    print('dolly keys', [(k['co'][0], round(k['co'][1], 4)) for k in r['dolly_keys']])
    print('dolly fit worst t err', fill['proof']['dolly_fit_worst_t_err'])
    ha = r['mf9']['angle_at_fleet_heads_deg_after'].values()
    print('fleet head angle after deg min', min(ha), 'max', max(ha),
          'hub_px_after', r['mf9']['hub_px_after'])




# --- U6-CAM-RIG-C34: extend the rig to C3+C4 (GEN 1320-2323) -------------
# Reference camera (accepted v5g dump, GEN retime map B) swings off the mean
# axis itself in C3: angle at the mean tip 0 -> 92.23 deg over GEN 1319-1421,
# then pull-back 1617-1800 and two house moves 2040-2154 / 2175-2253 (moves
# detected from the dump camera matrix, eps 1e-7, never from notes). MF9
# intended path, whole film, one rule: orbit the reference pos/aim about the
# mean tip by theta(f) = -25deg * clamp((50 - ang_ref(f)) / 50, 0, 1), where
# ang_ref is the reference angle at the tip between tip->camera and the cone
# direction hub->tip. C1+C2 ang_ref = 0, theta = -25 exactly (the reviewed
# U6-CAM-RIG rig, preserved: first rail leg + dolly keys rescaled by the leg's
# arc fraction, matrices verbatim, measured in the proof); theta decays to 0
# as the swing itself passes 50 deg off axis (GEN 1391), so C3/C4 keep the
# reference composition and the intended angle stays >= 25 deg every frame
# (measured min in the proof). Holds: reference pos/aim forced constant at
# the held framing (reference creep <= 5e-6 in the 1421-1617 plateau), dolly
# flat, drift 0 by construction and measured.
# Rig shape: Unit 4 pattern (fit_cam_rig_u4.py, reviewed): Bezier rails with
# one knot per move frame exact through the intended pos/aim, concatenated at
# shared hold poses; ONE dolly property, hermite keys greedy-fitted to the
# knot arc fractions (tol 5e-7); aim through a remap driver curve, hermite
# keys greedy-fitted to knot aim fractions (x gap >= 1.1e-4 so percent-domain
# gaps > 0.01, Blender never merges them). Sparse keys validate both domains.
GEN_END_FULL = 2323
DECAY_DEG = 50.0
MOVES_FULL = [(758, 787), (1319, 1421), (1617, 1800), (2040, 2154),
              (2175, 2253)]
HOLDS_FULL = [(1, 758), (787, 1319), (1421, 1617), (1800, 2040),
              (2154, 2175), (2253, 2323)]


def _gen_camera(ev):
    """Reference camera pos/aim per GEN frame from the v5g dump (retime B)."""
    import timing
    ret = json.load(open(P('work/u6-gen-inputs/retime.json')))
    mb = ret['map_B']
    edits = ([(i['insert_after'], i['frames']) for i in mb['inserts']]
             + [(c['remove'][0] - 1, -c['frames']) for c in mb['cuts']])
    W = timing.remap_fn(edits)
    removed = set()
    for c in mb['cuts']:
        removed.update(range(c['remove'][0], c['remove'][1] + 1))
    g2s = np.zeros(GEN_END_FULL + 1, int)
    for f in range(1, ev['n_frames'] + 1):
        if f not in removed:
            g2s[W(f)] = f
    for g in range(1, GEN_END_FULL + 1):
        if g2s[g] == 0:
            g2s[g] = g2s[g - 1]
    keys = ev['keys']
    mw = np.memmap(P('unit6-build/dump/v5g.mw.f32'), dtype=np.float32,
                   mode='r').reshape(ev['n_frames'], -1, 3, 4)
    cam = np.asarray(mw[g2s[1:] - 1, keys.index('Camera • continuous')],
                     float)
    pos = cam[:, :, 3].copy()
    fwd = -cam[:, :, 2] / np.linalg.norm(cam[:, :, 2], axis=1)[:, None]
    aim = pos + fwd * 0.5
    # moves detected, not typed: matrix change to next frame > 1e-7
    d = np.maximum(np.abs(np.diff(pos, axis=0)).max(1),
                   np.abs(np.diff(fwd, axis=0)).max(1))
    runs = []
    for i, x in enumerate(d):
        if x > 1e-7:
            if runs and i + 1 <= runs[-1][1]:
                runs[-1][1] = i + 2
            else:
                runs.append([i + 1, i + 2])
    if [tuple(r) for r in runs] != MOVES_FULL:
        refuse('detected camera moves %r != declared %r' % (runs, MOVES_FULL))
    return pos, aim, mw, keys


def _rot_rows(v, u, deg):
    t = np.radians(deg)
    c, s = np.cos(t)[:, None], np.sin(t)[:, None]
    return (v * c + np.cross(np.broadcast_to(u, v.shape), v) * s
            + u * (v @ u)[:, None] * (1 - c))


def intended_path(cam, ev):
    """(ipos, iaim, theta, ang_ref) per GEN frame 1-2323, MF9 rule above.
    C1+C2 intended is the reviewed segment profile (reference move profile
    on the held-framing segment, holds forced), not the raw reference pos:
    raw pos leaves the segment by up to 0.158 px projected at GEN 782."""
    rig0 = cam['rig']
    mf9 = rig0['mf9']
    tip = np.array(mf9['pivot_tip'], float)
    hub = np.array(mf9['hub'], float)
    u = np.array(mf9['orbit_axis_camera_right'], float)
    cone = (tip - hub) / np.linalg.norm(tip - hub)
    pos, aim, mw, keys = _gen_camera(ev)
    for a, b in HOLDS_FULL:
        pos[a - 1:b] = pos[a - 1]
        aim[a - 1:b] = aim[a - 1]
    ang = np.degrees(np.arccos(np.clip(
        (pos - tip) @ cone / np.linalg.norm(pos - tip, axis=1), -1, 1)))
    theta = -MF9_DEG * np.clip((DECAY_DEG - ang) / DECAY_DEG, 0, 1)
    ipos = tip + _rot_rows(pos - tip, u, theta)
    iaim = tip + _rot_rows(aim - tip, u, theta)
    # C1+C2 segment profile, exactly as U6-CAM-RIG / check_cam_rig_u6
    a = tip + rot_about(np.array(rig0['start'], float) - tip, u, MF9_DEG)
    b = tip + rot_about(np.array(rig0['end'], float) - tip, u, MF9_DEG)
    look0 = tip + rot_about(np.array(rig0['look'], float) - tip, u, MF9_DEG)
    tgt0 = tip + rot_about(np.array(rig0['target'], float) - tip, u, MF9_DEG)
    rp = cam['reference_path']['keys']
    frames = np.arange(1, GEN_END + 1)
    rpos = np.stack([[S.eval_fcurve(rp['location_%d' % i], int(f), 'CONSTANT')
                      for f in frames] for i in range(3)], axis=1)
    dv = b - a
    t = (rpos - a) @ dv / (dv @ dv)
    tn = np.clip((t - t[MOVE[0] - 1]) / (t[MOVE[1] - 1] - t[MOVE[0] - 1]), 0, 1)
    tn[:MOVE[0]] = 0.0
    tn[MOVE[1] - 1:] = 1.0
    ipos[:GEN_END] = tip + _rot_rows(a + tn[:, None] * dv - tip, u,
                                     np.full(GEN_END, -MF9_DEG))
    iaim[:GEN_END] = tip + _rot_rows(
        look0 + tn[:, None] * (tgt0 - look0) - tip, u,
        np.full(GEN_END, -MF9_DEG))
    return ipos, iaim, theta, ang, pos, aim, mw, keys


def _knot_rail(pts):
    P_ = [np.asarray(p, float) for p in pts]
    out = []
    for i in range(len(P_)):
        if i == 0:
            t = (P_[1] - P_[0]) / 3.0
        elif i == len(P_) - 1:
            t = (P_[-1] - P_[-2]) / 3.0
        else:
            t = (P_[i + 1] - P_[i - 1]) / 6.0
        out.append(dict(co=P_[i].tolist(), hl=(P_[i] - t).tolist(),
                        hr=(P_[i] + t).tolist()))
    return out


def _concat(legs):
    out = list(legs[0])
    for leg in legs[1:]:
        out = (out[:-1]
               + [dict(co=out[-1]['co'], hl=out[-1]['hl'], hr=leg[0]['hr'])]
               + leg[1:])
    return out


def _knot_fracs(rail, first, last, res=64):
    samples, fr = E._rail_table(rail, first, last, res)
    return ([float(fr[k * res]) for k in range(len(rail))],
            float(np.linalg.norm(np.diff(samples, axis=0), axis=1).sum()))


def _hermite_keys(xs, ys, slopes):
    out = []
    for i, (x, y) in enumerate(zip(xs, ys)):
        dxl = (x - xs[i - 1]) / 3.0 if i > 0 else 1.0 / 3.0
        dxr = (xs[i + 1] - x) / 3.0 if i < len(xs) - 1 else 1.0 / 3.0
        out.append(dict(co=[float(x), float(y)],
                        hl=[float(x - dxl), float(y - slopes[i][0] * dxl)],
                        hr=[float(x + dxr), float(y + slopes[i][1] * dxr)],
                        ipo='BEZIER', h1='FREE', h2='FREE'))
    return out


def _eval_hermite(xs, ys, slopes, xv):
    xs = np.array(xs, float); ys = np.array(ys, float)
    sl = np.array(slopes, float); xv = np.array(xv, float)
    i = np.clip(np.searchsorted(xs, xv, side='right') - 1, 0, len(xs) - 2)
    h = xs[i + 1] - xs[i]
    u = np.clip((xv - xs[i]) / h, 0, 1)
    return ((2 * u**3 - 3 * u**2 + 1) * ys[i]
            + (u**3 - 2 * u**2 + u) * h * sl[i, 1]
            + (-2 * u**3 + 3 * u**2) * ys[i + 1]
            + (u**3 - u**2) * h * sl[i + 1, 0])


def _fit_dolly(target, rig0, leg1_frac):
    """Hermite dolly keys: C1+C2 keys verbatim rescaled by leg1 arc fraction
    (same frames, values/slopes x leg1_frac, so C1+C2 matrices are verbatim),
    greedy keys after GEN 1319 to |fit - knot arc fraction| <= 5e-7."""
    old_sl = {}
    for k in rig0['dolly_keys']:
        old_sl[int(k['co'][0])] = (
            (k['co'][1] - k['hl'][1]) / (k['co'][0] - k['hl'][0]) * leg1_frac,
            (k['hr'][1] - k['co'][1]) / (k['hr'][0] - k['co'][0]) * leg1_frac)

    def slopes(xs):
        out = []
        for x in xs:
            if x in old_sl and x < GEN_END:
                out.append(old_sl[x])
                continue
            c = None
            for a, b in MOVES_FULL:
                if a < x < b:
                    c = float((target[x] - target[x - 2]) / 2.0)
            if c is not None:
                out.append((c, c))
            else:
                l = r = 0.0
                for a, b in MOVES_FULL:
                    if x == b:
                        l = float(target[x - 1] - target[x - 2])
                    if x == a:
                        r = float(target[x] - target[x - 1])
                if x == GEN_END:
                    l = old_sl[GEN_END][0]
                out.append((l, r))
        return out

    xs = sorted(set([1] + [f for mv in MOVES_FULL for f in mv]
                    + [f for hd in HOLDS_FULL for f in hd]
                    + [int(k['co'][0]) for k in rig0['dolly_keys']]))
    for _ in range(600):
        ys = [float(target[x - 1]) for x in xs]
        sl = slopes(xs)
        fit = _eval_hermite(xs, ys, sl, np.arange(1, GEN_END_FULL + 1))
        err = np.abs(fit - target)
        wf = int(err.argmax() + 1)
        if err.max() <= 5e-7 or wf in xs:
            return _hermite_keys(xs, ys, sl), float(err.max()), wf
        xs = sorted(xs + [wf])
    refuse('dolly fit did not converge')


def _fit_remap(dfr, afr, joints):
    """Hermite aim-remap keys greedy to aim-fraction error <= 2e-6 at knots,
    x gap >= 1.1e-4 (percent gap > 0.01: Blender merges closer driver keys).
    Slopes from the knots of the same leg only (joints keep two slopes)."""
    bounds = [0] + list(joints) + [len(dfr) - 1]

    def slopes(idx):
        out = []
        for j in idx:
            lo = max([x for x in bounds if x < j], default=0)
            hi = min([x for x in bounds if x > j], default=len(dfr) - 1)
            l = ((afr[j] - afr[max(lo, j - 2)])
                 / (dfr[j] - dfr[max(lo, j - 2)])) if j > lo else None
            r = ((afr[min(hi, j + 2)] - afr[j])
                 / (dfr[min(hi, j + 2)] - dfr[j])) if j < hi else None
            if j in joints:
                out.append((l if l is not None else r,
                            r if r is not None else l))
            elif l is not None and r is not None:
                c = ((afr[min(hi, j + 2)] - afr[max(lo, j - 2)])
                     / (dfr[min(hi, j + 2)] - dfr[max(lo, j - 2)]))
                out.append((c, c))
            else:
                v = l if l is not None else (r if r is not None else 0.0)
                out.append((v, v))
        return out

    idx = sorted(set([0] + list(joints) + [len(dfr) - 1]))
    for _ in range(600):
        xs = [dfr[i] for i in idx]
        ys = [afr[i] for i in idx]
        sl = slopes(idx)
        err = np.abs(_eval_hermite(xs, ys, sl, dfr) - afr)
        w = int(err.argmax())
        if err.max() <= 2e-6:
            break
        cand = [i for i in range(len(dfr)) if i not in idx
                and min(abs(dfr[i] - dfr[j]) for j in idx) >= 1.1e-4]
        if not cand:
            break
        w = max(cand, key=lambda i: err[i])
        if err[w] <= 2e-6:
            break
        idx = sorted(idx + [w])
    xs = [dfr[i] for i in idx]
    ys = [afr[i] for i in idx]
    return _hermite_keys(xs, ys, slopes(idx)), float(err.max())


def rig_matrix_blender(rig, f):
    """Rig matrix on the domain kit/rigs writes to Blender (percent dolly,
    identity camera remap, scaled aim remap; U4 pattern). spec_eval's 0..1
    evaluation widens sparse_keys' 1e-4 exact-match window 100x on the remap
    and snaps aim near dense remap keys; Blender does not."""
    import rigs as RG
    pct = S.eval_fcurve(RG.scale_dolly_keys(rig['dolly_keys']), f, 'CONSTANT')
    res = rig.get('rail_resolution', 64)
    cf = S.eval_fcurve(RG.identity_remap_keys(), pct, 'CONSTANT')
    pos = E.rail_point(rig['camera_rail'], cf, rig['start'], rig['end'], res)
    af = S.eval_fcurve(RG.scale_remap_keys(rig['aim_remap_keys']), pct,
                       'CONSTANT')
    aim = E.rail_point(rig['aim_rail'], af, rig['look'], rig['target'], res)
    return E.track_to(pos, aim)


def _table_point(samples, fr, frac):
    frac = min(max(float(frac), 0.0), 1.0)
    i = int(np.searchsorted(fr, frac, side='right')) - 1
    i = min(max(i, 0), len(samples) - 2)
    span = fr[i + 1] - fr[i]
    u = 0.0 if span <= 0 else (frac - fr[i]) / span
    return samples[i] + u * (samples[i + 1] - samples[i])


def rig_matrices(rig, domain='blender'):
    """Rig matrices GEN 1-2323, rail tables cached once (spec_eval.rail_point
    re-serialises the 479-point rail for its cache key every call).
    domain 'blender': percent dolly + scaled remap (what Blender sees);
    'spec_eval': 0..1 keys as kit/spec_eval.camera_rig_matrix evaluates."""
    import rigs as RG
    res = rig.get('rail_resolution', 64)
    cs, cfr = E._rail_table(rig['camera_rail'], rig['start'], rig['end'], res)
    as_, afr = E._rail_table(rig['aim_rail'], rig['look'], rig['target'], res)
    if domain == 'blender':
        dk = RG.scale_dolly_keys(rig['dolly_keys'])
        rk = RG.scale_remap_keys(rig['aim_remap_keys'])
        ik = RG.identity_remap_keys()
        dolly = [S.eval_fcurve(ik, S.eval_fcurve(dk, f, 'CONSTANT'),
                               'CONSTANT')
                 for f in range(1, GEN_END_FULL + 1)]
        aimf = [S.eval_fcurve(rk, S.eval_fcurve(dk, f, 'CONSTANT'),
                              'CONSTANT')
                for f in range(1, GEN_END_FULL + 1)]
    else:
        dolly = [S.eval_fcurve(rig['dolly_keys'], f, 'CONSTANT')
                 for f in range(1, GEN_END_FULL + 1)]
        aimf = [S.eval_fcurve(rig['aim_remap_keys'], d, 'CONSTANT')
                for d in dolly]
    return [E.track_to(_table_point(cs, cfr, d), _table_point(as_, afr, a))
            for d, a in zip(dolly, aimf)]


def _subject_points(ev, mw, keys, tip, hub):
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
    return np.array(pts)


def _px_err(M, Mi, pts):
    qs = []
    ok = None
    for X in (M, Mi):
        rel = (np.linalg.inv(X)[:3, :3] @ (pts - X[:3, 3]).T).T
        qs.append(np.stack([640 + 1244.444444 * rel[:, 0] / -rel[:, 2],
                            360 - 1244.444444 * rel[:, 1] / -rel[:, 2]], 1))
        if X is M:
            ok = -rel[:, 2] > 0.03
    # subject = in/near frame under the intended camera (U4 proof window);
    # points projecting thousands of px off frame amplify rotation error
    # by their off-axis distance and are not what the viewer sees
    ok = ok & (qs[1][:, 0] > -100) & (qs[1][:, 0] < 1380) \
        & (qs[1][:, 1] > -100) & (qs[1][:, 1] < 820)
    return float(np.linalg.norm(qs[0][ok] - qs[1][ok], axis=1).max())


def build_full():
    cam, hub, ev = load_inputs()
    rig0 = cam['rig']
    if rig0.get('mf9', {}).get('scope_gen') != [1, GEN_END]:
        # already extended (rerun after merge): rebuild from the C1+C2 leg,
        # which is rail points 0-1 + dolly keys <= GEN_END rescaled back
        refuse('spec/camera.json rig.mf9.scope_gen is %r, not [1, %d]: '
               'restore the U6-CAM-RIG rig before refitting C3+C4'
               % (rig0.get('mf9', {}).get('scope_gen'), GEN_END))
    mf9 = rig0['mf9']
    tip = np.array(mf9['pivot_tip'], float)
    ipos, iaim, theta, ang, rpos, raim, mw, keys = intended_path(cam, ev)
    cam_legs = [json.loads(json.dumps(rig0['camera_rail']))]
    aim_legs = [json.loads(json.dumps(rig0['aim_rail']))]
    frames, knot = [MOVE[0], MOVE[1]], [0, 1]
    for a, b in MOVES_FULL[1:]:
        fs = list(range(a, b + 1))
        cam_legs.append(_knot_rail([ipos[f - 1] for f in fs]))
        aim_legs.append(_knot_rail([iaim[f - 1] for f in fs]))
        base = knot[-1]
        frames += fs
        knot += [base + i for i in range(len(fs))]
    cam_rail, aim_rail = _concat(cam_legs), _concat(aim_legs)
    start, end = cam_rail[0]['co'], cam_rail[-1]['co']
    look, target_pt = aim_rail[0]['co'], aim_rail[-1]['co']
    dfr, len_cam = _knot_fracs(cam_rail, start, end)
    afr, len_aim = _knot_fracs(aim_rail, look, target_pt)
    if not all(x < y for x, y in zip(dfr, dfr[1:])):
        refuse('camera rail arc fraction not strictly increasing')
    if not all(x < y for x, y in zip(afr, afr[1:])):
        refuse('aim rail arc fraction not strictly increasing')
    target = np.zeros(GEN_END_FULL)
    target[:GEN_END] = np.array(
        [S.eval_fcurve(rig0['dolly_keys'], f, 'CONSTANT')
         for f in range(1, GEN_END + 1)]) * dfr[1]
    for f, k in zip(frames, knot):
        if f >= GEN_END:
            target[f - 1] = dfr[k]
    for (a, b), (ha, hb) in zip(MOVES_FULL, HOLDS_FULL[1:]):
        target[ha - 1:hb] = target[b - 1]
    target[:HOLDS_FULL[0][1]] = 0.0
    dolly_keys, dolly_err, dolly_wf = _fit_dolly(target, rig0, dfr[1])
    joints = sorted({knot[i] for i in range(1, len(frames))
                     if knot[i] == knot[i - 1]})
    remap_keys, remap_err = _fit_remap(dfr, afr, joints)
    S.validate_keys(dolly_keys, 'dolly_keys')
    import rigs as RG
    S.validate_keys(RG.scale_dolly_keys(dolly_keys), 'dolly_keys percent')
    # remap x domain is 0..1 in spec, percent in Blender: validate the
    # domain Blender sees (U4 pattern), gaps there > 0.01 by construction
    S.validate_keys(RG.scale_remap_keys(remap_keys), 'aim_remap_keys percent')
    # reference aim keys for compare reconstruction (sparse refit, tol 2e-5
    # like reference_path location; aim = pos + fwd*0.5, holds forced)
    aim_keys = {}
    for i in range(3):
        vals = raim[:, i]
        xs = sorted(set([1, GEN_END_FULL]
                        + [f for mv in MOVES_FULL for f in mv]
                        + [f for hd in HOLDS_FULL for f in hd]))
        for _ in range(600):
            ys = [float(vals[x - 1]) for x in xs]
            sl = []
            for x in xs:
                if x == 1:
                    c = float(vals[1] - vals[0])
                elif x == GEN_END_FULL:
                    c = float(vals[-1] - vals[-2])
                else:
                    c = float((vals[x] - vals[x - 2]) / 2.0)
                sl.append((c, c))
            err = np.abs(_eval_hermite(xs, ys, sl,
                                       np.arange(1, GEN_END_FULL + 1)) - vals)
            wf = int(err.argmax() + 1)
            if err.max() <= 2e-5 or wf in xs:
                break
            xs = sorted(xs + [wf])
        ks = _hermite_keys(xs, ys, sl)
        S.validate_keys(ks, 'reference_aim_%d' % i)
        aim_keys['aim_%d' % i] = ks
    cone = (tip - hub) / np.linalg.norm(tip - hub)
    iang = np.degrees(np.arccos(np.clip(
        (ipos - tip) @ cone / np.linalg.norm(ipos - tip, axis=1), -1, 1)))
    moves = []
    for (ha, hb), (a, b) in zip(HOLDS_FULL, MOVES_FULL):
        moves.append(dict(what='hold', frames=[ha, hb]))
        moves.append(dict(what='move', frames=[a, b]))
    moves.append(dict(what='hold', frames=list(HOLDS_FULL[-1])))
    mf9_new = dict(mf9)
    mf9_new.update(
        intended_difference=(
            'camera moved off mean-arrow axis (MF9): orbit about mean tip by '
            'theta(f) = -25deg * clamp((50 - ang_ref(f)) / 50, 0, 1); '
            'C1+C2 theta -25 exactly (tip centre, camera-tip distance '
            'preserved, hub above top edge); theta decays to 0 as the C3 '
            'swing itself passes 50deg off axis (GEN 1391), C3/C4 keep the '
            'reference composition; intended angle >= 25deg every frame'),
        decay_angle_deg=DECAY_DEG,
        theta_last_nonzero_gen=int(np.max(np.nonzero(theta < -1e-9)) + 1),
        angle_off_mean_axis_deg_min_intended=round(float(iang.min()), 4),
        reference_aim_keys=aim_keys,
        spec_eval_gap=('kit/spec_eval.camera_rig_matrix evaluates the aim '
                       'remap on the 0..1 domain, widening sparse_keys '
                       'exact-match window 100x vs the percent domain '
                       'Blender sees; spec_eval-domain worst projected '
                       'error is in proof, Blender-domain is the rig proof; '
                       'owner KIT-REMAP-EVAL-DOMAIN'),
        scope_gen=[1, GEN_END_FULL])
    mf9_new.pop('todo_later_chunks', None)
    rig = dict(
        method='Bezier dolly-track rails + Track To (Unit 4/5 pattern); '
               'MF9 orbit about mean tip decaying with reference swing '
               '(see mf9.intended_difference); C1+C2 leg and dolly keys '
               'preserved rescaled by arc fraction, matrices verbatim',
        moves=moves,
        controller=rig0['controller'], prop=rig0['prop'],
        start=start, end=end, look=look, target=target_pt,
        track=rig0['track'], up=rig0['up'], constraint=rig0['constraint'],
        rail_resolution=64,
        camera_rail=cam_rail, aim_rail=aim_rail,
        dolly_keys=dolly_keys, aim_remap_keys=remap_keys,
        mf9=mf9_new)
    # proof: projected error vs intended, hold drift, C1+C2 verbatim
    pts = _subject_points(ev, mw, keys, tip, hub)
    worst = (0.0, None)
    worst_se = (0.0, None)
    drift = 0.0
    prev = {}
    verbatim = 0.0
    mats = rig_matrices(rig, 'blender')
    mats_se = rig_matrices(rig, 'spec_eval')
    for f in range(1, GEN_END_FULL + 1):
        M = mats[f - 1]
        Mi = E.track_to(ipos[f - 1], iaim[f - 1])
        e = _px_err(M, Mi, pts)
        if e > worst[0]:
            worst = (e, f)
        e2 = _px_err(mats_se[f - 1], Mi, pts)
        if e2 > worst_se[0]:
            worst_se = (e2, f)
        for hd in HOLDS_FULL:
            if hd[0] <= f <= hd[1]:
                if hd in prev:
                    drift = max(drift, float(np.linalg.norm(
                        M[:3, 3] - prev[hd])))
                prev[hd] = M[:3, 3].copy()
        if f <= GEN_END:
            verbatim = max(verbatim, float(np.abs(
                M - E.camera_rig_matrix(cam, f)).max()))
    proof = dict(
        by='U6-CAM-RIG-C34', check='unit6-build/check_cam_rig_u6.py',
        worst_projected_err_px=round(worst[0], 4), worst_frame=worst[1],
        worst_projected_err_px_spec_eval=round(worst_se[0], 4),
        worst_frame_spec_eval=worst_se[1],
        hold_camera_drift_world=drift,
        c1c2_matrix_diff_vs_before=verbatim,
        angle_min_intended_deg=round(float(iang.min()), 4),
        theta_last_nonzero_gen=mf9_new['theta_last_nonzero_gen'],
        rail_points=len(cam_rail), dolly_keys=len(dolly_keys),
        aim_remap_keys=len(remap_keys),
        dolly_fit_worst_frac_err=dolly_err, remap_fit_worst_frac_err=remap_err,
        subject_points=len(pts))
    return cam, rig, proof


def main_full():
    cam, rig, proof = build_full()
    print('proof', json.dumps(proof, sort_keys=True))
    if '--merge' in sys.argv:
        cam['rig'] = rig
        cam['_status'] = ('rig fitted U6-CAM-RIG + U6-CAM-RIG-C34 Dec 26 2026 '
                          'GEN 1-2323, MF9 orbit decaying with C3 swing')
        cam['proof'] = dict(tol_px=0.05, **proof)
        json.dump(cam, open(P('unit6-build/spec/camera.json'), 'w'), indent=1)
        print('merged rig into unit6-build/spec/camera.json')
        # intended difference declared over the whole scope
        ip = P('unit6-build/spec/intended-differences.json')
        idd = json.load(open(ip))
        for e in idd['entries']:
            if e.get('object') == cam['object'] and e.get('channel') == 'matrix':
                e['span_gen'] = [1, GEN_END_FULL]
                e['reason'] = (
                    'MF9 camera orbit about mean tip theta(f) = -25deg * '
                    'clamp((50 - ang_ref(f)) / 50, 0, 1): angle off mean axis '
                    '>= 25deg every frame, theta 0 from GEN 1391 as the C3 '
                    'swing passes 50deg off axis, C3/C4 reference composition '
                    'kept; compare judges GEN camera against rig.mf9 '
                    'intended path, not reference_path')
        idd['must_fix']['MF9'] = (
            'applied GEN 1-2323: rig MF9 orbit -25deg decaying to 0 by GEN '
            '1391 as reference swing passes 50deg off axis '
            '(U6-CAM-RIG + U6-CAM-RIG-C34)')
        json.dump(idd, open(ip, 'w'), indent=1)
        print('declared intended difference GEN 1-2323')
        tp = P('unit6-build/spec/TODO-FILL.tsv')
        rows = [r for r in open(tp).read().splitlines()
                if not r.startswith('camera.json.rig.c3c4\t')]
        open(tp, 'w').write('\n'.join(rows) + '\n')
        print('removed TODO camera.json.rig.c3c4')


def main():
    if '--c12' in sys.argv:
        main_c12()
    else:
        main_full()


if __name__ == '__main__':
    main()
