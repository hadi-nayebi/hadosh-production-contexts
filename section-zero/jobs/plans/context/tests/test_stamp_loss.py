#!/usr/bin/env python3
"""Planted test for STAMP-LOSS-ROOT (MAIN-BOTTLENECK-2212). Two writers touch one row file between
enqueue and push; every line each side added must survive the reconcile that feeds the batch.
Cases (all through branchsync.reconcile, the path that feeds plan_batch):
 A both changed: teammate appends stamp, no `updated` bump; Ravi lane bumps updated + status + own line
 B local unchanged since base; teammate appends stamp with an OLDER `updated` (old code kept local + pushed)
 C both changed, teammate newer: Ravi's own line must survive too
 D objective guard: incoming without Objective never strips it
Exit 0 = all pass. No GitHub calls."""
import os, sys, tempfile, hashlib
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import branchsync, jobguard
def sha(d): return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()
def row(status, upd, *lines):
    return (f'---\nid: 99999\nstatus: {status}\nowner: ravi\nupdated: "{upd}"\n---\nObjective: test row\n' + ''.join(l + '\n' for l in lines)).encode()
fails = 0
def case(name, base, local, remote, must, fm_status):
    global fails
    with tempfile.TemporaryDirectory() as d:
        branchsync.L = d + '/'; branchsync.CACHE = d + '/cache/'; branchsync.BASE = d + '/base.json'
        rel = 'jobs/ctx/99999.md'; rp = branchsync.PRE + rel
        os.makedirs(d + '/jobs/ctx'); open(d + '/' + rel, 'wb').write(local)
        for b in (base, remote): branchsync.cache_put(b)
        branchsync.save_base({rp: sha(base)})
        res = branchsync.reconcile({rp: sha(remote)}, {rel}, lambda s: open(branchsync.CACHE + s, 'rb').read())
        out = open(d + '/' + rel).read()
        ok = all(m in out for m in must) and jobguard.fm(out, 'status') == fm_status
        print(('PASS' if ok else 'FAIL'), name, '| push' if rel in res['push'] else '| no-push', '| status', jobguard.fm(out, 'status'))
        if not ok: fails += 1; print(out)
b = row('claimed', '2026-12-13 21:00 EST', '- created')
case('A both-changed, stamp no bump', b,
     row('done-unreviewed', '2026-12-13 21:10 EST', '- created', '- ravi lane flip line'),
     row('claimed', '2026-12-13 21:00 EST', '- created', '- rev2108-1213 stamp'),
     ['rev2108-1213 stamp', 'ravi lane flip line', 'Objective: test row'], 'done-unreviewed')
case('B local==base, stamp older updated', b, b,
     row('claimed', '2026-12-13 20:55 EST', '- created', '- rev2118-1213 stamp'),
     ['rev2118-1213 stamp'], 'claimed')
case('C both-changed, teammate newer', b,
     row('claimed', '2026-12-13 21:05 EST', '- created', '- ravi own line'),
     row('done', '2026-12-13 21:20 EST', '- created', '- rev2128-1213 stamp'),
     ['rev2128-1213 stamp', 'ravi own line'], 'done')
case('D objective guard', b, b,
     b'---\nid: 99999\nstatus: pending\nupdated: "2026-12-13 21:30 EST"\n---\n- stripped\n',
     ['Objective: test row'], 'claimed')
case('E rev2218: remote status flip, local only bumped updated', b,
     row('claimed', '2026-12-13 22:20 EST', '- created', '- ravi lane updated-bump line'),
     row('done', '2026-12-13 22:18 EST', '- created', '- rev2218-1213 verdict flip'),
     ['rev2218-1213 verdict flip', 'ravi lane updated-bump line', 'Objective: test row'], 'done')
print('RESULT', 'FAIL' if fails else 'ALL PASS', f'{5 - fails}/5'); sys.exit(1 if fails else 0)
