#!/usr/bin/env python3
"""Reviewer census + unseen plants for REV-U4-MATERIAL-LOOK-AUDIT.
Run from PROJ: python3 work/rev-u4-material-look-audit/census.py"""
import json, re, sys
from collections import Counter
import numpy as np
sys.path.insert(0, 'work/u4-material-look-audit')
import audit as A

meta, dump, drawn, col, ch, look = A.load_u4()
mats, keys, types = dump['materials'], meta['keys'], meta['types']
print('keys', len(keys), 'unique', len(set(keys)), 'types', dict(Counter(types.values())))
slots = [m for o in dump['objects'] for m in o['materials']]
print('slots', len(slots), 'none', sum(m is None for m in slots),
      'missing', sorted({m for m in slots if m and m not in mats}),
      'unreferenced', sorted(set(mats) - {m for m in slots if m}),
      'empty-slot types', dict(Counter(o['type'] for o in dump['objects'] if not o['materials'])))
look_ch = [c for c in meta['channels'] if c.startswith('look|')]
pat = re.compile(r'look\|mat\|(.+)\|nodes\["([^"]+)"\]\.inputs\[0\]\.default_value\|(\d)$')
print('look channels', len(look_ch), 'regex match', sum(bool(pat.match(c)) for c in look_ch),
      'channel count_outside', sum(not pat.match(c) for c in look_ch))
na = [n for n, m in mats.items() if m['nodes'].get('anim') is not None]
print('node-anim mats', len(na), dict(Counter(A.look_family(n) for n in na)),
      'mat anim non-null', sum(m['anim'] is not None for m in mats.values()))
def syn(n):
    s = n.lower().replace(' ', '').replace('|', '').replace('_', '').replace('-', '')
    return s.startswith('map') or s.startswith('speedgrid') or 'deepteal' in s or s.startswith('b048')
outside = [n for n in mats if syn(n) and A.look_family(n) == 'other']
print('synonym count_outside', len(outside), outside)
print('Map mats', sum(n.startswith('Map | ') for n in mats),
      'non boat-pattern', [n for n in mats if n.startswith('Map | ')
                           and not re.match(r'Map \| [a-z]+ \| ', n)],
      'Speed grid mats', sum(n.startswith('Speed grid | ') for n in mats))
for tol in (1e-6, 0.05):
    print('grey tol', tol, [n for n, m in mats.items()
                            if max(abs(c - 0.8) for c in m['diffuse'][:3]) < tol])
grid = sorted(n for n in mats if re.sub(r'\.\d+$', '', n) == 'Speed grid | Grid')
print('grid copies', len(grid),
      {f: len({str(mats[n][f]) for n in grid}) for f in ('diffuse', 'lib', 'blend', 'users')},
      'node-type sets', len({tuple(mats[n]['nodes']['types']) for n in grid}))
objs = {o['name']: o for o in dump['objects']}
worst_obj, worst_step = (0.0, 0.0, ''), (0.0, '', '', 0)
for ki, k in enumerate(keys):
    f = np.where(drawn[:, ki])[0]
    if types[k] not in A.RENDERABLE or len(f) < 2:
        continue
    c = col[f, ki]; consec = np.diff(f) == 1
    step = float(np.abs(np.diff(c, axis=0))[consec].max()) if consec.any() else 0.0
    worst_obj = max(worst_obj, (step, float((c.max(0) - c.min(0)).max()), k))
    for mname in objs[re.sub(r'#\d+$', '', k)]['materials']:
        for ci in look.get(mname, []):
            d = np.abs(np.diff(ch[f, ci])); d[~consec] = 0
            j = int(d.argmax())
            worst_step = max(worst_step, (float(d[j]), k, mname, int(f[j])))
print('worst drawn obj step/range', worst_obj)
print('worst declared look step while drawn', worst_step)
anim = dict(look_range=0.5, look_step=0.01)
def plant(name, rec):
    A.classify(name, 'MESH', True)
    print('PLANT', name, '->', A.judge(rec))
plant('Wall | workshop', {'materials': [A.mat_rec('Map | workshop wall', **anim)], 'obj_range': 0, 'obj_step': 0})
plant('Map | canoe', {'materials': [A.mat_rec('map | canoe | edge', **anim)], 'obj_range': 0, 'obj_step': 0})
plant('B048 | phosphor', {'materials': [A.mat_rec('B048 | Glow in deep teal.001', **anim)], 'obj_range': 0, 'obj_step': 0})
plant('Fleet | canoe', {'materials': [A.mat_rec('Hull paint', (0.79, 0.79, 0.79, 1),
      ('ShaderNodeBsdfPrincipled', 'ShaderNodeOutputMaterial'))], 'obj_range': 0, 'obj_step': 0})
for c in ['look|ng|Group|nodes["Mix"].inputs[1].default_value|0',
          'look|mat|Glaze|nodes["Emission"].inputs[1].default_value|0',
          'look|obj-prop|Card|["sz_fade"]|0']:
    print('CHAN', c, 'regex match', bool(pat.match(c)))
try:
    mats[None]
except KeyError as e:
    print('LOADER None slot -> KeyError', e)
