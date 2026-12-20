"""Planted test MACH-STAGEREFRESH (2026-12-20): U3 arrows landed on sz-next 2cbded27a13 from a scratch
root; the writer never touched the local staging tree, so staging kept the pre-arrows b026-030.json
and vb_gate on default staging gave a false G8 FAIL B026-B030. Every landing now refreshes staging
(missing / unchanged-since-base / unchanged-since-old-head copies), keeps other workers' unlanded
edits, and --staging-drift reports and fixes missing/stale copies without GitHub.
Run: python3 tests/test_stage_writer_refresh.py"""
import os, sys, json, tempfile, subprocess
T = tempfile.mkdtemp()
os.environ['STAGE_HID'] = os.path.join(T, 'hid'); os.environ['STAGE_TREE'] = os.path.join(T, 'tree')
os.environ['STAGE_MIRROR'] = os.path.join(T, 'mirror')
os.makedirs(os.environ['STAGE_HID']); os.makedirs(os.environ['STAGE_TREE'])
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import stage_writer as w
TREE = os.environ['STAGE_TREE']
def put(rel, b):
    p = os.path.join(TREE, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b)
def get(rel):
    try: return open(os.path.join(TREE, rel), 'rb').read()
    except FileNotFoundError: return None
G = w.gsha
OLD, NEW, EDIT = b'{"old":1}', b'{"arrows":"blender"}', b'{"someone":"editing"}'

# 1. the 2cbded27a13 case: worker built in scratch, staging holds the old head copy (== base)
put('scenes/b026-030.json', OLD)
put('scenes/b076-080.json', EDIT)                       # another worker's unlanded edit
hl = os.path.join(T, 'pristine.json'); os.link(os.path.join(TREE, 'scenes/b026-030.json'), hl)
by = {'scenes/b026-030.json': (NEW, 'J'), 'assets/u3/a.png': (b'\x89PNG1', 'J'), 'scenes/b076-080.json': (NEW, 'J')}
bases = {'scenes/b026-030.json': {G(OLD)}, 'scenes/b076-080.json': {G(OLD)}}
prev = {'scenes/b026-030.json': G(OLD), 'scenes/b076-080.json': G(OLD)}
wr, kept = w.refresh_staging(by, bases, prev)
assert get('scenes/b026-030.json') == NEW and get('assets/u3/a.png') == b'\x89PNG1'
assert get('scenes/b076-080.json') == EDIT and kept == ['scenes/b076-080.json']      # never clobber local edits
assert open(hl, 'rb').read() == OLD                     # hardlinked pristine copy untouched (new inode)

# 2. control: the old behaviour (no refresh) leaves staging stale -> drift_check flags it as stale
put('scenes/b031-035.json', OLD)
st = {'head': 'h2', 'rem': {'scenes/b031-035.json': G(NEW), 'assets/u3/b.png': G(b'B'), 'scenes/b076-080.json': G(NEW)},
      'hist': {'scenes/b031-035.json': [G(OLD)]}}
r = w.drift_check(st=st)
assert r['stale'] == ['scenes/b031-035.json'] and r['missing'] == ['assets/u3/b.png'] and r['local'] == ['scenes/b076-080.json']
assert r['drift'] == 2

# 3. --fix rewrites missing + stale from the mirror, keeps local edits, skips queued paths
M = os.environ['STAGE_MIRROR']; subprocess.run(['git', 'init', '-q', M], check=True)
for b in (NEW, b'B'):
    subprocess.run(['git', '-C', M, 'hash-object', '-w', '--stdin'], input=b, check=True, capture_output=True)
r = w.drift_check(fix=True, st=st)
assert sorted(r['fixed']) == ['assets/u3/b.png', 'scenes/b031-035.json'] and r['drift'] == 0
assert get('scenes/b031-035.json') == NEW and get('assets/u3/b.png') == b'B' and get('scenes/b076-080.json') == EDIT
# queued path is never touched by --fix
put('scenes/b031-035.json', OLD)
q = os.path.join(os.environ['STAGE_HID'], 'STAGE_QUEUE.jsonl')
open(q, 'w').write(json.dumps({'id': 'Q', 'job_id': 'Q', 'files': [{'rel': 'scenes/b031-035.json', 'sha': 'x', 'base': None}]}) + '\n')
r = w.drift_check(fix=True, st=st)
assert r['fixed'] == [] and get('scenes/b031-035.json') == OLD and r['drift'] == 1

# 4. history: note_history keeps former blobs, bounded
s = {}
for i in range(12): w.note_history(s, 'x', f'b{i}')
assert s['hist']['x'] == [f'b{i}' for i in range(4, 12)]
print('test_stage_writer_refresh PASS')
