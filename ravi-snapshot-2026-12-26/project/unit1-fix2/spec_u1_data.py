"""Spec data for kit/build_unit.py (U1-SCENE-FROM-CODE), replacing the FIX1 patches of U1-SIGN-KEEP and
U1-CLEAN-CHANNELS (method change Hadi/Ravi Dec 25 2026 00:14). Pure Python on unit1-fix2/keys-FIX1.json
(every F-curve of Atelier-Ravi-FIX1.blend, exported by extract_keys.py). Writes:
  spec/u1-sign-keys.json    - LANGUAGE MODELS sign scale keys WITHOUT the f1123-1136 shrink (never disappears)
  spec/u1-dead-channels.json - keyed channels whose value never changes (all key values and handle heights equal
                               => F-curve is constant on every frame) -> the builder omits them and sets the
                               static value instead. Method: Blender 4.3 manual, Graph Editor > Channel >
                               Clean Channels (removes redundant keys and deletes curves left with one flat key);
                               here decided exactly (tolerance 1e-6) instead of the operator's 0.001 threshold.
"""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
J = json.load(open(os.path.join(D, 'keys-FIX1.json')))
owner = {}
for ob, act in J['object_action'].items():
    if act: owner[act] = ob
TOL = 1e-6
# material node-tree actions -> material name, from the FIX1 inventory dump
def _walk(d, name=None):
    if isinstance(d, dict):
        a = (d.get('nodes') or {}).get('anim') if isinstance(d.get('nodes'), dict) else None
        if isinstance(a, dict) and a.get('action') and name: owner.setdefault(a['action'], 'material:' + name)
        for k, v in d.items(): _walk(v, k)
    elif isinstance(d, list):
        for v in d: _walk(v, name)
_walk(json.load(open(os.path.join(D, '..', 'unit1-inventory/inv_method/dump-FIX1.json'))))

def const_value(fc):
    ys = []
    for k in fc['keys']:
        ys += [k['co'][1], k['hl'][1], k['hr'][1]]
    return ys[0] if ys and max(ys) - min(ys) <= TOL else None

dead = []
for act, fcs in J['actions'].items():
    for fc in fcs:
        v = const_value(fc)
        if v is not None:
            dead.append(dict(owner=owner.get(act), action=act, path=fc['path'], index=fc['index'],
                             value=round(v, 6), n_keys=len(fc['keys'])))
SIGN = 'B007 | On the back bench'
sign_act = J['object_action'].get(SIGN)
sign = []
for fc in J['actions'][sign_act]:
    keys = [dict(frame=k['co'][0], value=k['co'][1], ipo=k['ipo']) for k in fc['keys'] if k['co'][0] < 1130]
    sign.append(dict(path=fc['path'], index=fc['index'], keys=keys, extend='CONSTANT'))
os.makedirs(os.path.join(D, 'spec'), exist_ok=True)
json.dump(dict(object=SIGN, rule='LANGUAGE MODELS sign never disappears (Hadi Dec 22); f1136 shrink key removed; '
               'holds scale 1 from f999 to the end of Unit 1 and into Unit 2', channels=sign),
          open(os.path.join(D, 'spec/u1-sign-keys.json'), 'w'), indent=1)
json.dump(dict(source='keys-FIX1.json', tolerance=TOL, count=len(dead), channels=dead),
          open(os.path.join(D, 'spec/u1-dead-channels.json'), 'w'), indent=1)
print('sign channels', [(c['path'], c['index'], [(k['frame'], k['value']) for k in c['keys']]) for c in sign])
print('dead', len(dead))
for d in dead: print(' ', d['owner'] or d['action'], d['path'], d['index'], d['value'], d['n_keys'])
