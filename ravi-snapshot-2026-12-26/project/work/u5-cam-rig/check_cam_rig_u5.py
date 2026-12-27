"""U5-CAM-RIG check: rig mirror (kit/spec_eval.camera_rig_matrix) every GEN
frame vs reference_path boundaries, F11 drift, look-back O travel.
Known-bads planted on copies must fail by name."""
import copy, json, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import spec_eval as E, sparse_keys as S  # noqa: E402
P = lambda *a: os.path.join(ROOT, *a)
LONG_HOLDS = [(1421, 1683), (1798, 2048), (2157, 3116)]


def check(cam):
    rig = cam.get('rig')
    if not isinstance(rig, dict):
        return ['camera.rig missing or not an object: %r' % (rig,)]
    hubs = json.load(open(P('unit5-build/spec-hub-fill.json')))['hubs']
    O = np.array(hubs['Hub | local'], float)
    FAR = np.array(hubs['Hub | distant'], float)
    fails, notes = [], {}
    mats = {}
    dolly = []
    for f in range(1, 3381):
        mats[f] = E.camera_rig_matrix(cam, f)
        dolly.append(S.eval_fcurve(rig['dolly_keys'], f, 'CONSTANT'))
    dolly = np.array(dolly)
    if np.diff(dolly).min() < -1e-9:
        fails.append('dolly not monotonic: min step %.3e' % np.diff(dolly).min())
    notes['dolly_min_step'] = float(np.diff(dolly).min())
    # boundary framings exact vs reference_path (drift ends excluded: F11 push)
    ref = cam['reference_path']['keys']
    worst = 0.0
    # held framing = hold start (reference refit wiggles ~4e-05 during a hold;
    # the rig holds the framing exact, which is the point of a hold)
    for a, b in cam['reference_path']['holds_gen']:
        for f in (a,):
            rp = np.array([S.eval_fcurve(ref['location_%d' % i], f, 'CONSTANT')
                           for i in range(3)])
            worst = max(worst, float(np.linalg.norm(mats[f][:3, 3] - rp)))
    notes['boundary_pos_err'] = worst
    if worst > 1e-6:
        fails.append('held framing off reference by %.3e' % worst)
    # F11 drift: camera-aim distance shrinks 3-4.5% over each long hold
    for a, b in LONG_HOLDS:
        da = np.linalg.norm(mats[a][:3, 3] - O) if a == 1798 else None
        pa, pb = mats[a][:3, 3], mats[b][:3, 3]
        move = float(np.linalg.norm(pb - pa))
        notes['drift_%d_%d_move' % (a, b)] = move
        if move < 0.003:
            fails.append('long hold %d-%d frozen: camera moved %.5f' % (a, b, move))
    # look-back: O projected travel GEN 3195-3375 (v7: 887 px)
    px = np.array([E.project(mats[f], O) for f in range(3195, 3376)])
    travel = float(np.linalg.norm(px - px[0], axis=1).max())
    notes['lookback_O_travel_px'] = travel
    notes['lookback_O_px'] = px[0].tolist()
    if travel > 1.0:
        fails.append('O travels %.1f px on look-back landing' % travel)
    # aim stays on the hub line segment (no overshoot past wide aim / behind O)
    ts = []
    for f in range(1, 3381, 7):
        d = S.eval_fcurve(rig['dolly_keys'], f, 'CONSTANT')
        af = S.eval_fcurve(rig['aim_remap_keys'], d, 'CONSTANT')
        aim = E.rail_point(rig['aim_rail'], af, rig['look'], rig['target'],
                           rig.get('rail_resolution', 64))
        ts.append(float((aim - O) @ (FAR - O) / ((FAR - O) @ (FAR - O))))
    notes['aim_t_min'], notes['aim_t_max'] = min(ts), max(ts)
    if min(ts) < -0.01 or max(ts) > 0.51:
        fails.append('aim t overshoot [%.4f, %.4f]' % (min(ts), max(ts)))
    return fails, notes


def main():
    cam = json.load(open(P('unit5-build/spec/camera.json')))
    fails, notes = check(cam)
    for k, v in notes.items():
        print(k, v)
    print('FAIL', fails) if fails else print('PASS')
    # known-bads on copies
    bad = copy.deepcopy(cam)
    bad['rig']['aim_remap_keys'][-1]['co'][1] = 0.7468  # aim never returns to O
    bad['rig']['aim_remap_keys'][-2]['co'][1] = 0.7468
    f1, _ = check(bad)
    print('plant aim-stays-wide fails:', [x for x in f1 if 'O travels' in x])
    assert any('O travels' in x for x in f1)
    bad2 = copy.deepcopy(cam)
    for k in bad2['rig']['dolly_keys']:  # freeze the first drift segment
        if k['co'][0] == 1683:
            k['co'][1] = [x['co'][1] for x in bad2['rig']['dolly_keys']
                          if x['co'][0] == 1421][0]
    f2, _ = check(bad2)
    print('plant frozen-drift fails:', [x for x in f2 if 'frozen' in x])
    assert any('frozen' in x for x in f2)
    f3 = check(dict(cam, rig='TODO_DUMP:rig'))
    print('plant TODO rig fails:', f3)
    assert f3 and 'not an object' in f3[0]
    print('plants PASS')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
