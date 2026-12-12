#!/usr/bin/env python3
"""Noema's next 12 rows (ALLOC-0031, Hadi 2026-12-12 00:30: allocate properly between Ravi and Noema).

  noema_next.py        -> writes plans/hq/NOEMA_NEXT.md (regenerated every TLDR run) and prints a summary line

Order: GAPCLOSE (B041-B048) first, then by tier T0..T4, then oldest row. Only status pending, owner noema,
no .claim lock. Each row names the playbook it runs under. Also prints her done-last-hour / owned and the
pending split ravi/noema, for the TLDR '🧑‍🏫 Noema:' line.
"""
import os, re, glob, datetime, collections
from zoneinfo import ZoneInfo
P = os.path.expanduser('~/workspace/section-zero/polish/plans/')
TZ = ZoneInfo('America/New_York')


def fm(h, k):
    m = re.search(rf'^{k}:\s*(.*)$', h, re.M)
    return m.group(1).strip().strip('"') if m else ''


def playbook(fam, jid):
    f = fam.upper()
    if f == 'GAPCLOSE': return "the row's own DONE MEANS block (one ✅ CLOSED line per gap)"
    if f == 'TX' or jid.startswith('TX-'): return 'plans/playbooks/TX.md'
    if f.startswith('ALT'): return 'plans/playbooks/ALT.md'
    if f.startswith('RECIPE'): return 'plans/context/PLAN_READY_RECIPE.md'
    if f.startswith('STD'): return 'plans/playbooks/STD.md'
    return 'plans/playbooks/CTX.md'


def main():
    now = datetime.datetime.now(TZ)
    rows = []
    for p in glob.glob(P + 'jobs/ctx/*.md'):
        t = open(p, errors='replace').read(4000)
        if not t.startswith('---'): continue
        h = t.split('---', 2)[1]
        rows.append({k: fm(h, k) for k in ('id', 'row', 'beat', 'family', 'stage', 'status', 'owner', 'tier', 'updated')} | {'p': p})
    pend = collections.Counter(r['owner'] for r in rows if r['status'] == 'pending')
    owned = [r for r in rows if r['owner'] == 'noema']
    done_h = 0
    for r in owned:
        if r['status'].startswith('done'):
            try:
                u = datetime.datetime.strptime(r['updated'][:16], '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
                done_h += (now - u).total_seconds() <= 3600
            except ValueError:
                pass
    cand = [r for r in owned if r['status'] == 'pending' and not os.path.exists(r['p'] + '.claim')]
    cand.sort(key=lambda r: (r['family'] != 'GAPCLOSE', r['tier'] or 'T9', int(r['row'] or 0)))
    nxt = cand[:12]
    L = [f'# NOEMA_NEXT — generated {now:%Y-%m-%d %H:%M} EST by plans/context/noema_next.py (do not hand-edit)', '',
         'Load first: plans/CONTEXT_HUB.md · allocation rules: plans/hq/ALLOCATION.md', '',
         'Claim exactly these rows, in this order, using the playbook named on each. One row = one file-countable change',
         '(a closed gap line, a sourced beat-file row, a job front-matter flip). Report "claimed N, done M, gap lines closed K".', '',
         f'Noema: done last hour {done_h} / owned {len(owned)} · pending split ravi {pend["ravi"]} / noema {pend["noema"]}', '',
         '| # | row | id | beat | tier | playbook |', '|---|---|---|---|---|---|']
    for i, r in enumerate(nxt, 1):
        L.append(f"| {i} | {r['row']} | {r['id']} | {r['beat']} | {r['tier']} | {playbook(r['family'], r['id'])} |")
    open(P + 'hq/NOEMA_NEXT.md', 'w').write('\n'.join(L) + '\n')
    print(f'NOEMA_NEXT: {len(nxt)} rows · done last hour {done_h}/{len(owned)} owned · pending split R {pend["ravi"]} / N {pend["noema"]}')


if __name__ == '__main__':
    main()
