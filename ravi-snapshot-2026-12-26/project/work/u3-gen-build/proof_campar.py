"""U3-GEN-BUILD step 1 proof (plain Python): B033/Flash chain = camera world @ mpi @ basis, every frame, vs v6 dump."""
import json, os, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import spec_eval as SE, check_expect as X
S = os.path.join(ROOT, 'unit3-build/spec')
lay = json.load(open(os.path.join(S, 'layout.json'))); anim = json.load(open(os.path.join(S, 'anim.json')))
v = json.load(open(os.path.join(ROOT, 'unit3-build/dump/v6.json')))
NF, NO = v['n_frames'], len(v['keys']); ix = {k: i for i, k in enumerate(v['keys'])}
mw = np.fromfile(os.path.join(ROOT, 'unit3-build/dump/v6.mw.f32'), dtype='<f4').reshape(NF, NO, 3, 4)
objs = lay['objects']
CAM = json.load(open(os.path.join(S, 'camera.json')))['object']
kids = [n for n, o in objs.items() if o.get('parent') == CAM]
def desc(n):
    out = [n]
    for m, o in objs.items():
        if o.get('parent') == n: out += desc(m)
    return out
names = sorted({m for k in kids for m in desc(k)})
print('camera children', kids, 'chain objects', len(names))
cam_v6 = lambda f: np.vstack([mw[f-1, ix[CAM]], [0, 0, 0, 1]]).astype(float)
worst = 0; worst_at = None; worst_rel = 0
frames = range(1, NF + 1, 1 if '--all' in sys.argv else 7)
for f in frames:
    W = SE.composition_expected(lay, anim, f, names)
    for n in names:
        e = float(np.abs(W[n][:3, :4] - mw[f-1, ix[n]]).max())
        if e > worst: worst, worst_at = e, (f, n)
print('spec_eval expected vs v6, chain objects: worst %.3e at %s (tol %g)' % (worst, worst_at, X.COMP_TOL))
# explicit model: world = cam_v6 @ mpi @ basis(f) for the two direct children
for k in kids:
    e2 = 0
    for f in frames:
        W = SE.composition_expected(lay, anim, f, [k])
        # local = inv(cam) @ world(v6)
        loc = np.linalg.inv(cam_v6(f)) @ np.vstack([mw[f-1, ix[k]], [0, 0, 0, 1]])
        mpi = np.array(objs[k]['mpi'], float)
        Wexp = cam_v6(f) @ mpi @ loc
        e2 = max(e2, float(np.abs(Wexp[:3] - mw[f-1, ix[k]]).max()))
    print(k, 'local basis (frame 1) =', np.round(np.linalg.inv(cam_v6(1)) @ np.vstack([mw[0, ix[k]], [0,0,0,1]]), 6)[:3, 3], 'layout loc', objs[k]['loc'])
print('--- proof frames')
for f in X.composition_frames(lay) if hasattr(X,'composition_frames') else [1,1022,2043,3063,4084]:
    W = SE.composition_expected(lay, anim, f, names)
    print(f, {n: round(float(np.abs(W[n][:3, :4] - mw[f-1, ix[n]]).max()), 6) for n in kids})
