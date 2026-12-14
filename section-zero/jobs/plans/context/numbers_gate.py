#!/usr/bin/env python3
"""numbers_gate.py — refuses a report whose headline numbers don't come from plans/hq/NUMBERS.json
(RAVI_MISTAKES M-02 + M-01, Hadi 2026-12-13 22:57).

M-02 tonight: review backlog quoted as 159, 167, 173 (grep) and 175 (chart) within 20 minutes:
each tool counted its own way. NUMBERS.json (written by strategy.py every run) is the one source.

Refuses when:
  - NUMBERS.json is older than 20 min (re-run strategy.py first)
  - a 'backlog N' / 'waiting[- ]review N' / 'review pile N' number ≠ NUMBERS.json backlog
    (a 'A→B' or 'A → B' pair is checked on B, the current value)
  - any unit score claim fails pdfscore.gate (99/real-99/100 not supported by files)

Usage: numbers_gate.py <report-file|->     exit 0 PASS, 1 REFUSED
       numbers_gate.py --test
"""
import os, sys, re, json, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
NUM = os.path.join(HERE, '..', 'hq', 'NUMBERS.json')
MAX_AGE_MIN = 20
PAT = re.compile(r'(?:backlog|waiting[- ]review|review pile|reviews waiting)\D{0,12}?(\d{1,4})(?:\s*(?:→|->|to)\s*(\d{1,4}))?', re.I)

def _now():
    from zoneinfo import ZoneInfo
    return datetime.datetime.now(ZoneInfo('America/New_York')).replace(tzinfo=None)

def gate(text, nums, now=None, units=None):
    bad = []
    now = now or _now()
    try: t = datetime.datetime.strptime(nums['t'], '%Y-%m-%d %H:%M')
    except Exception: return ['NUMBERS.json has no readable t — run strategy.py']
    age = (now - t).total_seconds() / 60
    if age > MAX_AGE_MIN: bad.append(f'NUMBERS.json is {age:.0f} min old (> {MAX_AGE_MIN}) — run strategy.py, then quote it')
    for m in PAT.finditer(text):
        v = int(m.group(2) or m.group(1))
        if v != nums.get('backlog'):
            bad.append(f'"{m.group(0).strip()}" ≠ NUMBERS.json backlog {nums.get("backlog")} @ {nums.get("t")}')
    try:
        import pdfscore
        bad += pdfscore.gate(text, units) if units else pdfscore.gate(text)
    except Exception as e:
        bad.append(f'pdfscore gate unreadable: {e}')
    return bad

def test():
    import tempfile, shutil, pdfscore
    ok = True
    now = datetime.datetime(2026, 12, 13, 23, 0)
    n = {'t': '2026-12-13 22:55', 'backlog': 145}
    empty = tempfile.mkdtemp()
    ok &= gate('waiting-review 175 rising', n, now, empty) != []        # BAD: chart's own denominator
    ok &= gate('backlog 166→159', n, now, empty) != []                  # BAD: current value wrong
    ok &= gate('backlog 166→145 falling', n, now, empty) == []          # GOOD
    ok &= gate('🧭 SURGE (backlog 145, oldest 4h)', n, now, empty) == []
    ok &= gate('backlog 145', {'t': '2026-12-13 22:20', 'backlog': 145}, now, empty) != []   # BAD: stale source
    shutil.rmtree(empty)
    print('NUMBERS-GATE-TEST', 'PASS' if ok else 'FAIL'); return 0 if ok else 1

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--test': sys.exit(test())
    txt = sys.stdin.read() if not a or a[0] == '-' else open(a[0]).read()
    try: nums = json.load(open(NUM))
    except Exception as e:
        print('NUMBERS-GATE REFUSED: NUMBERS.json missing/unreadable — run strategy.py', e); sys.exit(1)
    b = gate(txt, nums)
    for x in b: print('NUMBERS-GATE REFUSED:', x)
    if not b: print(f'NUMBERS-GATE PASS (backlog {nums["backlog"]} @ {nums["t"]})')
    sys.exit(1 if b else 0)
