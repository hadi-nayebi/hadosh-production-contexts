"""U5-CAM-RIG: fit the kit dolly rig to spec/camera.json reference_path (F11).

Method (Unit 2/3 pattern, kit/rigs.camera_dolly_rig curved variant; Blender 4.3
manual Follow Path fixed position + Track To): one eased 'dolly' controller
drives a Bezier camera rail (concatenated legs through the measured held
framings, Catmull-Rom sampled from reference_path on moves) and an aim rail
through a remap driver curve. Aim targets are measured, not typed: the v7
dump camera ray's closest point on the Hub|local -> Hub|distant line sits at
t=0 in close holds and t~0.491 in wide holds, so the aim rail is that line
segment traversed O -> mid -> O -> mid -> O. Constraint TRACK_TO (world-Z up
reference, spec_eval.track_to) per FINDINGS F11.

F11 changes vs the reference: the three long static holds (GEN 1421-1683,
1798-2048, 2157-3116) get a slow push-in toward the aim target (0.4%/s of
the camera-aim distance, capped 4%); the following move leg blends the push
offset out quadratically so the next held framing is exact. Moves ease
(zero dolly slope at held framings). Look-back: aim reaches Hub|local by
GEN 3195 and stays there, so O projects to frame centre for the whole
3195-3375 landing instead of travelling 887 px in v7.

Writes rig + proof into unit5-build/spec/camera.json (reference_path kept).
Proof/check: work/u5-cam-rig/check_cam_rig_u5.py.
"""
import json, math, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import spec_eval as E  # noqa: E402
P = lambda *a: os.path.join(ROOT, *a)
G1 = 3380
LONG_HOLDS = [(1421, 1683), (1798, 2048), (2157, 3116)]   # FINDINGS F11
LOOKBACK_AIM_DONE = 3195                                    # F11 look-back 3195-3375
PUSH_RATE = 0.004        # fraction of camera-aim distance per second
PUSH_CAP = 0.04

cam = json.load(open(P('unit5-build/spec/camera.json')))
hubs = json.load(open(P('unit5-build/spec-hub-fill.json')))['hubs']
O = np.array(hubs['Hub | local'], float)
FAR = np.array(hubs['Hub | distant'], float)
holds = [tuple(h) for h in cam['reference_path']['holds_gen']]


def eval_keys(keys, frames):
    """Vectorised Blender F-curve eval (LINEAR/BEZIER segments) at integer frames."""
    frames = np.asarray(frames, float)
    out = np.empty(len(frames))
    co = np.array([k['co'] for k in keys], float)
    out[:] = co[-1, 1]
    out[frames <= co[0, 0]] = co[0, 1]
    for i, k in enumerate(keys[:-1]):
        a, b = co[i], co[i + 1]
        m = (frames > a[0]) & (frames < b[0])
        if not m.any():
            continue
        f = frames[m]
        if k['ipo'] == 'LINEAR':
            out[m] = a[1] + (f - a[0]) / (b[0] - a[0]) * (b[1] - a[1])
        elif k['ipo'] == 'CONSTANT':
            out[m] = a[1]
        else:
            p0, p1 = a, np.array(k['hr'], float)
            p2, p3 = np.array(keys[i + 1]['hl'], float), b
            u = (f - a[0]) / (b[0] - a[0])
            for _ in range(12):  # Newton on x(u)=f
                mt = 1 - u
                x = mt**3 * p0[0] + 3 * mt**2 * u * p1[0] + 3 * mt * u**2 * p2[0] + u**3 * p3[0]
                dx = 3 * mt**2 * (p1[0] - p0[0]) + 6 * mt * u * (p2[0] - p1[0]) + 3 * u**2 * (p3[0] - p2[0])
                u = np.clip(u - (x - f) / np.where(np.abs(dx) < 1e-12, 1e-12, dx), 0, 1)
            mt = 1 - u
            out[m] = mt**3 * p0[1] + 3 * mt**2 * u * p1[1] + 3 * mt * u**2 * p2[1] + u**3 * p3[1]
    for i, k in enumerate(keys):
        out[frames == co[i, 0]] = co[i, 1]
    return out


frames = np.arange(1, G1 + 1)
pos = np.stack([eval_keys(cam['reference_path']['keys']['location_%d' % i], frames)
                for i in range(3)], axis=1)

