"""Corrected expectation (check_expect.composition_targets with camera_spec) vs v6 dump, camera subtree, every frame;
Units 1-2: with and without camera_spec byte-identical at proof frames."""
import json, os, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender'); sys.path.insert(0, os.path.join(ROOT, 'kit'))
import check_expect as X
def L(d, n): return json.load(open(os.path.join(ROOT, d, n + '.json')))
S = 'unit3-build/spec'; lay, anim, cam, ren = L(S,'layout'), L(S,'anim'), L(S,'camera'), L(S,'render')
v = L('unit3-build/dump', 'v6'); NF, NO = v['n_frames'], len(v['keys']); ix = {k: i for i, k in enumerate(v['keys'])}
mw = np.fromfile(os.path.join(ROOT, 'unit3-build/dump/v6.mw.f32'), dtype='<f4').reshape(NF, NO, 3, 4)
sub = sorted(X.camera_subtree(lay, cam['object'])); print('camera subtree', len(sub), sub)
res = {}
pf = X.proof_frames(ren, anim); print('proof frames', pf)
for f in pf:
    W = X.composition_targets(lay, anim, f, sub, camera_spec=cam)
    res[f] = max(float(np.abs(W[n][:3] - mw[f-1, ix[n]]).max()) for n in sub)
print('proof-frame worst vs v6', res, 'tol', X.COMP_TOL)
worst = (0, None)
for f in range(1, NF + 1):
    W = X.composition_targets(lay, anim, f, sub, camera_spec=cam)
    for n in sub:
        e = float(np.abs(W[n][:3] - mw[f-1, ix[n]]).max())
        if e > worst[0]: worst = (e, (f, n))
print('every frame worst vs v6', worst)
# known-bad: old expectation (no camera_spec) must fail at f1
W0 = X.composition_targets(lay, anim, 1, sub)
print('known-bad old expectation f1 worst', max(float(np.abs(W0[n][:3] - mw[0, ix[n]]).max()) for n in sub))
for u in ['unit1-build/spec', 'unit2-build/spec']:
    if not os.path.isdir(os.path.join(ROOT, u)): print(u, 'missing'); continue
    l2, a2, c2, r2 = L(u,'layout'), L(u,'anim'), L(u,'camera'), L(u,'render')
    names = X.composition_names(l2); same = True
    for f in X.proof_frames(r2, a2):
        A = X.composition_targets(l2, a2, f, names); B = X.composition_targets(l2, a2, f, names, camera_spec=c2)
        same &= all(np.asarray(A[n]).tobytes() == np.asarray(B[n]).tobytes() for n in names)
    print(u, 'camera subtree', len(X.camera_subtree(l2, c2['object'])), 'byte-identical', same)
