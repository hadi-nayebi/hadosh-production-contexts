"""Reviewer census + unseen-shape plants for REV-U3-OVERLAP-EPISODES-OWNER.

1. Register census: every live job id against kit OWNER_ID regex
   (claimed owner-id spelling set) -> count_outside.
2. Spec census: every string in unit3-build/spec/*.json containing 'TODO'
   (the kit's own marker test, TODO in x) vs builder census startswith
   TODO_DUMP; named difference.
3. Plants through arrow_layer.episode_problems / todo_owners (live paths):
   shapes the builder's probe does not contain.
"""
import json, os, re, sys, tempfile

PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0, os.path.join(PROJ, 'kit'))
import arrow_layer as AL  # noqa: E402

# 1. claimed owner-id spelling set vs live register ids
jobs = json.load(open(os.path.join(OPS, 'jobs.json')))['jobs']
outside = [j['id'] for j in jobs if not AL.OWNER_ID.match(j['id'])]
print('register_ids %d' % len(jobs))
print('count_outside %d' % len(outside))
print('outside_ids %s' % ','.join(sorted(outside)[:20]))

# 2. spec TODO strings: kit substring test vs builder startswith census
SPEC = os.path.join(PROJ, 'unit3-build', 'spec')
def strings(o, path, fn):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from strings(v, path + '.' + k, fn)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from strings(v, '%s[%d]' % (path, i), fn)
    elif isinstance(o, str):
        yield fn + path, o

contains, startswith = [], []
for fn in sorted(os.listdir(SPEC)):
    if not fn.endswith('.json'):
        continue
    for p, v in strings(json.load(open(os.path.join(SPEC, fn))), '', fn):
        if 'TODO' in v:
            contains.append((p, v[:60]))
        if v.startswith('TODO_DUMP'):
            startswith.append(p)
print('spec_todo_contains %d' % len(contains))
print('spec_todo_dump_startswith %d' % len(startswith))
for p, v in contains:
    if p not in startswith:
        print('contains_not_startswith %s :: %s' % (p, v))

# 3. unseen-shape plants through the live refusal paths
def plant(name, fn):
    try:
        fn()
        msg = 'NOT REFUSED'
    except Exception as e:  # noqa: BLE001
        msg = '%s: %s' % (type(e).__name__, e)
    print('PLANT %s :: %s' % (name, msg[:200]))

plant('owner trailing period', lambda: AL.episode_problems('TODO_DUMP:decide; owner LOCK-U3.', []))
plant('owner underscore id', lambda: AL.episode_problems('TODO_DUMP:decide; owner LOCK_U3', []))
plant('owner joined no hyphen', lambda: AL.episode_problems('TODO_DUMP:decide; owner LOCKU3', []))
plant('two owner declarations', lambda: AL.episode_problems(
    'TODO_DUMP:decide; owner LOCK-U3 owner U4-GEN-INPUTS', []))
plant('marker vs manifest conflict', lambda: AL.episode_problems(
    'TODO_DUMP:decide; owner U4-GEN-INPUTS', [], {'arrows.overlap_episodes': 'LOCK-U3'}))
plant('ancestor manifest owner', lambda: AL.episode_problems(
    'TODO_DUMP:decide', [], {'arrows': 'LOCK-U3'}))
plant('owner word in prose', lambda: AL.episode_problems(
    'TODO_DUMP:the owner decides later', []))

def manifest(text):
    d = tempfile.mkdtemp(prefix='rev-overlap-')
    open(os.path.join(d, 'TODO-FILL.tsv'), 'w').write(text)
    return AL.todo_owners(d)

plant('manifest four columns', lambda: manifest('arrows.json.overlap_episodes\tsrc\tLOCK-U3\textra\n'))
plant('manifest empty owner column', lambda: manifest('arrows.json.overlap_episodes\tsrc\t\n'))
plant('manifest owner spaces', lambda: (_ for _ in ()).throw(
    Exception('owners=%r' % manifest('arrows.json.overlap_episodes\tsrc\t LOCK-U3 \n'))))
plant('manifest duplicate same owner', lambda: (_ for _ in ()).throw(
    Exception('owners=%r' % manifest(
        'arrows.json.overlap_episodes\tsrc\tLOCK-U3\narrows.json.overlap_episodes\tsrc\tLOCK-U3\n'))))
plant('manifest missing file', lambda: (_ for _ in ()).throw(
    Exception('owners=%r' % AL.todo_owners(tempfile.mkdtemp(prefix='rev-overlap-')))))
print('CENSUS DONE')
