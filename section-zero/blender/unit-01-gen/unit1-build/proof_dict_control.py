"""U1-DICT-CONTROL proof (plain Python, no Blender).

Claim: the one-control dictionary asset (kit/rig_control.py; control empty 'DICT | controls' with
props leaf_1, leaf_2, leaf_3, close) reproduces Unit 1 FIX1 on every frame 1..1356.

1. Channel proof: for every animated dictionary channel (object transforms + shape keys, 41
   channels), composed value  driver_fcurve(control(f))  ==  authored fcurve(f)  on every frame,
   with control values and driver key x stored as float32 (as Blender stores them).
2. Reader cross-check: the authored values, composed with the root's evaluated world matrix,
   reproduce the EVALUATED world matrices in unit1-fix2/proof/dump-fix1.json at its 6 frames
   (proves the key reading is the scene's real motion; Unit 1 has no constraints/drivers/NLA,
   per INV-U1).
Writes unit1-build/spec/dictionary_rig.json and unit1-build/proof/dict-control-proof.json.
"""
import json, os, sys, math
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
sys.path.insert(0, os.path.join(ROOT, 'unit1-fix2'))
import rig_control as rc
from proofkit import eval_fcurve

K = json.load(open(os.path.join(ROOT, 'unit1-fix2', 'keys-FIX1.json')))
A = K['actions']
D = json.load(open(os.path.join(ROOT, 'unit1-fix2', 'proof', 'dump-fix1.json')))

owner = {
    'B002 | turning leaf 1Action': ('OBJECT', 'B002 | turning leaf 1'),
    'B002 | turning leaf 2Action': ('OBJECT', 'B002 | turning leaf 2'),
    'B002 | turning leaf 3Action': ('OBJECT', 'B002 | turning leaf 3'),
    'B008 | closing hingeAction': ('OBJECT', 'B008 | closing hinge'),
    'Binding | spineAction': ('OBJECT', 'Binding | spine'),
    'Key.004Action': ('SHAPEKEY', 'B002 | turning leaf 1'),
    'Key.005Action': ('SHAPEKEY', 'B002 | turning leaf 2'),
    'Key.006Action': ('SHAPEKEY', 'B002 | turning leaf 3'),
    'KeyAction': ('SHAPEKEY', 'Dictionary | Left typeset leaf'),
    'Key.001Action': ('SHAPEKEY', 'Dictionary | Left signatures'),
    'Key.002Action': ('SHAPEKEY', 'Dictionary | Right typeset leaf'),
    'Key.003Action': ('SHAPEKEY', 'Dictionary | Right signatures'),
}
# owner check against the dump (shape-key action names per object)
for act, (kind, ob) in owner.items():
    o = D['objects'][ob]
    got = (o['anim'] or {}).get('action') if kind == 'OBJECT' else o['shape_keys']['anim']['action']
    assert got == act, (act, ob, got)


def chans(act):
    return [(act, f['path'], f['index']) for f in A[act]]


controls = {
    'leaf_1': {'channels': chans('B002 | turning leaf 1Action') + chans('Key.004Action')},
    'leaf_2': {'channels': chans('B002 | turning leaf 2Action') + chans('Key.005Action')},
    'leaf_3': {'channels': chans('B002 | turning leaf 3Action') + chans('Key.006Action')},
    'close': {'channels': chans('B008 | closing hingeAction') + chans('Binding | spineAction')
              + chans('KeyAction') + chans('Key.001Action') + chans('Key.002Action') + chans('Key.003Action')},
}
# every animated dictionary action is covered exactly once
covered = {c[0] for v in controls.values() for c in v['channels']}
assert covered == set(owner), set(owner) ^ covered

