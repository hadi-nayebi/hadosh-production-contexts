"""Unit 2 v1 exit plan with kit/exits.py: per-asset exit + reason, neighbourhood check across the Unit 1 -> 2 join.
Also runs the same check on the Cut 13 exits to show which flags v1 resolves. Writes logs/exit_plan.json/.md."""
import sys, os, json
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
import exits as X
W = os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-ravi-v1/')
A = json.load(open(W + 'logs/apply_u2v1.json'))
P = A['pauses']
def shift(f): return f + sum(d for p, d, _ in P if f > p)
U1_LEN = 1356          # Unit 1 FINAL frames (Cut 14): Unit 2 local frame f = film frame 1356 + f
# Unit 1 FINAL exits, measured from Atelier-Ravi-FINAL.blend scale curves (all shrink, 14-17 frames)
U1 = [('NUMBERS', 'number', 195), ('ENGLISH', 'word', 345), ('Two possibilities (fork diagram)', 'diagram', 1040), ('Lamp (bulb)', 'prop', 1087),
      ('Prompt card', 'card', 1099), ('WORDS', 'word', 1111), ('"1, 2, 3…"', 'number', 1111)]
TYPES = {'X1': [('ID cards canoe / yacht / galleon', 'word'), ('counter "4"', 'number'), ('name tag', 'tag')],
         'X2': [('trade card canoe', 'word')], 'X3': [('trade cards yacht / galleon + "anything" plaque', 'word')],
         'X4': [('folding rule with "twice"', 'prop'), ('"4 to 8" bracket', 'diagram')], 'X5': [('arrow "right means larger"', 'diagram')],
         'X6': [('recall tag + hook', 'tag')], 'X7': [('size guide "smaller - SIZE - larger"', 'diagram')]}
KEPT = [('carriage jaw, witnesses, wings', 'prop', 2154, 'shrink', 'Kept from Cut 13: solid props, already shrink (Unit 1 precedent).'),
        ('stops 1-3', 'prop', 2277, 'shrink', 'Kept from Cut 13: solid props, already shrink.')]
def build(v1):
    plan = X.ExitPlan()
    for n, t, f in U1:
        plan.add(n, t, 'U1', f, 'shrink', 'Unit 1 FINAL (locked): shrinks into its base.')
    for i, e in enumerate(A['exits']):
        xid = 'X%d' % (i + 1)
        a, b = [int(v) for v in e['cut13_exit'].split()[1].split('-')]
        S = int(e['v1_exit'].split()[1].split('-')[0])
        for name, t in TYPES[xid]:
            if v1: plan.add(name, t, 'U2', U1_LEN + shift(S), 'shrink', e['reason'])
            else: plan.add(name, t, 'U2', U1_LEN + shift(a) if False else U1_LEN + a, 'dissolve', 'Cut 13 alpha fade')
    for n, t, f, k, why in KEPT:
        plan.add(n, t, 'U2', U1_LEN + (shift(f) if v1 else f), k, why)
    return plan
c13, v1 = build(False), build(True)
fl13, fl1 = c13.neighbourhood_check(5.0), v1.neighbourhood_check(5.0)
wide13, wide1 = c13.neighbourhood_check(30.0), v1.neighbourhood_check(30.0)   # wider look across the Unit 1 -> 2 join
rows = []
for i, e in enumerate(A['exits']):
    xid = 'X%d' % (i + 1)
    a, b = [int(v) for v in e['cut13_exit'].split()[1].split('-')]
    S, E = [int(v) for v in e['v1_exit'].split()[1].split('-')]
    rows.append(dict(id=xid, asset='; '.join(n for n, _ in TYPES[xid]), objects=', '.join(e['assets']),
                     cut13_local='%d–%d' % (a, b), v1_local='%d–%d' % (shift(S), shift(E)),
                     cut13_exit='fade (alpha dissolve) %d–%d' % (a, b), v1_exit='shrink %d–%d (14 frames, Unit 1 curve)' % (shift(S), shift(E)), reason=e['reason']))
for n, t, f, k, why in KEPT:
    rows.append(dict(id='kept', asset=n, objects='', cut13_local=str(f), v1_local=str(shift(f)), cut13_exit='shrink', v1_exit='shrink (unchanged)', reason=why))
out = dict(rows=rows, cut13_flags=fl13, v1_flags=fl1, cut13_flags_30s=wide13, v1_flags_30s=wide1, v1_plan=v1.rows)
json.dump(out, open(W + 'logs/exit_plan.json', 'w'), indent=1, ensure_ascii=False)
md = ['## Exits, per asset (Unit 2 v1)', '', '| Asset | Local frames Cut 13 → v1 | Cut 13 exit | v1 exit | Reason |', '|---|---|---|---|---|']
md += ['| %(asset)s | %(cut13_local)s → %(v1_local)s | %(cut13_exit)s | %(v1_exit)s | %(reason)s |' % r for r in rows]
md += ['', 'Neighbourhood check (kit/exits.py, 5 s window, film frames incl. Unit 1 FINAL): Cut 13 flags %d, v1 flags %d.' % (len(fl13), len(fl1))]
md += ['- Cut 13 flag: %(type)s: %(a)s %(a_kind)s @%(a_frame)d vs %(b)s %(b_kind)s @%(b_frame)d (%(gap_s)s s)' % x for x in fl13]
md += ['', 'Wider check (30 s window, across the Unit 1 -> 2 join): Cut 13 flags %d, v1 flags %d.' % (len(wide13), len(wide1))]
md += ['- Cut 13 (30 s): %(type)s: %(a)s %(a_kind)s @%(a_frame)d vs %(b)s %(b_kind)s @%(b_frame)d (%(gap_s)s s)' % x for x in wide13]
md += ['- v1 flag: %(type)s: %(a)s %(a_kind)s @%(a_frame)d vs %(b)s %(b_kind)s @%(b_frame)d (%(gap_s)s s)' % x for x in fl1]
open(W + 'logs/exit_plan.md', 'w').write('\n'.join(md)); print('\n'.join(md))
