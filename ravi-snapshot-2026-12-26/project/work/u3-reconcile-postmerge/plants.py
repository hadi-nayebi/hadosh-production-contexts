"""Known-bad plants for spec_fill_reconcile.py on temp copies of unit3-build
(spec + fill map + merge proof only). Each plant must fail by name; the
pre-merge shape (moves/keys present, no merge proof) must pass."""
import json, os, shutil, subprocess, sys, tempfile
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(PROJ, 'unit3-build')
SCRIPT = os.path.join(SRC, 'proof', 'spec_fill_reconcile.py')

def make():
    root = tempfile.mkdtemp(prefix='reconcile-plant-')
    shutil.copytree(os.path.join(SRC, 'spec'), os.path.join(root, 'spec'))
    shutil.copy(os.path.join(SRC, 'spec-fill-map.json'), root)
    os.makedirs(os.path.join(root, 'proof'))
    shutil.copy(os.path.join(SRC, 'proof', 'spec-merge.json'),
                os.path.join(root, 'proof', 'spec-merge.json'))
    return root

def edit(root, rel, fn):
    p = os.path.join(root, rel)
    d = json.load(open(p)); fn(d); json.dump(d, open(p, 'w'))

def run(root):
    r = subprocess.run([sys.executable, SCRIPT, root], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()

cases = []
def case(name, mutate, want_rc, want_text):
    root = make()
    try:
        mutate(root)
        rc, last = run(root)
        ok = rc == want_rc and want_text in last
        cases.append(ok)
        print('%-28s rc %d %s' % (name, rc, 'PASS' if ok else 'FAIL want rc %d %r got %r' % (want_rc, want_text, last)))
    finally:
        shutil.rmtree(root)

case('live shape', lambda r: None, 0, 'bad []')
case('successor missing', lambda r: edit(r, 'spec/camera.json', lambda d: d['rig'].pop('dolly_keys')),
     1, 'copied successor keys missing')
case('dropped key present', lambda r: edit(r, 'spec/camera.json',
     lambda d: d['rig'].update(moves=[{'frames': [1, 2]}, {'frames': [3, 4]}], keys=[1])),
     1, 'declared dropped at merge but present')
case('merge proof removed', lambda r: os.remove(os.path.join(r, 'proof', 'spec-merge.json')),
     1, "KeyError('moves')")
case('dropped wrong type', lambda r: edit(r, 'proof/spec-merge.json',
     lambda d: d['camera'].update(dropped_descriptive='moves')), 1, 'not a list of key strings')
case('dropped/copied overlap', lambda r: edit(r, 'proof/spec-merge.json',
     lambda d: d['camera']['copied'].append('moves')), 1, 'overlap or repeat')
case('extra TSV row', lambda r: open(os.path.join(r, 'spec', 'TODO-FILL.tsv'), 'a').write('bogus.json.x\tnote\n'),
     1, 'rows not owned markers')
case('owned row deleted', lambda r: open(os.path.join(r, 'spec', 'TODO-FILL.tsv'), 'w').write(
     ''.join(l for l in open(os.path.join(r, 'spec', 'TODO-FILL.tsv')) if 'overlap' not in l)),
     1, 'owned TODO not in TODO-FILL.tsv')
case('duplicate marker', lambda r: edit(r, 'spec-fill-map.json',
     lambda d: d['rows'].append(dict(d['rows'][0]))), 1, 'duplicate marker paths')
case('rows missing', lambda r: edit(r, 'spec-fill-map.json', lambda d: d.pop('rows')),
     1, 'rows missing')
def pre_merge(r):
    os.remove(os.path.join(r, 'proof', 'spec-merge.json'))
    edit(r, 'spec/camera.json', lambda d: d['rig'].update(
        moves=[{'frames': [1, 2]}, {'frames': [3, 4]}], keys=[1]))
case('pre-merge shape', pre_merge, 0, 'dropped 0 bad []')
print('plants %d pass %d fail %d' % (len(cases), sum(cases), len(cases) - sum(cases)))
sys.exit(0 if all(cases) else 1)
