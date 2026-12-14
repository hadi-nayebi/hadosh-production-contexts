#!/usr/bin/env python3
"""phantom_gate.py — mechanical gate (learn1607-1214, v24/v25).
Diagnosis: STRATEGY oldest-10 listed rows 54656/54696/54616/54416 with no job
file at head; lanes wasted wakes hand-checking phantoms (rev1548/rev1558,
exec1601). Exhortation falsified -> code gate.
Rule: a row may be allocated/reviewed only if plans/jobs/ctx/<row>.md exists
in the same tree STRATEGY was generated from; STRATEGY header >15m old is
refused for allocation (ESC-STRATEGY-AGE-0330, now mechanical).
Usage: phantom_gate.py STRATEGY.md CTX_DIR [now 'YYYY-MM-DD HH:MM']
Exit 0 clean, 1 phantom/stale found (named), 2 usage.
Hypothesis: phantom count in oldest-10 =0 next 3 wakes; recurrence falsifies.
"""
import re, sys, os, datetime
def check(strategy_text, existing_rows, now=None):
    problems=[]
    m=re.search(r'# STRATEGY — (\d{4}-\d{2}-\d{2} \d{2}:\d{2})', strategy_text)
    if m and now:
        gen=datetime.datetime.strptime(m.group(1),'%Y-%m-%d %H:%M')
        age=(now-gen).total_seconds()/60
        if age>15: problems.append(f'STRATEGY-STALE age={age:.0f}m>15m gen={m.group(1)} refuse allocation, re-run strategy.py')
    for row in re.findall(r'^- row (\d+) ', strategy_text, re.M):
        if row not in existing_rows:
            problems.append(f'PHANTOM row {row}: no plans/jobs/ctx/{row}.md at head, refuse allocation')
    return problems
def selftest():
    now=datetime.datetime(2026,12,14,16,10)
    bad="# STRATEGY — 2026-12-14 15:53\n- row 54656 X\n- row 54376 Y\n"
    p=check(bad, {'54376'}, now)
    assert any('PHANTOM row 54656' in x for x in p), p
    assert any('STRATEGY-STALE' in x for x in p), p
    good="# STRATEGY — 2026-12-14 16:00\n- row 54376 Y\n"
    assert check(good, {'54376'}, now)==[]
    print('PHANTOM-GATE PASS planted phantom+stale refused, clean passes'); return 0
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--selftest': raise SystemExit(selftest())
    if len(sys.argv)<3: print(__doc__); raise SystemExit(2)
    text=open(sys.argv[1]).read()
    existing={f[:-3] for f in os.listdir(sys.argv[2]) if f.endswith('.md')}
    now=datetime.datetime.strptime(sys.argv[3],'%Y-%m-%d %H:%M') if len(sys.argv)>3 else datetime.datetime.now()
    probs=check(text, existing, now)
    for p in probs: print(p)
    print('PHANTOM-GATE', 'FAIL' if probs else 'PASS', len(probs))
    raise SystemExit(1 if probs else 0)