# --- measured aim t on O->FAR from the v7 evaluated dump, mapped v7 -> GEN ---
ev = json.load(open(P('unit5-build/dump/v7.json')))
keys = ev['keys']
mw = np.memmap(P('unit5-build/dump/v7.mw.f32'), dtype=np.float32, mode='r').reshape(3236, -1, 12)
ci = keys.index(cam['object'])
camm = np.asarray(mw[:, ci, :], float).reshape(-1, 3, 4)
cpos, fwd = camm[:, :, 3], -camm[:, :, 2]
fwd = fwd / np.linalg.norm(fwd, axis=1, keepdims=True)
far_v7 = np.asarray(mw[1499, keys.index('Distant | hearth')], float).reshape(3, 4)[:, 3]
d_v7 = far_v7 - O
aim_pt = cpos + fwd * np.linalg.norm(O - cpos, axis=1, keepdims=True)
t_v7 = np.einsum('ij,j->i', aim_pt - O, d_v7) / (d_v7 @ d_v7)
retime = json.load(open(P('work/u5-gen-inputs/retime.json')))
sys.path.insert(0, P('kit'))
import timing  # noqa: E402
remap = timing.remap_fn(retime['edits'])
gen_of_v7 = np.array([remap(f) for f in range(1, 3237)])
t_gen = np.empty(G1)
for g in range(1, G1 + 1):  # inserts hold the v7 frame before them
    v = np.searchsorted(gen_of_v7, g, side='right')
    t_gen[g - 1] = t_v7[min(max(v - 1, 0), 3235)]


def aim_t(a, b):
    return float(np.median(t_gen[a - 1:b]))


# --- intervals: moves and holds between held framings ---
intervals = []  # (kind, a, b) kind in move/hold/drift
prev = 1
for a, b in holds:
    if a > prev:
        intervals.append(('move', prev, a))
    intervals.append(('drift' if (a, b) in LONG_HOLDS else 'hold', a, b))
    prev = b
if prev < G1:
    intervals.append(('move', prev, G1))
print('intervals', intervals)

# aim t at each interval endpoint: hold value at holds, move endpoints take
# the neighbouring hold's t; final aim is O (t=0) from LOOKBACK_AIM_DONE.
aim_t_at = {}
for kind, a, b in intervals:
    if kind in ('hold', 'drift'):
        aim_t_at[a] = aim_t_at[b] = aim_t(a, b)
aim_t_at[1] = float(t_gen[0])
for kind, a, b in intervals:
    if kind == 'move':
        aim_t_at.setdefault(a, aim_t_at.get(b, 0.0))
        aim_t_at.setdefault(b, aim_t_at.get(a, 0.0))
aim_t_at[G1] = 0.0
print('aim t at boundaries', {k: round(v, 4) for k, v in sorted(aim_t_at.items())})


def aim_point(t):
    return O + t * (FAR - O)