spec = rc.build_spec(controls, A, owner)
F = range(1, 1357)
worst = {}
nchan = 0
for prop, p in spec.items():
    ck = p['control_keys']
    for ch in p['channels']:
        nchan += 1
        mx = 0.0; at = None
        for f in F:
            orig = eval_fcurve(ch['keys'], f)
            pval = rc.f32(eval_fcurve(ck, f))
            comp = eval_fcurve(ch['driver_keys'], pval)
            dlt = abs(comp - orig)
            if dlt > mx:
                mx, at = dlt, f
        worst['%s %s[%d] (%s)' % (ch['owner'][1], ch['path'], ch['index'], prop)] = [mx, at]
max_all = max(v[0] for v in worst.values())
# tolerance: float32 storage floor of the values (|v| <= pi): 8*spacing(pi) ~ 3.8e-6; shape key 0..1
TOL = 4e-6
chan_ok = max_all <= TOL


# ---- reader cross-check at the 6 evaluated dump frames ----
def mat_from(loc, rot, scl):
    cx, cy, cz = (math.cos(a) for a in rot); sx, sy, sz = (math.sin(a) for a in rot)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    M = np.eye(4); M[:3, :3] = Rz @ Ry @ Rx @ np.diag(scl); M[:3, 3] = loc
    return M


MOTION = None
if '--motion' in sys.argv:
    MOTION = json.load(open(sys.argv[sys.argv.index('--motion') + 1]))
OBJ = json.load(open(os.path.join(ROOT, 'unit1-fix2', 'keys-FIX1-camrig.json')))['objects']
cross = {}
SRC = [(D, fr) for fr in D['frames']] + ([(MOTION, fr) for fr in MOTION['frames']] if MOTION else [])
for name in ['B008 | closing hinge', 'Binding | spine', 'B002 | turning leaf 1', 'B002 | turning leaf 2',
             'B002 | turning leaf 3']:
    o = OBJ[name]; act = o['action']
    for DD, fr in SRC:
        loc = list(o['loc']); rot = list(o['rot']); scl = list(o['scale'])
        for fc in A[act]:
            v = eval_fcurve(rc.keys_from_dump(fc['keys']), fr)
            {'location': loc, 'rotation_euler': rot, 'scale': scl}[fc['path']][fc['index']] = v
        par = np.array(DD['per_frame'][str(fr)]['objects'][o['parent']]['mw'])
        pinv = np.array(o['parentinv']).reshape(4, 4)
        want = np.array(DD['per_frame'][str(fr)]['objects'][name]['mw'])
        got = par @ pinv @ mat_from(loc, rot, scl)
        cross['%s f%d' % (name, fr)] = float(np.abs(got - want).max())
cross_max = max(cross.values())
cross_ok = cross_max <= 2e-5   # dump rounds matrices to 6 decimals

out_spec = dict(job='U1-DICT-CONTROL', asset='kit/assets/dictionary.blend (built in admitted session)',
                control_object='DICT | controls', method=rc.__doc__.strip().split('\n\n')[1],
                owners={a: list(o) for a, o in owner.items()}, rig=spec)
os.makedirs(os.path.join(ROOT, 'unit1-build', 'proof'), exist_ok=True)
json.dump(out_spec, open(os.path.join(ROOT, 'unit1-build', 'spec', 'dictionary_rig.json'), 'w'), indent=1)
res = dict(frames='1-1356', channels=nchan, props={k: v['span'] for k, v in spec.items()},
           control_keys_per_prop=2, authored_keys_replaced=sum(len(c['keys']) for p in spec.values() for c in p['channels']),
           channel_max_abs_diff=max_all, tol=TOL, channel_ok=chan_ok,
           cross_check_frames=D['frames'] + (MOTION['frames'] if MOTION else []), cross_max=cross_max, cross_ok=cross_ok,
           worst=sorted(worst.items(), key=lambda kv: -kv[1][0])[:8], cross=cross)
json.dump(res, open(os.path.join(ROOT, 'unit1-build', 'proof', 'dict-control-proof.json'), 'w'), indent=1)
print(json.dumps({k: res[k] for k in res if k not in ('cross', 'worst')}, indent=1))
print('worst', res['worst'][:3])
ok = chan_ok and cross_ok
print('DICT CONTROL', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
