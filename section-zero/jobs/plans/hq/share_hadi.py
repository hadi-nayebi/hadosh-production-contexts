#!/usr/bin/env python3
"""Share every Hadi main-chat message about the shared system with Noema, the same turn
(Hadi 2026-12-16 00:21: "never keep Noema in dark… put them in your mailbox notes as a habit").
  share_hadi.py share <hadi_msg_id> <HH:MM> <hadi_words_file> <ravi_gist_file>  -> creates an r-note via new_note.py, logs it
  share_hadi.py check <hadi_msg_id> [...]  -> exit 1 + lists ids with no share yet (sprint safety net)
  share_hadi.py --selftest
Ledger: hq/HADI_SHARED.jsonl (one row per Hadi message: id, time, note). Same id twice = no second note (exit 0, prints the first)."""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
def ledger(d): return os.path.join(d, 'HADI_SHARED.jsonl')
def rows(d):
    p = ledger(d)
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []
def share(d, inbox, mid, hhmm, words, gist):
    for r in rows(d):
        if r['id'] == mid: print(r['note']); return 0
    body = (f"# r-NEXT — Hadi {hhmm} (main chat, shared same turn): {words.strip().splitlines()[0][:90]}\n\n"
            f"Hadi said, verbatim ({hhmm} EST, msg {mid}):\n> " + words.strip().replace('\n', '\n> ') +
            f"\n\nRavi's first thinking / what I'm doing:\n{gist.strip()}\n\n"
            "Your view? If it touches the shared system, it gets a row in plans/plan/DESIGN_LOG.md and isn't settled until your view is in.\n")
    with tempfile.NamedTemporaryFile('w', delete=False, suffix='.md') as fh: fh.write(body); bf = fh.name
    out = subprocess.run([sys.executable, os.path.join(HERE, 'new_note.py'), inbox, 'r', bf], capture_output=True, text=True)
    os.unlink(bf)
    if out.returncode: sys.stderr.write(out.stderr); return out.returncode
    note = out.stdout.strip().splitlines()[-1]
    with open(ledger(d), 'a') as fh: fh.write(json.dumps({'id': mid, 'time': hhmm, 'note': note}) + '\n')
    print(note); return 0
def check(d, ids):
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
    ok.append(share(t, ib, 'm1', '00:19', 'design together', 'agree') == 0)
    ok.append(len(os.listdir(ib)) == 1)
    ok.append(share(t, ib, 'm1', '00:19', 'x', 'y') == 0 and len(os.listdir(ib)) == 1)   # idempotent per message
    ok.append(check(t, ['m1']) == 0)
    ok.append(check(t, ['m1', 'm2']) == 1)                                              # planted miss caught
    ok.append('Hadi said, verbatim' in open(os.path.join(ib, os.listdir(ib)[0])).read())
    HERE = old; shutil.rmtree(t)
    print(f'selftest {sum(ok)}/{len(ok)}'); return 0 if all(ok) else 1
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--selftest']: sys.exit(selftest())
    if a[:1] == ['share']: sys.exit(share(HERE, os.path.join(HERE, 'inbox_ravi'), a[1], a[2], open(a[3]).read(), open(a[4]).read()))
    if a[:1] == ['check']: sys.exit(check(HERE, a[1:]))
    sys.exit(__doc__)
