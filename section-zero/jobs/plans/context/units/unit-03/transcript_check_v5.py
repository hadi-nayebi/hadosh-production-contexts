#!/usr/bin/env python3
"""transcript_check_v5: balloon text of desc_v5 joined per beat == TRANSCRIPT_LOCKED.md (exact string compare after
whitespace normalisation; curly/straight apostrophes unified). Writes transcript_check_v5.md. Exit 1 on any mismatch."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(H, 'desc_v5.json')))
LOCK = {}
for l in open(os.path.join(H, 'TRANSCRIPT_LOCKED.md')):
    m = re.match(r'^(B\d+[a-z0-9]*)\s{2,}(.+)$', l.strip())
    if m: LOCK[m.group(1)] = m.group(2).strip()
LOCK['B035.1'] = LOCK.pop('B035a'); LOCK['B036'] = LOCK.pop('B036s1'); LOCK['B020-hinge'] = 'You guessed it right.'
n = lambda s: ' '.join(s.replace('\u2019', "'").split())
got = {}
for p in D['panels']:
    bt = p['balloon_text']
    if p['panel'] == 1: got.setdefault('B020-hinge', []).extend(bt); continue
    if '/' in p['beat']:
        b1, b2 = p['beat'].split('/'); got.setdefault(b1, []).append(bt[0]); got.setdefault(b2, []).extend(bt[1:])
    else: got.setdefault(p['beat'], []).extend(bt)
rows, bad = [], 0
for b, t in LOCK.items():
    g = n(' '.join(got.get(b, []))); ok = g == n(t); bad += not ok
    rows.append(f"| {b} | {'MATCH' if ok else 'MISMATCH'} | {g if not ok else ''} |")
extra = [b for b in got if b not in LOCK]
out = ['# Unit 3 v5 transcript check (balloons vs TRANSCRIPT_LOCKED.md)', '', f'{len(LOCK) - bad}/{len(LOCK)} beats MATCH, {bad} MISMATCH, extra beats: {extra or "none"}', '',
       '| beat | verdict | balloon text if mismatched |', '|---|---|---|'] + rows
open(os.path.join(H, 'transcript_check_v5.md'), 'w').write('\n'.join(out) + '\n')
print(out[2]); sys.exit(1 if bad or extra else 0)
