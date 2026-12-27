"""U1-GEN-DASH pure-Python proof: dash-island expectations per stroke/frame (kit/ink_dash mirror of the node
group) vs FIX1 reference and vs the islands the 01:01 GEN build measured. Writes proof/gen-dash-expect.json."""
import json, sys, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'kit'))
import ink_dash
d = json.load(open(os.path.join(ROOT, 'unit1-fix2/spec/u1-dash-strokes.json')))
P = json.load(open(os.path.join(ROOT, 'unit1-fix2/proof/u1-dash-stroke-proof.json')))['paths']
A1, A2 = 'B005 | Alternative 1 • dashed stroke', 'B005 | Alternative 2 • dashed stroke'
observed = {(A1, 674): 6, (A2, 674): 4, (A1, 678): 6, (A2, 678): 6}   # gen-build.log 01:01 VERIFY dash islands
rep = dict(job='U1-GEN-DASH', strokes={}, checks=[]); fails = []
def chk(name, ok, detail):
    rep['checks'].append(dict(check=name, ok=bool(ok), detail=detail));  ok or fails.append(name)
for i, st in enumerate(d['strokes'], 1):
    pts = st['points']; L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:])); ref = P[str(i)]
    f0, f1 = ref['drawon_frames']
    exp = {f: ink_dash.expected_islands(st, L, f) for f in range(f0 - 2, f1 + 3)}
    for f in ink_dash.check_frames(st): exp[f] = ink_dash.expected_islands(st, L, f)
    rep['strokes'][st['name']] = dict(L=L, drawon=[f0, f1], expected=exp,
                                      fix1_dashes_drawn={f: ref['dashes_drawn_fix1'][f - f0] for f in range(f0, f1 + 1)})
    chk('%s length = proof L' % st['name'], abs(L - ref['L']) < 1e-4, [L, ref['L']])
    chk('%s 0 islands up to its first key f%d (FIX1 0)' % (st['name'], f0), all(exp[f] == 0 for f in range(f0 - 2, f0 + 1)), [exp[f] for f in range(f0 - 2, f0 + 1)])
    chk('%s 6 islands from its last key f%d and f1000 (FIX1 6 = 6 replaced objects)' % (st['name'], f1),
        all(exp[f] == 6 for f in (f1, f1 + 1, f1 + 2, 1000)), [exp[f] for f in (f1, f1 + 1, f1 + 2, 1000)])
    chk('%s monotone draw-on' % st['name'], all(exp[f] <= exp[f + 1] for f in range(f0, f1)), [exp[f] for f in range(f0, f1 + 1)])
    for f in ink_dash.check_frames(st):
        if (st['name'], f) in observed:
            chk('GEN measured %s@%d = expectation' % (st['name'], f), observed[(st['name'], f)] == exp[f], [observed[(st['name'], f)], exp[f]])
chk('Alt 2 at f674 is mid-draw: FIX1 had 4 dashes drawn, expectation 4 (old shared "6 at f674" rule wrong)',
    P['2']['dashes_drawn_fix1'][674 - 667] == 4.0 and rep['strokes'][A2]['expected'][674] == 4, [P['2']['dashes_drawn_fix1'][7], rep['strokes'][A2]['expected'][674]])
# negative controls: the check must bite
L1 = rep['strokes'][A1]['L']; g = d['strokes'][0]['reveal_keys'][0][1] * L1 - d['strokes'][0]['phase']
chk('Alt 1 f663: pen sits exactly on the first dash start (|lim - phase| < EPS); node deletes the zero-length sliver, '
    'mirror now uses the same EPS so both give 0 (old mirror gave 1 here: sliver counted, FIX1 shows nothing)',
    abs(g) < ink_dash.EPS and ink_dash.expected_islands(d['strokes'][0], L1, 663) == 0, 'lim - phase = %.3g' % g)
bad = dict(d['strokes'][1]); bad['reveal_keys'] = [[667, 0.0526], [674, 0.9847]]   # Alt 2 retimed to end at 674
chk('NEG: a stroke retimed to end at f674 would change the f674 expectation (4 -> 6)',
    ink_dash.expected_islands(bad, P['2']['L'], 674) == 6, ink_dash.expected_islands(bad, P['2']['L'], 674))
rep['result'] = 'FAIL' if fails else 'PASS'; rep['fails'] = fails
json.dump(rep, open(os.path.join(ROOT, 'unit1-build/proof/gen-dash-expect.json'), 'w'), indent=1, default=str)
for c in rep['checks']: print('PASS' if c['ok'] else 'FAIL', c['check'], c['detail'])
print('U1-GEN-DASH PROOF', rep['result'])
