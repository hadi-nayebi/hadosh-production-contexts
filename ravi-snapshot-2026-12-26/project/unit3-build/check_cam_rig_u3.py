"""U3-CAM-RIG proof: spec-camera-fill rig vs v6 keyed camera, plain Python, no Blender.

Reference is the accepted v6 evaluated dump (unit3-build/dump/v6.mw.f32, check_dump
PASS Dec 25 2026 19:27 EST), never the fill's own claims: every object origin (Clear
plates excluded) in front of the camera and within frame+100 px is projected through
the dump camera and through kit/spec_eval.camera_rig_matrix (the mirror
kit/build_unit.py asserts the built scene against), every frame 1-4084. Worst must be
<= 0.05 px (Unit 1/2 rig tolerance). Also: exactly the two verified moves, the fill's
proof numbers match recomputation, and the tray origin's screen drift across each
held span is 0 (flat dolly segment; Hadi's screenshot #25). Known-bads (move frames):
straight rails, no aim remap, Track To instead of Damped Track, rig end shifted
0.02 u, dolly keys shifted +2 frames, wrong lens (50 mm) in projection, hold-end dolly value
shifted (dolly creeps across the hold = origin drift) -- each must exceed tolerance
or drift. --selftest is the CI entry (same run)."""
import copy, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'unit3-build'))
import fit_cam_rig_u3 as F  # noqa: E402
P = lambda *a: os.path.join(ROOT, *a)
MOVE_FRAMES = list(range(84, 170)) + list(range(1304, 1376))


def main():
    fill = json.load(open(P('unit3-build/spec-camera-fill.json')))
    rig = fill['rig']
    assert rig.get('camera_rail') and rig.get('aim_rail'), 'fill rig has no curved rails'
    assert [m['frames'] for m in rig['moves']] == [list(m) for m in F.MOVES], rig['moves']
    assert fill['object'] == F.CAM and fill['data']['lens'] == 35.0, fill['data']
    pr = F.proof(rig)
    assert pr['worst_px'] <= F.TOL_PX, pr
    sp = fill['proof']
    assert abs(sp['worst_px'] - pr['worst_px']) < 1e-9 and \
        sp['worst_frame'] == pr['worst_frame'], ('fill proof != recomputed', sp, pr)
    drift = F.hold_drift_px(rig)
    assert all(h['drift_px'] == 0.0 for h in drift), drift

    def bad(label, mutate, frames=MOVE_FRAMES, rig_lens=None):
        r = copy.deepcopy(rig); mutate(r)
        w = F.proof(r, frames=frames, rig_lens=rig_lens)['worst_px']
        assert w > F.TOL_PX, ('known-bad not caught', label, w)
        return label, round(w, 3)

    def shift_keys(r):
        for k in r['dolly_keys']:
            k['co'][0] += 2; k['hl'][0] += 2; k['hr'][0] += 2

    known = [
        bad('straight rails', lambda r: r.update(camera_rail=None, aim_rail=None,
                                                 aim_remap_keys=None,
                                                 constraint='TRACK_TO')),
        bad('no aim remap', lambda r: r.update(aim_remap_keys=None)),
        bad('track to pole', lambda r: r.update(constraint='TRACK_TO')),
        bad('end shifted 0.02',
            lambda r: r.update(end=[r['end'][0] + 0.02, r['end'][1], r['end'][2]])),
        bad('dolly keys +2f', shift_keys),
        bad('wrong lens 50mm', lambda r: None, rig_lens=50.0),
    ]
    # hold creep: dolly value at the second move's first key shifted +0.01, so the
    # dolly crawls across the 170-1303 hold and the origin drifts on screen
    r = copy.deepcopy(rig)
    for k in r['dolly_keys']:
        if k['co'][0] == 1304:
            k['co'][1] += 0.01; k['hl'][1] += 0.01; k['hr'][1] += 0.01
    creep = max(h['drift_px'] for h in F.hold_drift_px(r))
    assert creep > F.TOL_PX, ('hold-creep known-bad not caught', creep)
    known.append(('hold creep (origin drift px)', round(creep, 3)))
    print('CAM RIG U3 PASS worst %.4f px at f%s, %d points, frames 1-4084, tol %.2f; '
          'hold drift 0.0 px x3 spans; known-bads %s'
          % (pr['worst_px'], pr['worst_frame'], pr['points'], F.TOL_PX, known))


if __name__ == '__main__':
    main()
