"""U4-RIG-FILLS camera proof: spec-camera-fill rig vs the v3 keyed camera, plain Python, no Blender.

Reference is the accepted v3 evaluated dump (unit4-build/dump/v3.mw.f32), never the fill's own claims: every object
origin (Clear plates excluded) in front of the camera and within frame+100 px is projected through the dump camera and
through the rig on the domain kit/rigs writes to Blender (fit_cam_rig_u4.rig_matrix_blender: percent controller,
scaled remap keys; rails/Follow Path table/Track To from kit/spec_eval), every frame 1-1962. Worst <= 0.05 px; moves
re-detected from the dump equal the fill's; hold drift 0 px on every held frame; fill proof numbers == recomputed;
remap keys land in Blender (gap > 0.01 on the percent domain). Known-bads (each must exceed tolerance or drift):
Damped Track instead of Track To (rolls the yawed move 2), no aim remap, rig end shifted 0.02 u, dolly keys +2 frames,
wrong lens 50 mm, hold-end dolly value crept (origin drift), Unit 3's move frames (84-169) used as if they were Unit 4's
(constants from notes), remap evaluated unscaled (spec_eval domain) must differ from the Blender domain at f95.
"""
import copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'kit'))
import fit_cam_rig_u4 as F  # noqa: E402
import sparse_keys as SK  # noqa: E402


def main():
    fill = json.load(open(os.path.join(HERE, 'spec-camera-fill.json')))
    rig = fill['rig']
    assert rig.get('camera_rail') and rig.get('aim_rail'), 'fill rig has no curved rails'
    assert [m['frames'] for m in rig['moves']] == [list(m) for m in F.detect_moves()], (rig['moves'], F.detect_moves())
    assert fill['object'] == F.CAM and fill['data']['lens'] == 35.0, fill['data']
    assert rig['constraint'] == 'TRACK_TO', rig['constraint']
    SK.validate_key_xs([k['co'][0] * 100.0 for k in rig['aim_remap_keys']], 'aim remap (percent)')
    SK.validate_key_xs([k['co'][0] for k in rig['dolly_keys']], 'dolly keys (frames)')
    F.AIM_Z = rig['aim_z']
    pr = F.proof(rig)
    assert pr['worst_px'] <= F.TOL_PX, pr
    sp = fill['proof']
    assert abs(sp['worst_px'] - pr['worst_px']) < 1e-9 and sp['worst_frame'] == pr['worst_frame'], (sp, pr)
    drift = F.hold_drift_px(rig)
    assert all(h['drift_px'] == 0.0 for h in drift), drift
    mf = sorted({f for a, b in F.MOVES for f in range(a, b + 1)})

    def bad(label, mutate, frames=mf, rig_lens=None, model='blender'):
        r = copy.deepcopy(rig); mutate(r)
        w = F.proof(r, frames=frames, rig_lens=rig_lens, model=model)['worst_px']
        assert w > F.TOL_PX, ('known-bad not caught', label, w)
        return label, round(w, 3)

    def shift_keys(r):
        for k in r['dolly_keys']:
            k['co'][0] += 2; k['hl'][0] += 2; k['hr'][0] += 2

    known = [
        bad('damped track', lambda r: r.update(constraint='DAMPED_TRACK')),
        bad('no aim remap', lambda r: r.update(aim_remap_keys=None)),
        bad('end shifted 0.02', lambda r: r.update(end=[r['end'][0] + 0.02, r['end'][1], r['end'][2]])),
        bad('dolly keys +2f', shift_keys),
        bad('wrong lens 50mm', lambda r: None, rig_lens=50.0),
        bad('spec_eval unscaled remap domain', lambda r: None, frames=[95, 96], model='spec_eval'),
    ]
    # Unit 3 move frames used as if Unit 4's: dolly keys retimed onto 84-169 / 1304-1375 spans
    r = copy.deepcopy(rig)
    u3 = [(84, 169), (1304, 1375)]
    for k in r['dolly_keys']:
        f = k['co'][0]
        for (a, b), (c, d) in zip(F.MOVES, u3):
            if a <= f <= b:
                nf = c + (f - a) * (d - c) / (b - a); dx = nf - f
                k['co'][0] += dx; k['hl'][0] += dx; k['hr'][0] += dx
    w = F.proof(r, frames=list(range(1, 200)) + list(range(1290, 1400)) + mf)['worst_px']
    assert w > F.TOL_PX, ('U3-constant moves not caught', w)
    known.append(('Unit 3 move frames as constants', round(w, 3)))
    # hold creep: dolly value at the hold-end key shifted +0.001 -> dolly crawls across 97-1842
    r = copy.deepcopy(rig)
    he = F.holds()[0][1]
    for k in r['dolly_keys']:
        if k['co'][0] == he:
            k['co'][1] += 0.001; k['hl'][1] += 0.001; k['hr'][1] += 0.001
    creep = max(h['drift_px'] for h in F.hold_drift_px(r))
    assert creep > F.TOL_PX, ('hold-creep known-bad not caught', creep)
    known.append(('hold creep (origin drift px)', round(creep, 3)))
    print('CAM RIG U4 PASS worst %.4f px at f%s (C1 1-680 worst %.4f at f%s), %d points, frames 1-1962, tol %.2f; '
          'moves %s; hold drift %s px; known-bads %s'
          % (pr['worst_px'], pr['worst_frame'], pr['c1_worst_px'], pr['c1_worst_frame'], pr['points'], F.TOL_PX,
             F.MOVES, [h['drift_px'] for h in drift], known))


if __name__ == '__main__':
    main()
