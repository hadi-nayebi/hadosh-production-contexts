#!/usr/bin/env python3
"""Unit 2 v4 transcript check (UPDF-99-U02-1600): per beat, concatenated balloon text of desc_v4.json panels ==
locked line in TRANSCRIPT_v1.md (B009 includes the Unit-1 hinge sentence shown in P1; B021 = sentence 1 only).
Also: balloons <= 2 per panel, and balloon_text (markup stripped) == balloons. Writes transcript_check_v4.md."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(H + '/desc_v4.json'))
lock = {}
for l in open(H + '/TRANSCRIPT_v1.md', encoding='utf-8'):
    m = re.match(r'(B0\d\d)(s1)?\s{2,}(.*)', l.rstrip('\n'))
    if m: lock[m.group(1)] = m.group(3).split('  [')[0].strip()
lock['B009'] = "Let's try the simplest thing. " + lock['B009']
got, rows, bad = {}, [], 0
for p in D['panels']:
    got.setdefault(p['beat'], []).append(' '.join(p['balloon_text']))
    strip = [re.sub(r'\*\*', '', b) for b in p['balloons']]
    if len(p['balloons']) > 2 or ' '.join(strip) != ' '.join(p['balloon_text']):   # balloon_text is per sentence, balloons per balloon
        bad += 1; rows.append(f"| {p.get('label', 'P%d' % p['panel'])} | balloons {len(p['balloons'])} | markup/text mismatch |")
out = ['# Unit 2 v4 transcript check (UPDF-99-U02-1600, 2026-12-13)', '',
       'Source: TRANSCRIPT_v1.md (LOCKED 19:19 + B019 fix 23:03) vs desc_v4.json balloon_text, per beat.', '',
       '| beat | panels | result |', '|---|---|---|']
for b, t in lock.items():
    g = ' '.join(got.get(b, [])); ok = g == t; bad += (not ok)
    out.append(f"| {b} | {len(got.get(b, []))} | {'MATCH' if ok else 'MISMATCH: ' + g + ' / locked: ' + t} |")
out += [''] + rows + ['', f"Beats {len(lock)}, defects {bad}. Panels {len(D['panels'])}, max balloons/panel {max(len(p['balloons']) for p in D['panels'])}."]
open(H + '/transcript_check_v4.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out[-1:])); raise SystemExit(1 if bad else 0)
