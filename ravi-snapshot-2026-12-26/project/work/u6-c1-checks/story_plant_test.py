"""Plant tests for work/u6-gen-c1/story_check.py (U6-STORY-CHECK-FIX).
Run from PROJ: python3 work/u6-c1-checks/story_plant_test.py"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run(entries):
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as fh:
        json.dump({'entries': entries}, fh)
        path = fh.name
    try:
        r = subprocess.run([sys.executable, 'work/u6-gen-c1/story_check.py',
                            '--diff', path], cwd=ROOT, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr
    finally:
        os.unlink(path)


def entry(obj, kind, span):
    return {'object': obj, 'channel': 'presence', 'span_gen': span,
            'kind': kind, 'reason': 'plant'}


fails = []


def ok(name, cond, detail=''):
    print(('PASS' if cond else 'FAIL'), name, '' if cond else detail)
    if not cond:
        fails.append(name)


# a removed object that IS drawn in C1 must FAIL by name, every kind spelling
for kind in ('removed_v6/must_not_draw_gen', 'removed_v6', 'must_not_draw_gen'):
    rc, out = run([entry('Head | canoe', kind, [1, 702])])
    ok(f'removed drawn object FAILs by name ({kind})',
       rc == 1 and 'Head | canoe' in out and 'removed drawn violations' in out, out)
# absent removed object is undrawn: passes
rc, out = run([entry('No such object', 'removed_v6/must_not_draw_gen', [1, 702])])
ok('removed absent object passes', rc == 0 and 'STORY PASS' in out, out)
# drawn object whose removed span lies outside the dump: passes
rc, out = run([entry('Head | canoe', 'removed_v6/must_not_draw_gen', [703, 800])])
ok('removed span outside dump passes', rc == 0 and 'STORY PASS' in out, out)
# unknown kind spelling refused by name, never silently unjudged
rc, out = run([entry('Head | canoe', 'removed', [1, 702])])
ok('unknown kind refused by name', rc == 2 and 'kind not in vocabulary' in out, out)
# malformed span refused by name
rc, out = run([entry('Head | canoe', 'must_not_draw_gen', '1-702')])
ok('malformed span refused by name', rc == 2 and 'malformed' in out, out)

print('ALL PASS' if not fails else 'FAILURES %s' % fails)
sys.exit(1 if fails else 0)
