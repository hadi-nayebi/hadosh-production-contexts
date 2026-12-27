#!/usr/bin/env python3
"""Reviewer plants/census for REV-U4-STORY-ORDER-AUDIT. Read-only."""
import csv, json, re, collections
from pathlib import Path
import numpy as np
PROJ = Path(__file__).resolve().parents[2]
inv = json.loads((PROJ/'work/u4-spec-fill-inventory/inventory.json').read_text())
rows = list(csv.DictReader(open(PROJ/'work/u4-story-order-audit/table.csv')))
row_names = {r['object'] for r in rows}
D = PROJ/'unit4-build/dump'
v3 = json.loads((D/'v3.json').read_text()); keys = v3['keys']
nf, nk = v3['shapes']['pres.u8']
pres = np.frombuffer((D/'v3.pres.u8').read_bytes(), dtype=np.uint8).reshape(nf, nk)
mw = np.memmap(D/'v3.mw.f32', dtype='<f4', mode='r').reshape(nf, nk, 12)
basis = mw[:, :, [0,1,2,4,5,6,8,9,10]].reshape(nf, nk, 3, 3)
norm = np.sqrt((basis.astype(np.float64)**2).sum(axis=3)).max(axis=2)
drawn = (pres > 0) & (norm > 1e-3)
print('dump keys', nk, 'frames', nf, 'types sample', type(v3.get('types')))
types = v3.get('types') or {}
def typ(n):
    if isinstance(types, dict): return types.get(n)
    return None
# 1. coverage: drawn objects not judged
unjudged = [k for i,k in enumerate(keys) if drawn[:,i].any() and k not in row_names]
print('drawn not in table:', len(unjudged))
pref = collections.Counter(k.split(' |')[0] for k in unjudged)
print('unjudged prefixes:', pref.most_common(30))
story = [k for k in unjudged if re.match(r'^(B0\d\d|Fleet|Model|Word|Leader|Arrow|Vector|Shaft|Grid|Tray|CRT|Dictionary|Photo|Register|Home|Patrol)', k)]
print('unjudged story-prefix:', len(story), story[:40])
# 2. sign presence
i = keys.index('B007 | LANGUAGE MODELS')
print('sign pres frames', int((pres[:,i]>0).sum()), 'drawn frames', int(drawn[:,i].sum()))
# 3. rig empties claimed
for n in ['B036 | Speed study','B037 | Suspended XY','B045 | Three independent values','B045 | Shared corner','B046 | Make room']:
    print('rig', n, 'in keys', n in keys, 'type', typ(n), 'drawn', int(drawn[:,keys.index(n)].sum()) if n in keys else '-')
proj = [k for k in keys if 'projection' in k.lower()]
print('projection keys', [(k, typ(k), int(drawn[:,keys.index(k)].sum())) for k in proj])
# 4. leader-like keys not counted in leader regex
lead_re = re.compile(r'^(Leader|B035 \| (Tether|Copper line)|B039 \| Fine leader)')
like = [k for k in keys if re.search(r'leader|tether|thread|copper', k, re.I)]
print('leader-like keys', len(like), 'not in regex:', [k for k in like if not lead_re.match(k)])
for k in like:
    if not lead_re.match(k):
        fr = np.flatnonzero(drawn[:,keys.index(k)])+1
        print('  ', k, 'drawn', (int(fr[0]),int(fr[-1]),len(fr)) if len(fr) else None, 'in table', k in row_names)
# 5. fleet/word key census
fleet = [k for k in keys if re.match(r'^(Fleet|Model) \|', k)]
words = [k for k in keys if k.startswith('Word |')]
print('fleet keys', fleet)
print('word keys', len(words))
# 6. extras spans re-derived vs table
for r in rows:
    if 'not in inventory' in r['element']:
        fr = np.flatnonzero(drawn[:,keys.index(r['object'])])+1
        span = [int(fr[0]),int(fr[-1]),len(fr)] if len(fr) else [None,None,0]
        tab = [int(r['first_drawn']) if r['first_drawn'] else None,
               int(r['last_drawn']) if r['last_drawn'] else None, int(r['drawn_frames'])]
        if span != tab: print('EXTRA SPAN MISMATCH', r['object'], span, tab)
print('extras checked', sum(1 for r in rows if 'not in inventory' in r['element']))
# 7. fourth-slot / register rig rows
for r in rows:
    if r['element'] in ('fourth slot','register SIZE/HISTORY/SPEED') and r['intro_frame']=='1':
        print('intro1 row', r['element'], r['object'], r['first_drawn'], r['verdict'])
print('PLANTS DONE')
