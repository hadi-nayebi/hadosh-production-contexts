"""kit/spec_eval delta transforms (KIT-SPEC-EVAL-DELTA, Dec 25 2026). Plain Python, seconds.

Blender composes matrix_basis from location + delta_location, delta-rotation pre-multiplied onto the rotation
(BKE_object_rot_to_mat3: mat = dmat * rmat), scale * delta_scale (BKE_object_scale_to_mat3), then rot * scale.
Before this fix spec_eval ignored layout 'delta', so the Unit 3 C1 composition verify flagged 86 correct objects.
Cases: identity/absent delta is bit-identical to the old maths; each delta component moves the matrix the way
Blender does (checked against hand-built matrices); a parent's delta reaches its children; the live Unit 3
speedboat coordinates card equals the v6 evaluated dump at f1 and its delta dropped is off 0.0325; a delta rotation
on a non-XYZ rotation mode refuses by name.
"""
import copy, json, math, os, sys
import numpy as np
KIT = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(KIT)
sys.path.insert(0, KIT)
import spec_eval as E
import check_expect as X

R = []
def case(name, ok, info=''):
    R.append(ok); print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

def obj(**kw):
    o = dict(parent=None, mpi=np.eye(4).tolist(), loc=[0.1, -0.0, 0.3], rot_euler=[0.2, -0.1, 0.4],
             scale=[1.5, 0.5, 2.0], rot_mode='XYZ', delta=None)
    o.update(kw); return o

def Rz(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])

anim0 = dict(channels=[], static=[])
# 1. absent / identity delta == old trs, bit for bit (loc carries -0.0: x + 0.0 would flip its sign bit)
o = obj()
old = E.trs(o['loc'], o['rot_euler'], o['scale'])
a = E.object_basis(o, [], [], 1)
b = E.object_basis(obj(delta=dict(loc=[0, 0, 0], rot=[0, 0, 0], scale=[1, 1, 1])), [], [], 1)
case('no delta bit-identical to trs', a.tobytes() == old.tobytes())
case('identity delta bit-identical to trs', b.tobytes() == old.tobytes())
# 2. each component, against a hand-built Blender matrix
d = dict(loc=[0.01, -0.0325, 0.002], rot=[0.0, 0.0, 0.3], scale=[1.2, 1.2, 0.9])
m = E.object_basis(obj(delta=d), [], [], 1)
want = np.eye(4)
want[:3, :3] = Rz(0.3) @ E.euler_xyz(o['rot_euler']) @ np.diag(np.array(o['scale']) * np.array(d['scale']))
want[:3, 3] = np.array(o['loc']) + np.array(d['loc'])
case('loc+dloc, dmat*rmat, scale*dscale', np.abs(m - want).max() < 1e-12, '%.1e' % np.abs(m - want).max())
wrong = np.eye(4)
wrong[:3, :3] = E.euler_xyz(o['rot_euler']) @ Rz(0.3) @ np.diag(np.array(o['scale']) * np.array(d['scale']))
wrong[:3, 3] = want[:3, 3]
case('known-bad: rmat*dmat order differs', np.abs(m - wrong).max() > 1e-3)
# 3. a static delta value overrides the layout delta (same path Blender stores)
st = E.object_basis(obj(delta=d), [], [dict(path='delta_scale', index=0, value=2.0)], 1)
case('static delta_scale value applied', abs(np.linalg.norm(st[:3, 0]) - 1.5 * 2.0) < 1e-12)
# 4. parent delta reaches the child
lay = dict(objects={'P': obj(delta=dict(loc=[0, 0, 0], rot=[0, 0, 0], scale=[2, 2, 2])),
                    'C': obj(parent='P', loc=[1, 0, 0], rot_euler=[0, 0, 0], scale=[1, 1, 1])})
W = E.world_matrices(lay, anim0, 1)
lay0 = copy.deepcopy(lay); lay0['objects']['P']['delta'] = None
W0 = E.world_matrices(lay0, anim0, 1)
case('parent delta scale moves child', np.abs(W['C'][:3, 3] - W0['C'][:3, 3]).max() > 0.1)
# 5. non-XYZ rotation mode with a delta rotation refuses
try:
    E.object_basis(obj(rot_mode='ZYX', delta=dict(loc=[0, 0, 0], rot=[0, 0, 0.1], scale=[1, 1, 1])), [], [], 1)
    case('delta rot on ZYX refuses', False)
except ValueError as ex:
    case('delta rot on ZYX refuses', 'ZYX' in str(ex))
case('delta loc on ZYX (no delta rot) composes', E.object_basis(obj(rot_mode='ZYX', delta=dict(loc=[0.1, 0, 0], rot=[0, 0, 0], scale=[1, 1, 1])), [], [], 1) is not None)
# 6. live Unit 3: speedboat coordinates card vs the v6 evaluated dump at f1
sd = os.path.join(ROOT, 'unit3-build', 'spec'); dd = os.path.join(ROOT, 'unit3-build', 'dump')
if os.path.exists(os.path.join(dd, 'v6.mw.f32')) and os.path.exists(os.path.join(sd, 'layout.json')):
    L = json.load(open(os.path.join(sd, 'layout.json'))); A = json.load(open(os.path.join(sd, 'anim.json')))
    v = json.load(open(os.path.join(dd, 'v6.json'))); ix = {k: i for i, k in enumerate(v['keys'])}
    NO = len(v['keys']); n = 'B035 | Speedboat coordinates'
    mw = np.memmap(os.path.join(dd, 'v6.mw.f32'), dtype='<f4', mode='r', shape=(v['n_frames'], NO, 3, 4))
    ref = np.asarray(mw[0, ix[n]], float)
    e = float(np.abs(E.composition_expected(L, A, 1, [n])[n][:3, :4] - ref).max())
    case('U3 speedboat card == v6 f1', e <= X.COMP_TOL, '%.2e' % e)
    L2 = copy.deepcopy(L); L2['objects'][n]['delta'] = None
    e2 = float(np.abs(E.composition_expected(L2, A, 1, [n])[n][:3, :4] - ref).max())
    case('known-bad: delta dropped -> off', e2 > X.COMP_TOL and abs(e2 - 0.0325) < 0.002, '%.4f' % e2)
else:
    print('skip live U3 case: spec or dump absent')
print('%d/%d passed' % (sum(R), len(R)))
sys.exit(0 if all(R) else 1)
