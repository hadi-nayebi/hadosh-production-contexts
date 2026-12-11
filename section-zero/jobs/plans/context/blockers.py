#!/usr/bin/env python3
"""Per-family unblocked vs blocked report for CTX_JOBLIST.md (HQ order hq-20261211-1338).
Read-only. Dependencies (CTX.md):
  S   needs C + W + H done for the beat (H may be a range row, e.g. B036-B040)
  W2/H2/S2/N2/A2 need their pass-1 row (W/H/S/N/A) done for the beat
  N/A (future-beat neighbours / alternates) need S done on at least one neighbour beat (prev or next in job-list beat order)
  HAND A>B needs C done on both A and B
  CPT-MERGE needs every CPT part done
Everything else: unblocked (leaf families).
Done = state starts with plain 'done' (done-partial counts as done for dependency, done-skip = skipped, never blocks or unblocks).
Usage: python3 blockers.py [--md]  (prints table; --md writes context/BLOCKERS.md)"""
import re, sys, os, collections, datetime, subprocess
B = os.path.expanduser('~/workspace/section-zero/polish/plans')
rows = []
for line in open(f'{B}/CTX_JOBLIST.md'):
    m = re.match(r'^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*(.*?)\s*\|\s*$', line)
    if m:
        rows.append(dict(n=m[1], beat=m[2], pas=m[3], st=m[4]))

def state(r):
    s = r['st'].lower()
    if s.startswith('done-skip') or s.startswith('skip'): return 'skip'
    if s.startswith('done'): return 'done'
    if s.startswith('running'): return 'running'
    return 'pending'

def bnum(b):
    m = re.match(r'B(\d+)([a-z]?)', b)
    return (int(m[1]), m[2]) if m else None

def in_range(beat, rng):
    m = re.match(r'B(\d+)-B(\d+)$', rng)
    k = bnum(beat)
    return bool(m and k and int(m[1]) <= k[0] <= int(m[2]))

done = collections.defaultdict(set)   # pass -> beats done
for r in rows:
    if state(r) == 'done':
        done[r['pas']].add(r['beat'])

def is_done(pas, beat):
    if beat in done[pas]: return True
    return any(in_range(beat, x) for x in done[pas])

order = []
for r in rows:
    if r['pas'] in ('W', 'S') and bnum(r['beat']) and r['beat'] not in order:
        order.append(r['beat'])
idx = {b: i for i, b in enumerate(order)}

def blocker(r):
    p, b = r['pas'], r['beat']
    if p == 'S':
        miss = [x for x in ('C', 'W', 'H') if not is_done(x, b)]
        return ('needs ' + '+'.join(miss)) if miss else None
    if p in ('W2', 'H2', 'S2', 'N2', 'A2'):
        return None if is_done(p[0] if p != 'N2' and p != 'A2' else p[0], b) else f'needs {p[0]}'
    if p in ('N', 'A'):
        i = idx.get(b)
        if i is None: return 'needs neighbour S'
        nb = [order[j] for j in (i - 1, i + 1) if 0 <= j < len(order)]
        return None if any(is_done('S', x) for x in nb) else 'needs neighbour S'
    if p == 'HAND' and '>' in b:
        a, c = b.split('>')
        miss = [x for x in (a, c) if not is_done('C', x)]
        return ('needs C ' + ','.join(miss)) if miss else None
    if p == 'CPT-MERGE':
        left = [x for x in rows if x['pas'] == 'CPT' and state(x) == 'pending']
        return f'needs {len(left)} CPT parts' if left else None
    return None

fam = collections.OrderedDict()
for r in rows:
    s = state(r)
    f = fam.setdefault(r['pas'], dict(done=0, running=0, skip=0, unblocked=0, blocked=0, why=collections.Counter()))
    if s in ('done', 'running', 'skip'):
        f[s] += 1; continue
    w = blocker(r)
    if w: f['blocked'] += 1; f['why'][w] += 1
    else: f['unblocked'] += 1

now = subprocess.run(['bash', '-c', 'TZ=America/New_York date "+%H:%M"'], capture_output=True, text=True).stdout.strip()
out = [f'# BLOCKERS — {now} EST (src: CTX_JOBLIST.md, script context/blockers.py)', '',
       '| family | done | running | skipped | unblocked | blocked | blocked by |', '|---|---|---|---|---|---|---|']
for p, f in fam.items():
    if p in ('J',): pass
    why = ' · '.join(f'{k} {v}' for k, v in f['why'].most_common(3))
    out.append(f"| {p} | {f['done']} | {f['running']} | {f['skip']} | {f['unblocked']} | {f['blocked']} | {why} |")
txt = '\n'.join(out) + '\n'
print(txt)
if '--md' in sys.argv:
    open(f'{B}/context/BLOCKERS.md', 'w').write(txt)
