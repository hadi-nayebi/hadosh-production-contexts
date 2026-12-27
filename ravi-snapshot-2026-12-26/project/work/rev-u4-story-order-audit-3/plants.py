#!/usr/bin/env python3
"""REV-U4-STORY-ORDER-AUDIT-3 plants: independent re-derivation."""
import csv, json, collections
from pathlib import Path
import numpy as np
PROJ = Path(__file__).resolve().parents[2]
EV = PROJ / 'work/u4-story-order-audit'
rows = list(csv.DictReader(open(EV/'table.csv')))
rigs = list(csv.DictReader(open(EV/'rigs.csv')))
fails = []
def chk(cond, msg):
    print(('OK  ' if cond else 'FAIL'), msg)
    if not cond: fails.append(msg)

c = collections.Counter(r['verdict'] for r in rows)
chk(len(rows)==1318 and c=={'PASS':1128,'EARLY':136,'UNPLACED':54},
    f"rows {len(rows)} verdicts {dict(c)}")
names = [r['object'] for r in rows]
chk(len(set(names))==len(names), f"no duplicate rows ({len(names)} unique)")

for obj in ('Ink | SPEED.001','Ink | SPEED.001#2'):
    r = [x for x in rows if x['object']==obj]
    chk(len(r)==1 and r[0]['verdict']=='EARLY' and r[0]['first_drawn']=='1305'
        and r[0]['intro_frame']=='1324' and r[0]['element']=='census register members',
        f"{obj}: {[(x['element'],x['first_drawn'],x['intro_frame'],x['verdict']) for x in r]}")
head = [r for r in rows if r['element']=='census Z/speed axis heading']
chk(len(head)==4, f"heading rows {len(head)}: {[(r['object'],r['first_drawn'],r['verdict']) for r in head]}")
reg = [r for r in rows if r['verdict']=='EARLY' and r['intro_frame']=='1324']
chk(len(reg)==19 and all(1305<=int(r['first_drawn'])<=1318 for r in reg),
    f"register EARLY {len(reg)} first {min(int(r['first_drawn']) for r in reg)}-{max(int(r['first_drawn']) for r in reg)}")
groups = {143:88, 692:12}
for intro,n in groups.items():
    g=[r for r in rows if r['verdict']=='EARLY' and r['intro_frame']==str(intro)]
    chk(len(g)==n, f"EARLY intro {intro}: {len(g)} (want {n})")
hl=[r for r in rows if r['verdict']=='EARLY' and r['intro_frame'] in ('1363','1415','1469')]
chk(len(hl)==17, f"highlight EARLY {len(hl)} (want 17)")

# census completeness re-derived from the dump (inventory drawn def)
D = PROJ/'unit4-build/dump'
v3 = json.loads((D/'v3.json').read_text())
keys = v3['keys']; nf, nk = v3['shapes']['pres.u8']
pres = np.frombuffer((D/'v3.pres.u8').read_bytes(), dtype=np.uint8).reshape(nf,nk)
mw = np.memmap(D/'v3.mw.f32', dtype='<f4', mode='r').reshape(nf,nk,12)
basis = mw[:,:,[0,1,2,4,5,6,8,9,10]].reshape(nf,nk,3,3)
norm = np.linalg.norm(basis, axis=(2,3))
drawn = (pres>0) & (norm>1e-3)
drawn_keys = {keys[i] for i in range(nk) if drawn[:,i].any()}
types = v3.get('types') or {}
rowset, rigset = set(names), {r['object'] for r in rigs}
chk(len(drawn_keys)==1356, f"drawn keys {len(drawn_keys)}")
chk(drawn_keys - rowset - rigset == set(),
    f"drawn-rows-rigs {sorted(drawn_keys-rowset-rigset)[:5]}")
chk(len(rigs)==88, f"rigs {len(rigs)}")
if types:
    bad=[r['object'] for r in rigs if types.get(r['object'])!='EMPTY']
    chk(not bad, f"rigs all EMPTY in dump types (bad {bad[:5]})")
else:
    print("NOTE dump v3.json has no types map; rig EMPTY checked via rigs.csv column")
    print("rigs.csv fields:", rigs[0].keys() if rigs else None, rigs[0] if rigs else None)
# per-row span matches dump for census rows
kidx = {k:i for i,k in enumerate(keys)}
mismatch=[]
for r in rows:
    if r['object'] in kidx and r['first_drawn']:
        col = drawn[:,kidx[r['object']]]
        if col.any() and int(np.argmax(col))+1 != int(r['first_drawn']):
            mismatch.append((r['object'], r['first_drawn'], int(np.argmax(col))+1))
chk(not mismatch, f"row first_drawn matches dump (mismatch {mismatch[:5]})")
notdrawn = rowset - drawn_keys
print(f"rows not drawn: {len(notdrawn)} (want 50 = 45 plates + 4 Echo + sign)")
chk(len(notdrawn)==50, "rows-not-drawn 50")

# swallow probe: element groups whose PASS members sit in two far-apart
# first_drawn clusters (the heading-swallow shape)
byel = collections.defaultdict(list)
for r in rows:
    if r['first_drawn']: byel[r['element']].append(r)
for el, rs in sorted(byel.items()):
    fs = sorted(int(r['first_drawn']) for r in rs)
    gaps = [(b-a,a,b) for a,b in zip(fs,fs[1:]) if b-a>300]
    if gaps:
        print(f"CLUSTER {el}: n={len(rs)} intro={sorted(set(r['intro_frame'] for r in rs))} "
              f"first {fs[0]}..{fs[-1]} gaps {gaps} "
              f"late={[r['object'] for r in rs if int(r['first_drawn'])>fs[0]+300][:6]}")

# consumer text in live register
reg_j = json.loads((PROJ.parent.parent/'goals/section-zero-blender-film/hidden_files/ops/jobs.json').read_text())
gen = [j for j in reg_j['jobs'] if j['id']=='U4-GEN-INPUTS'][0]
t = gen['task']
chk('PASS1128 EARLY136' in t and 'register 19' in t and 'U4-STORY-ORDER-AUDIT-3' in gen['depends_on'],
    "U4-GEN-INPUTS cites -3 census PASS1128 EARLY136 register 19, depends_on -3")
chk('EARLY134' not in t and 'register 17' not in t, "no stale round-2 counts in consumer text")

print('PLANTS', 'FAIL '+str(len(fails)) if fails else 'PASS')
raise SystemExit(1 if fails else 0)
