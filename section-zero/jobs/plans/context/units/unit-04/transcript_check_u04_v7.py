#!/usr/bin/env python3
"""transcript_check (Unit 4): the balloons ACTUALLY DRAWN in the PDF (balloons_drawn_v7.json, written by the build)
must equal the locked transcript exactly, beat by beat (TRANSCRIPT_LOCKED.md; B036 = hinge-in "You guessed it again."
+ locked s2). Linked split balloons are re-joined (the "…" hand-off removed) before comparing. Exit 1 on any mismatch.
Also checks desc_v7.json balloon_text joins to the same line. usage: python3 transcript_check_u04.py [--test]"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
def locked():
    L = {}
    for l in open(H + '/TRANSCRIPT_LOCKED.md'):
        m = re.match(r'^(B0\d\d)(?: s2)?\s{2,}(.+?)(?:\s{3,}(?:EDIT|\(closing).*)?$', l.rstrip())
        if m: L[m.group(1)] = m.group(2).strip()
    L['B036'] = 'You guessed it again. ' + L['B036']
    return L
def join(parts):
    s = ' '.join(parts)
    return re.sub(r'\s+', ' ', s.replace('… …', ' ').replace('…', ' ')).strip()
def check(drawn, L):
    got, bad = {}, []
    for k in sorted(drawn, key=int):
        got.setdefault(drawn[k]['beat'], []).append(join(drawn[k]['balloons']))
    for b, line in L.items():
        g = ' '.join(got.get(b, []))
        if g != line: bad.append((b, line, g))
    return bad
if '--test' in sys.argv:  # planted bad case must fail, good must pass
    L = {'B001': 'One two, three.'}
    assert not check({'1': {'beat': 'B001', 'balloons': ['One two,…', '…three.']}}, L)
    assert check({'1': {'beat': 'B001', 'balloons': ['One too,…', '…three.']}}, L)
    print('test ok'); sys.exit(0)
L = locked(); drawn = json.load(open(H + '/balloons_drawn_v7.json'))
bad = check(drawn, L)
D = json.load(open(H + '/desc_v7.json')); dd = {}
for p in D['panels']: dd.setdefault(p['beat'], []).append(' '.join(p['balloon_text']))
bad += [(b, L[b], ' '.join(v)) for b, v in dd.items() if ' '.join(v) != L[b]]
for b, l, g in bad: print('MISMATCH', b, '| locked:', l, '| drawn:', g)
print(f"transcript_check unit-04: {len(L)} beats, drawn panels {len(drawn)}, mismatches {len(bad)}")
sys.exit(1 if bad else 0)
