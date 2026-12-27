"""REV-U5-CAM-RIG independent probe: every GEN frame, spec/camera.json vs
reference_path + F11. Own known-bads through the builder check."""
import copy, importlib.util, json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import spec_eval as E, sparse_keys as S
spec = importlib.util.spec_from_file_location(
    'chk', os.path.join(ROOT, 'work/u5-cam-rig/check_cam_rig_u5.py'))
chk = importlib.util.module_from_spec(spec); spec.loader.exec_module(chk)
cam = json.load(open(os.path.join(ROOT, 'unit5-build/spec/camera.json')))
hubs = json.load(open(os.path.join(ROOT, 'unit5-build/spec-hub-fill.json')))['hubs']
O = np.array(hubs['Hub | local'], float); FAR = np.array(hubs['Hub | distant'], float)
rig = cam['rig']; ref = cam['reference_path']['keys']
def refpos(f):
    return np.array([S.eval_fcurve(ref['location_%d' % i], f, 'CONSTANT') for i in range(3)])
def aim_of(f):
    d = S.eval_fcurve(rig['dolly_keys'], f, 'CONSTANT')
    af = S.eval_fcurve(rig['aim_remap_keys'], d, 'CONSTANT')
    return E.rail_point(rig['aim_rail'], af, rig['look'], rig['target'], rig['rail_resolution'])
mats = {f: E.camera_rig_matrix(cam, f) for f in range(1, 3381)}
pos = {f: mats[f][:3, 3] for f in mats}
# 1 held framings: every hold start + unit ends vs reference_path
bounds = [1, 3380] + [a for a, b in cam['reference_path']['holds_gen']]
errs = {f: float(np.linalg.norm(pos[f] - refpos(f))) for f in bounds}
print('boundary_err_max', max(errs.values()), 'at', max(errs, key=errs.get))
# short (non-drift) holds: camera exactly still, aim t constant
for a, b in cam['reference_path']['holds_gen']:
    if (a, b) in [(1421, 1683), (1798, 2048), (2157, 3116)]:
        continue
    mv = max(float(np.linalg.norm(pos[f] - pos[a])) for f in range(a, b + 1))
    print('short_hold', a, b, 'max_move', mv)
# 2 long holds: push toward aim, monotonic distance, percent + rate
for a, b in [(1421, 1683), (1798, 2048), (2157, 3116)]:
    aim = aim_of(a)
    dist = np.array([np.linalg.norm(pos[f] - aim) for f in range(a, b + 1)])
    steps = np.diff(np.array([pos[f] for f in range(a, b + 1)]), axis=0)
    speed = np.linalg.norm(steps, axis=1) * 30 / dist[:-1] * 100  # %/s of distance
    print('drift', a, b, 'dist', dist[0], '->', dist[-1],
          'shrink_pct', (1 - dist[-1] / dist[0]) * 100,
          'monotonic', bool((np.diff(dist) <= 1e-12).all()),
          'max_rate_pct_s', float(speed.max()),
          'aim_t', float((aim - O) @ (FAR - O) / ((FAR - O) @ (FAR - O))))
# blend back: next held framing after each drift exact (1798, 2157, final 3380)
for f in (1798, 2157, 3380):
    print('next_framing_err', f, float(np.linalg.norm(pos[f] - refpos(f))))
# no jump anywhere: max frame step vs neighbours at drift ends
steps = {f: float(np.linalg.norm(pos[f + 1] - pos[f])) for f in range(1, 3380)}
print('max_frame_step', max(steps.values()), 'at', max(steps, key=steps.get))
for f in (1682, 1683, 2047, 2048, 3115, 3116):
    print('step_at', f, steps[f])
# 3 aim every frame: t on hub line, off-line distance, return + stay
ts, off = [], []
for f in range(1, 3381):
    aim = aim_of(f); v = FAR - O
    t = float((aim - O) @ v / (v @ v)); ts.append(t)
    off.append(float(np.linalg.norm(aim - (O + t * v))))
print('aim_t_every_frame', min(ts), max(ts), 'off_line_max', max(off))
late = [f for f in range(3195, 3381) if abs(ts[f - 1]) > 1e-9]
print('aim_not_O_frames_3195_3380', len(late))
px = np.array([E.project(mats[f], O) for f in range(3195, 3381)])
print('O_px_3195', px[0], 'O_travel_3195_3380', float(np.linalg.norm(px - px[0], axis=1).max()),
      'O_centre_err_max', float(np.linalg.norm(px - [640, 360], axis=1).max()))
# 4 dolly monotonic + world-Z up (camera X horizontal, Y up-component positive)
dolly = np.array([S.eval_fcurve(rig['dolly_keys'], f, 'CONSTANT') for f in range(1, 3381)])
print('dolly_min_step', float(np.diff(dolly).min()), 'dolly_range', dolly[0], dolly[-1])
xz = max(abs(mats[f][2, 0]) for f in mats)
yz = min(mats[f][2, 1] for f in mats)
print('up: max|camera X z|', xz, 'min camera Y z', yz,
      'constraint', rig['constraint'], rig['track'], rig['up'])
# 5 own known-bads through builder check
bad = copy.deepcopy(cam)  # frozen third long hold
v2157 = [k['co'][1] for k in bad['rig']['dolly_keys'] if k['co'][0] == 2157][0]
for k in bad['rig']['dolly_keys']:
    if k['co'][0] == 3116: k['co'][1] = v2157
f, _ = chk.check(bad); print('plant frozen-2157 fails:', [x for x in f if 'frozen' in x])
assert any('2157-3116 frozen' in x for x in f)
bad = copy.deepcopy(cam)  # aim returns only halfway (t~0.25), stays there
for k in bad['rig']['aim_remap_keys'][-2:]: k['co'][1] = 0.5
f, _ = chk.check(bad); print('plant aim-halfway fails:', [x for x in f if 'O travels' in x])
assert any('O travels' in x for x in f)
bad = copy.deepcopy(cam)  # overshoot: wide aim-rail points pushed 1.5x past wide (t~0.74)
for pt in bad['rig']['aim_rail'][1:4:2]:
    for key in ('co', 'hl', 'hr'):
        pt[key] = (O + (np.array(pt[key]) - O) * 1.5).tolist()
f, n = chk.check(bad); print('plant aim-overshoot fails:', [x for x in f if 'overshoot' in x],
                             'aim_t_max', n['aim_t_max'])
assert any('overshoot' in x for x in f)
print('PROBE PASS')
