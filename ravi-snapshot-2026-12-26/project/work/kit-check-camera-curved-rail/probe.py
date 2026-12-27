"""Probe chk_camera on live U1/U2/U3 specs: positive + shifted-0.02 known-bad.
Run from PROJ: python3 work/kit-check-camera-curved-rail/probe.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import selftest_checks as ST
import spec_eval as E
import numpy as np

ok_all = True
for unit in ('unit1-build/spec', 'unit2-build/spec', 'unit3-build/spec'):
    S = ST._load(os.path.join(ROOT, unit))
    pos = ST.chk_camera(S)
    neg = ST.chk_camera(S, ST._shifted_camera(S))
    # geometry evidence: max distance of rig position from straight start->end segment AABB
    r = S['camera']['rig']
    lo = np.minimum(r['start'], r['end']); hi = np.maximum(r['start'], r['end'])
    worst_out, worst_f = 0.0, None
    for f in range(S['render']['frame_start'], S['render']['frame_end'] + 1):
        p = E.camera_rig_matrix(S['camera'], f)[:3, 3]
        out = float(np.maximum(np.maximum(lo - p, p - hi), 0).max())
        if out > worst_out:
            worst_out, worst_f = out, f
    print(unit, 'proof_frames', S['proof_frames'], 'ref', bool(S['ref']))
    print('  positive', pos)
    print('  shifted0.02 (must FAIL)', neg)
    print('  max outside start/end AABB %.6f u at f%s' % (worst_out, worst_f))
    ok_all &= bool(pos[0]) and not neg[0]
print('PROBE', 'ALL PASS' if ok_all else 'FAIL')
sys.exit(0 if ok_all else 1)
