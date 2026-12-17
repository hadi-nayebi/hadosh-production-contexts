#!/usr/bin/env python3
"""Share every Hadi main-chat message about the shared system with Noema, the same turn
(Hadi 2026-12-16 00:21: "never keep Noema in dark… put them in your mailbox notes as a habit").
  share_hadi.py share <hadi_msg_id> <HH:MM> <hadi_words_file> <ravi_gist_file>  -> creates an r-note via new_note.py, logs it
  share_hadi.py check <hadi_msg_id> [...]  -> exit 1 + lists ids with no share yet (sprint safety net)
  share_hadi.py --selftest
Ledger: hq/HADI_SHARED.jsonl (one row per Hadi message: id, time, note). Same id twice = no second note (exit 0, prints the first).
Message ids must be UUIDs: share/check refuse non-UUID ids (exit 2, nothing written). The gate applies to new
share/check calls only; reading the ledger is unchanged, so pre-existing alias rows still parse."""
import json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
UUID_RE = re.compile(r'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}')
def is_uuid(mid): return isinstance(mid, str) and bool(UUID_RE.fullmatch(mid))
def refuse_non_uuid(ids):
    bad = [i for i in ids if not is_uuid(i)]
    if bad: sys.stderr.write('refusing non-uuid message id(s): ' + ', '.join(str(i) for i in bad) + '\n')
    return bool(bad)
def ledger(d): return os.path.join(d, 'HADI_SHARED.jsonl')
def rows(d):
    p = ledger(d)
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []
def share(d, inbox, mid, hhmm, words, gist):
    ids = [i for i in mid.split(',') if i]  # several Hadi messages answered in one turn = one note, every id recorded (main 21:47: comma list was refused, 2nd id unrecorded, sprint re-shared + false 'main missed')
    if not ids or refuse_non_uuid(ids): return 2
    have = {r['id']: r['note'] for r in rows(d)}
    if all(i in have for i in ids): print(have[ids[0]]); return 0
    new = [i for i in ids if i not in have]; mid = ','.join(new)
    body = (f"# r-NEXT — Hadi {hhmm} (main chat, shared same turn): {words.strip().splitlines()[0][:90]}\n\n"
            f"Hadi said, verbatim ({hhmm} EST, msg {mid}):\n> " + words.strip().replace('\n', '\n> ') +
            f"\n\nRavi's first thinking / what I'm doing:\n{gist.strip()}\n\n"
            "Your view? If it touches the shared system, it gets a row in plans/plan/DESIGN_LOG.md and isn't settled until your view is in.\n")
    with tempfile.NamedTemporaryFile('w', delete=False, suffix='.md') as fh: fh.write(body); bf = fh.name
    out = subprocess.run([sys.executable, os.path.join(HERE, 'new_note.py'), inbox, 'r', bf], capture_output=True, text=True)
    os.unlink(bf)
    if out.returncode: sys.stderr.write(out.stderr); return out.returncode
    note = out.stdout.strip().splitlines()[-1]
    with open(ledger(d), 'a') as fh:
        for i in new: fh.write(json.dumps({'id': i, 'time': hhmm, 'note': note}) + '\n')
    print(note); return 0
def check(d, ids):
    if refuse_non_uuid(ids): return 2
    have = {r['id'] for r in rows(d)}
    miss = [i for i in ids if i not in have]
    for i in miss: print('UNSHARED', i)
    return 1 if miss else 0
def selftest():
    global HERE
    import shutil
    t = tempfile.mkdtemp(dir=os.path.expanduser('~/workspace/scratch')); ib = os.path.join(t, 'inbox'); os.makedirs(ib)
    shutil.copy(os.path.join(HERE, 'new_note.py'), t)
    old = HERE; HERE = t
    w = os.path.join(t, 'w'); open(w, 'w').write('design together'); g = os.path.join(t, 'g'); open(g, 'w').write('agree')
    ok = []
    md = lambda: len([f for f in os.listdir(ib) if f.endswith('.md')])  # new_note now keeps an _alloc dir in the inbox; count notes only
    u1, u2 = '11111111-1111-4111-8111-111111111111', '22222222-2222-4222-8222-222222222222'
    ok.append(share(t, ib, u1, '00:19', 'design together', 'agree') == 0)
    ok.append(md() == 1)
    ok.append(share(t, ib, u1, '00:19', 'x', 'y') == 0 and md() == 1)   # idempotent per message
    ok.append(check(t, [u1]) == 0)
    ok.append(check(t, [u1, u2]) == 1)                                                  # planted miss caught
    notes_before, rows_before = md(), len(rows(t))
    ok.append(share(t, ib, 'hadi-0046-alias', '00:19', 'x', 'y') != 0
              and md() == notes_before and len(rows(t)) == rows_before)  # planted: non-uuid share refused, no note, no ledger row
    ok.append(check(t, ['m1']) != 0)                                                     # planted: non-uuid check refused
    ok.append(check(t, [u1, 'm2']) != 0)                                                 # planted: mixed list with non-uuid refused
    u3, u4 = '33333333-3333-4333-8333-333333333333', '44444444-4444-4444-8444-444444444444'
    n0 = md()
    ok.append(share(t, ib, f'{u3},{u4}', '21:41', 'two msgs', 'g') == 0 and md() == n0 + 1)  # planted: two ids, one note
    ok.append(check(t, [u3, u4]) == 0)                                                   # planted: both ids recorded, no false miss
    ok.append(share(t, ib, f'{u3},hadi-x', '21:41', 'x', 'y') != 0)                      # planted: mixed comma list refused
    ok.append('Hadi said, verbatim' in open(os.path.join(ib, sorted(f for f in os.listdir(ib) if f.endswith('.md'))[0])).read())
    HERE = old; shutil.rmtree(t)
    print(f'selftest {sum(ok)}/{len(ok)}', [i for i,v in enumerate(ok) if not v]); return 0 if all(ok) else 1
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--selftest']: sys.exit(selftest())
    if a[:1] == ['share']: sys.exit(share(HERE, os.path.join(HERE, 'inbox_ravi'), a[1], a[2], open(a[3]).read(), open(a[4]).read()))
    if a[:1] == ['check']: sys.exit(check(HERE, a[1:]))
    sys.exit(__doc__)