# --- camera rail legs ---
rail_pts = []        # dicts co/hl/hr, shared endpoints merged
boundary_pt = {}     # frame -> rail point index
drift_offset = np.zeros(3)
for kind, a, b in intervals:
    if kind == 'hold':
        boundary_pt[a] = boundary_pt[b] = len(rail_pts) - 1
        continue
    if kind == 'drift':
        start = pos[a - 1].copy()
        push = min(PUSH_CAP, PUSH_RATE * (b - a) / 30.0)
        end = start + push * (aim_point(aim_t_at[a]) - start)
        drift_offset = end - pos[b - 1]
        leg = [start, end]
        print('drift', a, b, 'push %.4f' % push, 'offset', np.round(drift_offset, 4))
    else:
        seg = pos[a - 1:b]
        length = float(np.linalg.norm(np.diff(seg, axis=0), axis=1).sum())
        n = int(min(24, max(2, round(length / 0.04))))
        idx = np.linspace(0, b - a, n + 1).round().astype(int)
        leg = []
        for j, i in enumerate(idx):
            u = i / max(b - a, 1)
            leg.append(pos[a - 1 + i] + drift_offset * (1 - u) ** 2)
        drift_offset = np.zeros(3)
        if rail_pts:
            leg[0] = rail_pts[-1]['co'].copy()  # exact shared framing (refit wiggle aside)
        print('move', a, b, 'len %.3f' % length, 'segs', n)
    # Catmull-Rom handles within the leg (one-sided at leg ends)
    pts = []
    for i, p in enumerate(leg):
        p_prev = leg[i - 1] if i > 0 else p - (leg[1] - p)
        p_next = leg[i + 1] if i < len(leg) - 1 else p + (p - leg[-2])
        tan = (p_next - p_prev) / 6.0
        pts.append(dict(co=p, hl=p - tan, hr=p + tan))
    if kind == 'drift':  # straight push: linear segment
        v = (leg[1] - leg[0]) / 3.0
        pts[0]['hr'] = leg[0] + v
        pts[1]['hl'] = leg[1] - v
    if rail_pts:  # merge shared endpoint: hl from prev leg, hr from this leg
        assert np.linalg.norm(rail_pts[-1]['co'] - pts[0]['co']) < 1e-9, (kind, a)
        rail_pts[-1]['hr'] = pts[0]['hr']
        boundary_pt[a] = len(rail_pts) - 1
        rail_pts.extend(pts[1:])
    else:
        boundary_pt[a] = 0
        rail_pts.extend(pts)
    boundary_pt[b] = len(rail_pts) - 1

camera_rail = [dict(co=p['co'].tolist(), hl=p['hl'].tolist(), hr=p['hr'].tolist())
               for p in rail_pts]
start, end = camera_rail[0]['co'], camera_rail[-1]['co']
samples, cum = E._rail_table(camera_rail, start, end, 64)
dolly_at = {f: float(cum[boundary_pt[f] * 64]) for f in boundary_pt}
# look-back pin: dolly at LOOKBACK_AIM_DONE from the final move's smoothstep
a, b = intervals[-1][1], intervals[-1][2]
u = (LOOKBACK_AIM_DONE - a) / (b - a)
dolly_at[LOOKBACK_AIM_DONE] = dolly_at[a] + (dolly_at[b] - dolly_at[a]) * (3 * u * u - 2 * u ** 3)
print('rail points', len(camera_rail), 'dolly boundaries',
      {k: round(v, 4) for k, v in sorted(dolly_at.items())})

# --- aim rail: O -> mid -> close -> mid -> O on the hub line ---
t_wide = aim_t(*LONG_HOLDS[0])
t_close = aim_t(*LONG_HOLDS[1])
aim_ts = [0.0, t_wide, t_close, t_wide, 0.0]
aim_pts = [aim_point(t) for t in aim_ts]
aim_rail = []
for i, p in enumerate(aim_pts):
    hl = p.copy() if i == 0 else p - (p - aim_pts[i - 1]) / 6.0
    hr = p.copy() if i == len(aim_pts) - 1 else p + (aim_pts[i + 1] - p) / 6.0
    if i in (1, 3):      # peaks: zero tangent, no overshoot past the wide aim
        hl = hr = p.copy()
    aim_rail.append(dict(co=p.tolist(), hl=hl.tolist(), hr=hr.tolist()))
_, acum = E._rail_table(aim_rail, aim_rail[0]['co'], aim_rail[-1]['co'], 64)
aim_frac = [float(acum[i * 64]) for i in range(len(aim_pts))]
print('aim rail t', aim_ts, 'arc fracs', [round(x, 4) for x in aim_frac])


def aim_frac_at(frame):
    """Aim arc fraction at an interval endpoint, by its measured t and leg."""
    if frame >= LOOKBACK_AIM_DONE:
        return aim_frac[4]
    t = aim_t_at[frame]
    # leg index by frame: before wide1 / wide1->close / close->wide2 / after
    if frame <= LONG_HOLDS[0][0]:
        lo, hi, flo, fhi = aim_ts[0], aim_ts[1], aim_frac[0], aim_frac[1]
    elif frame <= LONG_HOLDS[1][0]:
        lo, hi, flo, fhi = aim_ts[1], aim_ts[2], aim_frac[1], aim_frac[2]
    elif frame <= LONG_HOLDS[2][0]:
        lo, hi, flo, fhi = aim_ts[2], aim_ts[3], aim_frac[2], aim_frac[3]
    else:
        lo, hi, flo, fhi = aim_ts[3], aim_ts[4], aim_frac[3], aim_frac[4]
    if frame >= LOOKBACK_AIM_DONE:
        return aim_frac[4]
    s = 0.0 if hi == lo else (t - lo) / (hi - lo)
    return flo + min(max(s, 0.0), 1.0) * (fhi - flo)


