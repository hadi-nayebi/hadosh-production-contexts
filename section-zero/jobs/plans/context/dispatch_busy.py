#!/usr/bin/env python3
"""Dispatcher slot counter (DISPATCH-SLOTCOUNT-1740, Ravi 2026-12-13 17:40 EST).

Fault fixed: sz-dispatch-5min counted EVERY claimed/running row in plans/jobs/ctx
as its own busy slot (Context-lane PDFs, Noema rows, main-chat gate rows). At
17:18-17:38 busy read 7-9 vs SLOTS 4 while 0 of those rows were dispatcher
workers, so it refilled 0 for 4+ cycles and its 37-row lane queue sat still.

Rule: busy = rows the dispatcher itself claimed, i.e. front matter
`claimed_by: dispatcher`, status claimed/running, updated within 25 min.
Other lanes' claimed rows are reported for information only, never counted.
Machine guard: 5-min load average (1-min is too spiky) decides the refill cap.
  load5 <= GUARD_FULL (6)   -> refill up to SLOTS - busy
  load5 <= GUARD_ONE  (12)  -> refill at most 1
  load5 >  GUARD_ONE        -> refill 0, EXCEPT 1 when own busy is 0 and load5 <= 30
                               (so the lane queue never stalls completely; seen 8-35 normally)
Usage: dispatch_busy.py [--json]   |   dispatch_busy.py --test
"""
import re, glob, os, sys, json, datetime, subprocess

P = os.path.expanduser('~/workspace/section-zero/polish/plans')
G = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/dispatcher')
GUARD_FULL, GUARD_ONE, GUARD_FLOOR, FRESH_MIN = 6.0, 12.0, 30.0, 25

def now_est():
    out = subprocess.run(['bash', '-c', "TZ=America/New_York date '+%Y-%m-%d %H:%M'"], capture_output=True, text=True).stdout.strip()
    return datetime.datetime.strptime(out, '%Y-%m-%d %H:%M')

def fm(text):
    m = re.match(r'^---\n(.*?)\n---', text, re.S)
    return m.group(1) if m else ''

def field(f, k):
    m = re.search(rf'^{k}:\s*"?([^"\n]*)"?\s*$', f, re.M)
    return m.group(1).strip() if m else ''

def classify(rows, now):
    own, other = [], []
    for name, f in rows:
        st = field(f, 'status')
        if st not in ('claimed', 'running'):
            continue
        u = re.match(r'(\d{4}-\d\d-\d\d \d\d:\d\d)', field(f, 'updated'))
        age = (now - datetime.datetime.strptime(u.group(1), '%Y-%m-%d %H:%M')).total_seconds() / 60 if u else 1e9
        rec = {'row': name, 'id': field(f, 'id'), 'lane': field(f, 'lane'), 'age_min': round(age)}
        if field(f, 'claimed_by') == 'dispatcher':
            rec['stale'] = age > FRESH_MIN
            own.append(rec)
        else:
            rec['claimed_by'] = field(f, 'claimed_by') or field(f, 'owner')
            other.append(rec)
    return own, other

def refill_cap(slots, busy, load5):
    free = max(0, slots - busy)
    if load5 <= GUARD_FULL: return free, 'ok'
    if load5 <= GUARD_ONE: return min(1, free), 'load guard: max 1'
    if busy == 0 and load5 <= GUARD_FLOOR: return min(1, free), 'load guard: floor 1 (lane never fully stops)'
    return 0, 'load guard: 0'

def main():
    if '--test' in sys.argv:
        now = datetime.datetime(2026, 12, 13, 17, 40)
        mk = lambda st, cb, up, lane='x': f"status: {st}\nupdated: \"{up}\"\nlane: {lane}\n" + (f"claimed_by: {cb}\n" if cb else '')
        rows = [('a', mk('claimed', '', '2026-12-13 17:35', 'context')),       # other lane -> not busy
                ('b', mk('claimed', 'main', '2026-12-13 17:30', 'main')),       # main -> not busy
                ('c', mk('claimed', 'dispatcher', '2026-12-13 17:30')),         # own fresh -> busy
                ('d', mk('running', 'dispatcher', '2026-12-13 17:00')),         # own stale -> busy, stale flag
                ('e', mk('pending', 'dispatcher', '2026-12-13 17:39'))]         # pending -> ignored
        own, other = classify(rows, now)
        ok = len(own) == 2 and len(other) == 2 and [r['stale'] for r in own] == [False, True]
        ok &= refill_cap(4, 2, 3.0) == (2, 'ok') and refill_cap(4, 2, 9.0)[0] == 1 and refill_cap(4, 2, 20.0)[0] == 0 and refill_cap(4, 0, 20.0)[0] == 1 and refill_cap(4, 0, 35.0)[0] == 0
        print('TEST PASS' if ok else f'TEST FAIL own={own} other={other}')
        sys.exit(0 if ok else 1)
    rows = []
    for p in glob.glob(f'{P}/jobs/ctx/*.md'):
        try: rows.append((os.path.basename(p)[:-3], fm(open(p, errors='ignore').read(6000))))
        except OSError: pass
    slots = int(open(f'{G}/SLOTS').read().strip() or 4)
    load5 = os.getloadavg()[1]
    own, other = classify(rows, now_est())
    cap, why = refill_cap(slots, len(own), load5)
    res = {'slots': slots, 'busy_own': len(own), 'own': own, 'other_lanes_claimed': len(other), 'other': other,
           'load5': round(load5, 1), 'refill_cap': cap, 'guard': why}
    if '--json' in sys.argv: print(json.dumps(res, indent=1))
    else:
        print(f"slots {slots} busy(own) {len(own)} other-lanes-claimed {len(other)} load5 {load5:.1f} refill_cap {cap} ({why})")
        for r in own: print(f"  own {r['row']} {r['id']} age {r['age_min']}m{' STALE' if r['stale'] else ''}")

if __name__ == '__main__':
    main()
