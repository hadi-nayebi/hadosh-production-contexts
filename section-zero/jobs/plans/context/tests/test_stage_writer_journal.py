"""Planted test FIX-STAGEWRITER-JOURNAL (2026-12-20): VM restarts killed the writer mid-cycle
after take_all() emptied the queue; both queued entries were lost (spools survived). take_all()
now journals taken entries durably before truncating the queue, and recover_journal() re-queues
them exactly once - never duplicating a put_back entry, never re-landing a landed batch.
Run: STAGE_HID=$(mktemp -d) python3 tests/test_stage_writer_journal.py"""
import os, sys, json, tempfile
os.environ.setdefault('STAGE_HID', tempfile.mkdtemp())
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import stage_writer as w
HID = os.environ['STAGE_HID']; os.makedirs(HID, exist_ok=True)
Q, J = os.path.join(HID, 'STAGE_QUEUE.jsonl'), os.path.join(HID, 'STAGE_JOURNAL.jsonl')
def E(i, files): return {'id': i, 'job_id': i, 'msg': 'm', 'files': [{'rel': r, 'sha': s, 'base': None} for r, s in files]}
def queue(): return [json.loads(l) for l in open(Q) if l.strip()] if os.path.exists(Q) else []
def write_queue(es): open(Q, 'w').write(''.join(json.dumps(e) + '\n' for e in es))

# 1. kill mid-cycle after take_all: both entries recovered exactly once, journal gone
a, b = E('A', [('x/a.png', 'sa')]), E('B', [('x/b.json', 'sb')])
write_queue([a, b])
taken = w.take_all()
assert [e['id'] for e in taken] == ['A', 'B'] and queue() == [] and os.path.exists(J)
# (process killed here: no put_back, no journal_clear)
rec = w.recover_journal(rem={})
assert [e['id'] for e in rec] == ['A', 'B'] and [e['id'] for e in queue()] == ['A', 'B'] and not os.path.exists(J)
assert w.recover_journal(rem={}) == [] and [e['id'] for e in queue()] == ['A', 'B']   # second recovery: no dup

# 2. landed batch in journal (kill after landing, before journal_clear): dropped, never re-landed
c = E('C', [('x/c.png', 'sc'), ('x/c.json', 'tc')])
write_queue([c]); w.take_all()
assert w.recover_journal(rem={'x/c.png': 'sc', 'x/c.json': 'tc'}) == [] and queue() == [] and not os.path.exists(J)

# 3. partly landed (budget parts): whole entry re-queued, landed files skipped later by plan()
write_queue([c]); w.take_all()
rec = w.recover_journal(rem={'x/c.png': 'sc'})
assert [e['id'] for e in rec] == ['C'] and [e['id'] for e in queue()] == ['C']

# 4. put_back ran, kill before journal_clear: dedupe by id, still exactly one copy
d = E('D', [('x/d.png', 'sd')])
write_queue([d]); taken = w.take_all(); w.put_back(taken)
assert w.recover_journal(rem={}) == [] and [e['id'] for e in queue()] == ['D'] and not os.path.exists(J)

# 5. recovered entries go to the FRONT (ahead of anything enqueued after the take)
e1, e2 = E('E1', [('x/e1.png', 's1')]), E('E2', [('x/e2.png', 's2')])
write_queue([e1]); w.take_all(); write_queue([e2])
w.recover_journal(rem={})
assert [e['id'] for e in queue()] == ['E1', 'E2']

# 6. queued_heads sees journaled entries (base guard while writer is dead mid-cycle)
f = E('F', [('system/scenes/section-zero/b001.json', 'sf')])
write_queue([f]); w.take_all()
assert w.queued_heads()['system/scenes/section-zero/b001.json'][0] == 'sf'
w.recover_journal(rem={})

# 7. recovery failure must not lose the old journal: take_all unions, never overwrites
g, h = E('G', [('x/g.png', 'sg')]), E('H', [('x/h.png', 'sh')])
write_queue([g]); w.take_all()          # journal = [G], queue empty (kill, recovery failed)
write_queue([h]); w.take_all()          # journal must become [G, H], not [H]
assert [e['id'] for e in w.journal_entries()] == ['G', 'H']
w.recover_journal(rem={})
assert [e['id'] for e in queue()] == ['G', 'H']

print('PASS test_stage_writer_journal')
