# U6-GEN-C1 as-is wrapper (Hadi Dec 26 16:37): real kit build_unit; a failing
# builder-verify camera assert / arrows verify is recorded and skipped, never
# stops the save. Everything else runs unguarded. Skips printed at end.
import sys, traceback, functools, math
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import build_unit as BU
SKIPS = []
orig_assert = BU.X.assert_camera_matrix
cam_bad = []
def assert_camera_matrix(A, B, frame):
    try:
        return orig_assert(A, B, frame)
    except AssertionError as e:
        import numpy as np
        A2, B2 = np.asarray(A, float), np.asarray(B, float)
        pos = float(np.abs(A2[:3, 3] - B2[:3, 3]).max())
        rot = BU.X.camera_rotation_err(A2, B2)
        cam_bad.append((frame, pos, rot, str(e)))
        if len(cam_bad) <= 5:
            print('ASIS SKIP camera verify', e)
        return pos, rot
BU.X.assert_camera_matrix = assert_camera_matrix

for _nm in ['verify_pencil','verify_dash','verify_hide','verify_fades','verify_facing']:
    _orig = getattr(BU, _nm)
    def _make(nm, orig):
        def w(*a, **k):
            try:
                return orig(*a, **k)
            except Exception as e:
                SKIPS.append((nm, repr(e)[:800]))
                print('ASIS SKIP', nm, repr(e)[:800]); traceback.print_exc()
                return {'asis_skipped': repr(e)[:800]}
        return w
    setattr(BU, _nm, _make(_nm, _orig))
orig_vl = BU.AL.verify_layer
def verify_layer(*a, **k):
    try:
        return orig_vl(*a, **k)
    except Exception as e:
        SKIPS.append(('verify_layer', repr(e)[:500]))
        print('ASIS SKIP verify_layer', repr(e)[:500]); traceback.print_exc()
        return {'asis_skipped': repr(e)[:500]}
BU.AL.verify_layer = verify_layer
try:
    BU.main()
finally:
    if cam_bad:
        worst = max(cam_bad, key=lambda r: r[2])
        in_c1 = [r for r in cam_bad if r[0] <= 702]
        print('ASIS CAMERA VERIFY FAILURES frames=%d first=%s worst_frame=%d worst_rot=%.3e in_C1_1_702=%d' % (
            len(cam_bad), cam_bad[0][0], worst[0], worst[2], len(in_c1)))
        SKIPS.append(('camera verify', '%d frames over tol, first f%d, worst %.3e rad f%d, in C1 %d' % (
            len(cam_bad), cam_bad[0][0], worst[2], worst[0], len(in_c1))))
    print('ASIS SKIPS', len(SKIPS))
    for s in SKIPS:
        print('ASIS SKIPPED', s)
