#!/usr/bin/env python3
import csv, json, collections
from pathlib import Path
import numpy as np
PROJ = Path(__file__).resolve().parents[2]
rows = list(csv.DictReader(open(PROJ/'work/u4-story-order-audit/table.csv')))
row_names = {r['object'] for r in rows}
D = PROJ/'unit4-build/dump'
v3 = json.loads((D/'v3.json').read_text()); keys = v3['keys']; types=v3['types']
nf, nk = v3['shapes']['pres.u8']
pres = np.frombuffer((D/'v3.pres.u8').read_bytes(), dtype=np.uint8).reshape(nf, nk)
mw = np.memmap(D/'v3.mw.f32', dtype='<f4', mode='r').reshape(nf, nk, 12)
basis = mw[:, :, [0,1,2,4,5,6,8,9,10]].reshape(nf, nk, 3, 3)
norm = np.sqrt((basis.astype(np.float64)**2).sum(axis=3)).max(axis=2)
drawn = (pres > 0) & (norm > 1e-3)
late=[]
for k in keys:
    if k in row_names or types.get(k)=='EMPTY': continue
    fr=np.flatnonzero(drawn[:,keys.index(k)])+1
    if len(fr) and fr[0]>1: late.append((int(fr[0]),k,types.get(k),int(fr[-1])))
late.sort()
print('unjudged non-EMPTY first drawn >1:',len(late))
for x in late: print(x)
