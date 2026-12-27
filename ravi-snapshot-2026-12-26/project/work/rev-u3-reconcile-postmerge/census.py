"""Reviewer census+plants for REV-U3-RECONCILE-POSTMERGE. Read-only on live
files; plants run the real script on temp copies (copyfile, never hardlink)."""
import json, os, re, shutil, subprocess, sys, tempfile
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
U3 = os.path.join(PROJ, 'unit3-build')
SCRIPT = os.path.join(U3, 'proof', 'spec_fill_reconcile.py')

def run(unitdir=None):
    cmd = [sys.executable, SCRIPT] + ([unitdir] if unitdir else [])
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=PROJ)
    return r.returncode, (r.stdout + r.stderr).strip()

rc, out = run()
print('live rc', rc); print(out)
rc2, out2 = run()
print('rerun identical', (rc, out) == (rc2, out2))

# independent census of the claimed enumerations
fmap = json.load(open(os.path.join(U3, 'spec-fill-map.json')))
paths = [r['path'] for r in fmap['rows']]
print('markers', len(paths), 'unique', len(set(paths)))
print('marker files', sorted({p.split('.json')[0] + '.json' for p in paths}))
merge = json.load(open(os.path.join(U3, 'proof', 'spec-merge.json')))
cam = merge['camera']
print('merge sections', sorted(merge))
syn = [k for s in merge.values() if isinstance(s, dict) for k in s
       if re.search(r'drop|copied|descriptive', k, re.I)]
print('drop/copied synonym keys', sorted(syn))
claimed = {'dropped_descriptive', 'copied'}
print('synonym count_outside claimed', len([k for k in syn if k not in claimed]))
rig = json.load(open(os.path.join(U3, 'spec', 'camera.json')))['rig']
print('dropped', cam['dropped_descriptive'], 'present in rig',
      [k for k in cam['dropped_descriptive'] if k in rig])
print('copied', len(cam['copied']), 'missing from rig',
      [k for k in cam['copied'] if k not in rig],
      'todo-valued', [k for k in cam['copied']
                      if isinstance(rig.get(k), str) and 'TODO' in rig[k]])
print('rig keys undeclared', sorted(set(rig) - set(cam['copied'])))
tsv = [l.split('\t')[0] for l in open(os.path.join(U3, 'spec', 'TODO-FILL.tsv')) if l.strip()]
print('tsv rows', len(tsv), tsv)

def plant(name, mutate):
    with tempfile.TemporaryDirectory() as td:
        dst = os.path.join(td, 'unit3-build')
        os.makedirs(os.path.join(dst, 'proof'))
        shutil.copytree(os.path.join(U3, 'spec'), os.path.join(dst, 'spec'))
        shutil.copyfile(os.path.join(U3, 'spec-fill-map.json'),
                        os.path.join(dst, 'spec-fill-map.json'))
        shutil.copyfile(os.path.join(U3, 'proof', 'spec-merge.json'),
                        os.path.join(dst, 'proof', 'spec-merge.json'))
        mutate(dst)
        rc, out = run(dst)
        print('plant %-34s rc %d %s' % (name, rc, out.split('\n')[-1][:110]))
        return rc

def edit_json(path, fn):
    d = json.load(open(path)); fn(d); json.dump(d, open(path, 'w'))

# unseen spelling: hyphenated declaration key must refuse by name
plant('dropped-descriptive hyphen', lambda d: edit_json(
    os.path.join(d, 'proof', 'spec-merge.json'),
    lambda m: m['camera'].__setitem__('dropped-descriptive',
                                      m['camera'].pop('dropped_descriptive'))))
plant('Dropped_Descriptive case', lambda d: edit_json(
    os.path.join(d, 'proof', 'spec-merge.json'),
    lambda m: m['camera'].__setitem__('Dropped_Descriptive',
                                      m['camera'].pop('dropped_descriptive'))))
plant('copied non-string member', lambda d: edit_json(
    os.path.join(d, 'proof', 'spec-merge.json'),
    lambda m: m['camera']['copied'].append(7)))
plant('copied duplicate key', lambda d: edit_json(
    os.path.join(d, 'proof', 'spec-merge.json'),
    lambda m: m['camera']['copied'].append(m['camera']['copied'][0])))
plant('successor TODO-valued', lambda d: edit_json(
    os.path.join(d, 'spec', 'camera.json'),
    lambda c: c['rig'].__setitem__('dolly_keys', 'TODO_DUMP unfilled')))
plant('rig not an object', lambda d: edit_json(
    os.path.join(d, 'spec', 'camera.json'),
    lambda c: c.__setitem__('rig', [])))
plant('dropped prefix sibling marker', lambda d: edit_json(
    os.path.join(d, 'spec-fill-map.json'),
    lambda f: f['rows'].append({'path': 'camera.json.rig.movesXYZ.frames'})))
def leading_space_todo(d):
    edit_json(os.path.join(d, 'spec', 'arrows.json'),
              lambda a: a.__setitem__('overlap_episodes', ' TODO_DUMP x'))
    p = os.path.join(d, 'spec', 'TODO-FILL.tsv')
    rows = [l for l in open(p) if not l.startswith('arrows.json.overlap_episodes')]
    open(p, 'w').writelines(rows)
plant('leading-space TODO value', leading_space_todo)
