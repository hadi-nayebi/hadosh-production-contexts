#!/usr/bin/env python3
"""Write one create-only message into Ravi's team git mailbox plans/hq/team_ravi/ (Hadi 2026-12-14 16:26).
Prints the file path relative to plans/ so the caller adds it to its FINAL jobcommit --files (message + work = one commit).
  team_post.py --from <lane> [--to main] [--kind end-of-run] [--re -] [--rows -] [--needs-main no] --body "<text>"
  team_post.py --test   (planted test in a temp dir)
Never edits or deletes an existing file; a same-minute clash gets a -2, -3 suffix.
"""
import argparse, os, sys, tempfile, datetime
from zoneinfo import ZoneInfo
PLANS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')) + os.sep  # plans/ root relative to this file; was hardcoded to a polish tree absent on lane VMs (queueR153)
KINDS = {'end-of-run', 'ask', 'answer', 'escalation', 'lesson'}

def post(frm, body, to='main', kind='end-of-run', re_='-', rows='-', needs_main='no', root=PLANS, now=None):
    if kind not in KINDS: raise SystemExit(f'team_post: bad kind {kind}')
    if needs_main not in ('yes', 'no'): raise SystemExit('team_post: --needs-main yes|no')
    if not body.strip(): raise SystemExit('team_post: empty body refused')
    now = now or datetime.datetime.now(ZoneInfo('America/New_York'))
    lane = ''.join(c for c in frm.lower() if c.isalnum() or c == '-') or 'unknown'
    hhmm = now.strftime('%H%M'); base_id = f'{lane}-{now:%Y%m%d}-{hhmm}'
    d = os.path.join(root, 'hq', 'team_ravi'); os.makedirs(d, exist_ok=True)
    mid, n = base_id, 1
    while os.path.exists(os.path.join(d, f'{mid}__{lane}__{hhmm}.md')):
        n += 1; mid = f'{base_id}-{n}'
    p = os.path.join(d, f'{mid}__{lane}__{hhmm}.md')
    txt = (f'---\nid: {mid}\nfrom: {lane}\nto: {to}\nkind: {kind}\nre: {re_}\nrows: {rows}\n'
           f'needs_main: {needs_main}\nat: {now:%Y-%m-%d %H:%M:%S %Z}\n---\n{body.strip()}\n')
    with open(p, 'x', encoding='utf-8') as f: f.write(txt)
    return os.path.relpath(p, root)

def test():
    with tempfile.TemporaryDirectory() as t:
        t += '/'
        fixed = datetime.datetime(2026, 12, 14, 16, 40, tzinfo=ZoneInfo('America/New_York'))
        a = post('tldr', 'ran', root=t, now=fixed); b = post('tldr', 'ran again', root=t, now=fixed)
        ok = a != b and os.path.exists(t + a) and os.path.exists(t + b) and 'needs_main: no' in open(t + a).read()
        try: post('tldr', '  ', root=t, now=fixed); ok = False
        except SystemExit: pass
        try: post('tldr', 'x', kind='bogus', root=t, now=fixed); ok = False
        except SystemExit: pass
        print('TEAM_POST TEST', 'PASS' if ok else 'FAIL', a, b); return 0 if ok else 1

if __name__ == '__main__':
    if sys.argv[1:] == ['--test']: sys.exit(test())
    ap = argparse.ArgumentParser(); ap.add_argument('--from', dest='frm', required=True)
    ap.add_argument('--to', default='main'); ap.add_argument('--kind', default='end-of-run')
    ap.add_argument('--re', dest='re_', default='-'); ap.add_argument('--rows', default='-')
    ap.add_argument('--needs-main', default='no'); ap.add_argument('--body', required=True)
    a = ap.parse_args()
    print(post(a.frm, a.body, a.to, a.kind, a.re_, a.rows, a.needs_main))
