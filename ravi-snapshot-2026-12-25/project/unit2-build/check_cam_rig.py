"""U2-CAM-RIG proof: spec camera rig vs FIX1 keyed camera, plain Python, no Blender.

Reference is the FIX1 evaluated dump (unit2-build/dump/fix1.mw.f32), never the spec's own
claims: every object origin (Clear plates excluded) in front of the camera and within
frame+100 px is projected through the dump camera and through kit/spec_eval.camera_rig_matrix
(the mirror kit/build_unit.py asserts the built scene against), every frame 1-2748.
Worst must be <= 0.05 px (Unit 1 U1-CAM-RIG tolerance). Also: anim camera channels are
exactly the replaced_by=U2-CAM-RIG set, intended-differences carries it applied, and the
spec proof numbers match recomputation. Known-bads (frames 1-59): straight rails (Unit 1
form), no aim remap, Track To instead of Damped Track, rig end shifted 0.02 u -- each
must exceed tolerance. --selftest is the CI entry (same run)."""
import copy, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # project root from this file (SYS-CI-SNAPSHOT-2: frozen in CI)
sys.path.insert(0, os.path.join(ROOT, 'unit2-build'))
import fit_cam_rig as F  # noqa: E402
P = lambda *a: os.path.join(ROOT, *a)


def main():
    camera = json.load(open(P('unit2-build/spec/camera.json')))
    anim = json.load(open(P('unit2-build/spec/anim.json')))
    intended = json.load(open(P('unit2-build/spec/intended-differences.json')))
    rig = camera.get('rig')
    assert rig and rig.get('camera_rail') and rig.get('aim_rail'), 'spec camera has no curved rig'
    pr = F.proof(rig)
    assert pr['worst_px'] <= F.TOL_PX, pr
    sp = camera.get('proof', {})
    assert abs(sp.get('worst_px', -1) - pr['worst_px']) < 1e-9 and sp.get('worst_frame') == pr['worst_frame'], \
        ('spec proof != recomputed', sp, pr)
    cam_ch = [c for c in anim['channels'] + anim['static'] if c['owner'] == camera['object']]
    assert cam_ch and all(c.get('replaced_by') == 'U2-CAM-RIG' for c in cam_ch), \
        'camera channels not all replaced_by=U2-CAM-RIG'
    assert not any(c.get('replaced_by') == 'U2-CAM-RIG' for c in anim['channels'] + anim['static']
                   if c['owner'] != camera['object']), 'non-camera channel replaced_by=U2-CAM-RIG'
    assert not any(x.startswith('U2-CAM-RIG') for x in anim.get('pending', [])), 'anim pending still lists U2-CAM-RIG'
    entry = [d for d in intended['differences'] if d['id'] == 'U2-CAM-RIG']
    assert len(entry) == 1 and entry[0].get('status') == 'applied', entry

    def bad(label, mutate):
        r = copy.deepcopy(rig); mutate(r)
        w = F.proof(r, frames=range(1, 60))['worst_px']
        assert w > F.TOL_PX, ('known-bad not caught', label, w)
        return label, round(w, 3)
    known = [
        bad('straight rails', lambda r: r.update(camera_rail=None, aim_rail=None,
                                                 aim_remap_keys=None, constraint='TRACK_TO')),
        bad('no aim remap', lambda r: r.update(aim_remap_keys=None)),
        bad('track to pole non-finite f59', lambda r: r.update(constraint='TRACK_TO')),
        bad('end shifted 0.02', lambda r: r.update(end=[r['end'][0] + 0.02, r['end'][1], r['end'][2]])),
    ]
    print('CAM RIG PASS worst %.4f px at f%s, %d points, frames 1-2748, tol %.2f; known-bads %s'
          % (pr['worst_px'], pr['worst_frame'], pr['points'], F.TOL_PX, known))


if __name__ == '__main__':
    main()