# --- dolly keys + aim remap keys, slopes per interval kind ---
def make_keys(xs, ys, slopes):
    """slopes[i] = (left slope, right slope) at key i; handles at dx/3."""
    out = []
    for i, (x, y) in enumerate(zip(xs, ys)):
        dxl = (x - xs[i - 1]) / 3.0 if i > 0 else 1.0 / 3.0
        dxr = (xs[i + 1] - x) / 3.0 if i < len(xs) - 1 else 1.0 / 3.0
        out.append(dict(co=[float(x), float(y)],
                        hl=[float(x - dxl), float(y - slopes[i][0] * dxl)],
                        hr=[float(x + dxr), float(y + slopes[i][1] * dxr)],
                        ipo='BEZIER', h1='FREE', h2='FREE'))
    return out


key_frames = sorted(set([f for _, a, b in intervals for f in (a, b)] + [LOOKBACK_AIM_DONE]))
# interval slope (dolly per frame) at each end: move eased 0, drift linear, hold 0
left_slope, right_slope = {}, {}
for kind, a, b in intervals:
    rate = (dolly_at[b] - dolly_at[a]) / (b - a) if kind == 'drift' else 0.0
    right_slope[a] = rate
    left_slope[b] = rate
# final move smoothstep derivative at the look-back pin
dd = dolly_at[b] - dolly_at[a]
pin_slope = dd * 6 * u * (1 - u) / (b - a)
left_slope[LOOKBACK_AIM_DONE] = right_slope[LOOKBACK_AIM_DONE] = pin_slope
dolly_keys = make_keys(key_frames, [dolly_at[f] for f in key_frames],
                       [(left_slope.get(f, 0.0), right_slope.get(f, 0.0)) for f in key_frames])

# remap keys only where dolly actually changes (static holds share one x)
remap_frames = []
for f in key_frames:
    if remap_frames and abs(dolly_at[f] - dolly_at[remap_frames[-1]]) < 1e-12:
        remap_frames[-1] = f
    else:
        remap_frames.append(f)
# aim slope dy/dx: zero at every key (aim eases into each held framing,
# constant through holds/drift and through the look-back landing)
aim_remap_keys = make_keys([dolly_at[f] for f in remap_frames],
                           [aim_frac_at(f) for f in remap_frames],
                           [(0.0, 0.0)] * len(remap_frames))

rig = dict(
    method='Bezier dolly-track rails + Track To (Unit 2 U2-CAM-RIG pattern); '
           'F11 push-in drift on long holds, aim on Hub|local from GEN 3195',
    moves=[dict(what=kind, frames=[a, b]) for kind, a, b in intervals],
    controller='Camera rig | controller', prop='dolly',
    start=start, end=end, look=aim_rail[0]['co'], target=aim_rail[-1]['co'],
    track='TRACK_NEGATIVE_Z', up='UP_Y', constraint='TRACK_TO',
    rail_resolution=64, camera_rail=camera_rail, aim_rail=aim_rail,
    dolly_keys=dolly_keys, aim_remap_keys=aim_remap_keys,
    reframe_for_map_true_xy=False)
cam['rig'] = rig
cam['_status'] = ('rig fitted U5-CAM-RIG Dec 26 2026 to reference_path '
                  '(rotated v7 path, GEN 3380); F11 drift + look-back aim')
cam['proof'] = dict(by='U5-CAM-RIG',
                    check='work/u5-cam-rig/check_cam_rig_u5.py',
                    note='boundary framings exact vs reference_path; drift/look-back '
                         'intentionally differ (F11), measured in the check log')
json.dump(cam, open(P('unit5-build/spec/camera.json'), 'w'), indent=1)
print('wrote rig: camera_rail', len(camera_rail), 'aim_rail', len(aim_rail),
      'dolly_keys', len(dolly_keys), 'aim_remap_keys', len(aim_remap_keys))
