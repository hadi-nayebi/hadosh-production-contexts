#!/usr/bin/env python3
"""REV-U4-STORY-ORDER-AUDIT-2 own plants: independent census + prefix-swallow check.
Run from PROJ: render-slot/cpulock --job REV-U4-STORY-ORDER-AUDIT-2 -- nice -n 15 python3 work/rev-u4-story-order-audit-2/plants.py
"""
import csv, json
from collections import Counter
from pathlib import Path
import numpy as np

PROJ = Path(__file__).resolve().parents[2]
EV = PROJ / 'work/u4-story-order-audit'
rows = list(csv.DictReader(open(EV / 'table.csv')))
rigs = list(csv.DictReader(open(EV / 'rigs.csv')))

# independent drawn census, inventory definition: present + basis norm > 1e-3
D = PROJ / 'unit4-build/dump'
v3 = json.loads((D / 'v3.json').read_text())
keys, types = v3['keys'], v3['types']
nf, nk = v3['shapes']['pres.u8']
print('dump keys', nk, 'unique', len(set(keys)), 'frames', nf)
pres = np.frombuffer((D / 'v3.pres.u8').read_bytes(), dtype=np.uint8).reshape(nf, nk)
mw = np.memmap(D / 'v3.mw.f32', dtype='<f4', mode='r').reshape(nf, nk, 12)
basis = mw[:, :, [0, 1, 2, 4, 5, 6, 8, 9, 10]].reshape(nf, nk, 3, 3)
norm = np.sqrt((basis.astype(np.float64) ** 2).sum(axis=3)).max(axis=2)
drawn = (pres > 0) & (norm > 1e-3)
drawn_keys = {keys[i] for i in range(nk) if drawn[:, i].any()}
row_keys = [r['object'] for r in rows]
rig_keys = [r['object'] for r in rigs]
print('drawn keys', len(drawn_keys), 'table rows', len(rows), 'rigs', len(rigs))
print('drawn minus rows minus rigs:', sorted(drawn_keys - set(row_keys) - set(rig_keys)))
print('rows not drawn:', len(set(row_keys) - drawn_keys),
      Counter(r['element'] for r in rows if r['object'] not in drawn_keys))
print('rows not in dump keys:', sorted(set(row_keys) - set(keys)))
print('rig types in dump:', Counter(types.get(k) for k in rig_keys))
print('table rows typed EMPTY in dump:',
      [(r['object'], r['verdict']) for r in rows if types.get(r['object']) == 'EMPTY'])
never = [k for k in keys if k not in drawn_keys and k not in set(row_keys) and k not in set(rig_keys)]
print('never-drawn unnamed:', len(never), Counter(types.get(k) for k in never), never[:8])
# per-object first_drawn re-derived for census rows (span source = dump)
bad = []
for r in rows:
    if r['element'].startswith('census') and r['first_drawn'] != 'None':
        fr = np.flatnonzero(drawn[:, keys.index(r['object'])]) + 1
        if not len(fr) or int(fr[0]) != int(r['first_drawn']) or int(fr[-1]) != int(r['last_drawn']):
            bad.append(r['object'])
print('census rows span mismatch vs dump:', bad)
# EARLY groups recount
early = [r for r in rows if r['verdict'] == 'EARLY']
print('EARLY total', len(early), Counter((r['intro_frame'], r['beat']) for r in early))
# prefix-swallow plant: register ink cluster f1305 vs heading rule
for n in ('Ink | HISTORY', 'Ink | SIZE.001', 'Ink | SPEED.001', 'Ink | SPEED.001#2',
          'Ink | SPEED', 'Corner extension', 'Corner | History', 'Corner | Receding tick'):
    print('PLANT', [(r['object'], r['element'], r['first_drawn'], r['intro_frame'], r['verdict'])
                    for r in rows if r['object'] == n])
# every census rule group: first_drawn cluster outliers (name suffix vs cluster)
for el in sorted({r['element'] for r in rows if r['element'].startswith('census')}):
    g = [r for r in rows if r['element'] == el]
    print('GROUP', el, 'n', len(g), 'first', min(int(r['first_drawn']) for r in g),
          max(int(r['first_drawn']) for r in g), 'intro', sorted({r['intro_frame'] for r in g}))
print('PLANTS DONE')
