"""Hostile probes for chk_camera rig branch. Run from PROJ:
python3 work/kit-check-camera-curved-rail/hostile.py"""
import copy, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import numpy as np
import selftest_checks as ST
import spec_eval as E
import sparse_keys as SK

S3 = ST._load(os.path.join(ROOT, 'unit3-build/spec'))
S2 = ST._load(os.path.join(ROOT, 'unit2-build/spec'))
results = []
def probe(name, got, want_ok):
    ok = bool(got[0]) == want_ok
    results.append(ok)
    print(('PASS' if ok else 'FAIL'), name, '->', got)

# straight start->end segment model on curved U3 rail: the old wrong model, must FAIL
def straight(S):
    r = S['camera']['rig']
    def prov(S_, f):
        d = SK.eval_fcurve(r['dolly_keys'], f, 'CONSTANT')
        pos = np.asarray(r['start'], float) + d * (np.asarray(r['end'], float) - np.asarray(r['start'], float))
        aim = np.asarray(r['look'], float) + d * (np.asarray(r['target'], float) - np.asarray(r['look'], float))
        return E.damped_track(pos, aim)
    return prov
probe('U3 straight-segment model must FAIL', ST.chk_camera(S3, straight(S3)), False)
probe('U3 spec rail must PASS', ST.chk_camera(S3), True)
probe('U2 spec rail must PASS (unchanged)', ST.chk_camera(S2), True)
probe('U3 shifted end 0.02 must FAIL', ST.chk_camera(S3, ST._shifted_camera(S3)), False)
probe('U2 shifted end 0.02 must FAIL', ST.chk_camera(S2, ST._shifted_camera(S2)), False)

# aim-only shift: position exactly on rail, rotation wrong (old AABB passed this)
c = copy.deepcopy(S3['camera']); c['rig']['target'] = [c['rig']['target'][0] + 0.02,
                                                      c['rig']['target'][1], c['rig']['target'][2]]
probe('U3 aim shifted 0.02 (pos on rail) must FAIL',
      ST.chk_camera(S3, lambda S_, f: E.camera_rig_matrix(c, f)), False)

# reflection per axis (det -1) at correct position
for ax in range(3):
    def refl(S_, f, ax=ax):
        M = np.array(E.camera_rig_matrix(S3['camera'], f), float); M[:, ax] *= -1; return M
    probe('U3 reflected axis %d must FAIL' % ax, ST.chk_camera(S3, refl), False)

# non-finite / wrong shape / falsy provider outputs: refused by name, never crash/pass
probe('NaN matrix must FAIL', ST.chk_camera(S3, lambda S_, f: np.full((4, 4), np.nan)), False)
probe('inf matrix must FAIL', ST.chk_camera(S3, lambda S_, f: np.full((4, 4), np.inf)), False)
probe('3x3 matrix must FAIL by name', ST.chk_camera(S3, lambda S_, f: np.eye(3)), False)
probe('empty list must FAIL by name', ST.chk_camera(S3, lambda S_, f: []), False)
probe('scalar must FAIL by name', ST.chk_camera(S3, lambda S_, f: 0.0), False)
# tolerance boundary: 1e-5 shift inside COMP_TOL passes, 1e-3 fails
def shifted(dx):
    return lambda S_, f: E.camera_rig_matrix(S3['camera'], f) + np.diag([0, 0, 0, 0]) + \
        np.array([[0, 0, 0, dx]] + [[0] * 4] * 3, float)
probe('shift 1e-5 inside tol PASS', ST.chk_camera(S3, shifted(1e-5)), True)
probe('shift 1e-3 outside tol must FAIL', ST.chk_camera(S3, shifted(1e-3)), False)

print('HOSTILE', 'ALL PASS' if all(results) else 'FAIL', '%d/%d' % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
