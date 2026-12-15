#!/usr/bin/env python3
"""PUSHER-API-SNAP-1500 planted selftest (mocked GitHub REST, no network, no git).
Run: python3 context/tests/test_branchsync_api.py  -> prints N/N, exit 0 only if all pass."""
import os, sys, base64, tempfile, hashlib
HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import branchsync as b

def bs(d): return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()

class Mock:
    def __init__(self, blobs=None, trees=None, codes=None):
        self.blobs, self.trees, self.codes, self.calls = blobs or {}, trees or {}, codes or {}, []
    def __call__(self, method, path, body=None):
        self.calls.append(path)
        key = path.rsplit('/', 1)[-1]
        if key in self.codes: return self.codes[key], {'message': 'x'}
        if '/git/blobs/' in path:
            if key not in self.blobs: return 404, {'message': 'Not Found'}
            return 200, {'content': base64.b64encode(self.blobs[key]).decode(), 'encoding': 'base64'}
        if '/git/trees/' in path:
            if key not in self.trees: return 404, {}
            return 200, self.trees[key]
        return 404, {}

def setup():
    d = tempfile.mkdtemp()
    b.L = d + '/plans/'; b.CACHE = d + '/cache/'; b.SNAP = d + '/snap'
    os.makedirs(b.L + 'hq', exist_ok=True)
    return d

def W(rel, data):
    p = b.L + rel; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(data)

P = b.PRE
ok = 0; tot = 0
def check(name, cond):
    global ok, tot
    tot += 1; ok += bool(cond); print(('PASS ' if cond else 'FAIL ') + name)

# 1 good tree accepted: equal local seeds free, cached skipped, changed fetched (1 call)
setup()
same, new, cached = b'same\n', b'remote new\n', b'cached\n'
W('hq/a.md', same); W('hq/b.md', b'local old\n'); b.cache_put(cached)
rem = {P + 'hq/a.md': bs(same), P + 'hq/b.md': bs(new), P + 'hq/c.md': bs(cached)}
m = Mock(blobs={bs(new): new})
n = b.snapshot('H1', rem, api=m)
check('good tree accepted, 1 GET, cache filled, head marked',
      n == 1 and len(m.calls) == 1 and b.cache_has(bs(new)) and b.cache_has(bs(same)) and open(b.SNAP).read() == 'H1')

# 2 missing path refused (404 blob)
setup(); W('hq/b.md', b'local\n')
rem = {P + 'hq/b.md': bs(b'gone\n')}
try: b.snapshot('H2', rem, api=Mock()); r = False
except b.SnapBehind: r = not os.path.exists(b.SNAP)
check('missing remote blob refused, head not marked', r)

# 3 content not matching its sha refused
setup(); W('hq/b.md', b'local\n')
want = bs(b'real\n')
try: b.snapshot('H3', {P + 'hq/b.md': want}, api=Mock(blobs={want: b'forged\n'})); r = False
except b.SnapBehind: r = not b.cache_has(want)
check('mismatched blob content refused, never cached', r)

# 4 over budget: refuse, keep progress, next cycle completes
setup(); blobs = {}
rem = {}
for i in range(5):
    d = b'r%d\n' % i; blobs[bs(d)] = d; rem[P + 'hq/x%d.md' % i] = bs(d)
m = Mock(blobs=blobs)
b.API_BUDGET = 2
try: b.snapshot('H4', rem, api=m); r1 = False
except b.SnapBehind: r1 = len(m.calls) == 2 and not os.path.exists(b.SNAP)
b.API_BUDGET = 3
n = b.snapshot('H4', rem, api=m)
check('over budget refused with progress kept, next cycle completes', r1 and n == 3 and len(m.calls) == 5)
b.API_BUDGET = 30

# 5 moved head: a new head is re-checked, not trusted from the old mark
d6 = b'moved\n'; rem2 = dict(rem); rem2[P + 'hq/y.md'] = bs(d6)
m2 = Mock(blobs={bs(d6): d6})
n = b.snapshot('H5', rem2, api=m2)
check('moved head re-checked, only new blob fetched', n == 1 and len(m2.calls) == 1 and open(b.SNAP).read() == 'H5')

# 6 truncated tree handled (walk)
trees = {
    'ROOT?recursive=1': {'truncated': True, 'tree': []},
    'ROOT': {'truncated': False, 'tree': [{'path': 'section-zero', 'type': 'tree', 'sha': 'SZ'}, {'path': 'README.md', 'type': 'blob', 'sha': 'r'}]},
    'SZ': {'truncated': False, 'tree': [{'path': 'jobs', 'type': 'tree', 'sha': 'JB'}]},
    'JB': {'truncated': False, 'tree': [{'path': 'plans', 'type': 'tree', 'sha': 'PL'}]},
    'PL?recursive=1': {'truncated': True, 'tree': []},
    'PL': {'truncated': False, 'tree': [{'path': 'AGENTS.md', 'type': 'blob', 'sha': 's1'}, {'path': 'hq', 'type': 'tree', 'sha': 'HQ'}]},
    'HQ?recursive=1': {'truncated': False, 'tree': [{'path': 'n.md', 'type': 'blob', 'sha': 's2'}, {'path': 'sub', 'type': 'tree', 'sha': 'S'}, {'path': 'sub/m.md', 'type': 'blob', 'sha': 's3'}]},
}
rm = b.read_tree(Mock(trees=trees), 'ROOT')
check('truncated tree walked to full PRE map', rm == {P + 'AGENTS.md': 's1', P + 'hq/n.md': 's2', P + 'hq/sub/m.md': 's3'})
trees['HQ'] = {'truncated': True, 'tree': []}; trees['HQ?recursive=1'] = {'truncated': True, 'tree': []}
try: b.read_tree(Mock(trees=trees), 'ROOT'); r = False
except b.SnapBehind: r = True
check('unwalkable truncated directory refused', r)

# 7 GitHub 5xx -> tarball fallback only then
setup(); W('hq/b.md', b'l\n'); s7 = bs(b'z\n')
called = []
orig = b.snapshot_tar; b.snapshot_tar = lambda h, r: called.append(h) or 7
n = b.snapshot('H7', {P + 'hq/b.md': s7}, api=Mock(codes={s7: 502}))
b.snapshot_tar = orig
check('5xx falls back to tarball', n == 7 and called == ['H7'] and b.LAST.get('mode') == 'tarball-fallback')

# 8 pusher converts an incomplete pull into a refused cycle (Stop), no retry
import pusher
setup(); W('hq/b.md', b'l\n')
m8 = Mock()
try: pusher.snap_pull(b, 'H8', {P + 'hq/b.md': bs(b'q\n')}, api=m8, sleep=lambda s: None); r = False
except pusher.Stop as e: r = 'REFUSED' in str(e) and len(m8.calls) == 1
check('pusher refuses cycle on incomplete pull, single attempt', r)

print(f'branchsync api selftest {ok}/{tot}')
sys.exit(0 if ok == tot else 1)
