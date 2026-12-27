import json, os, shutil, sys, tempfile
sys.path.insert(0, 'kit')
import selftest_checks as ST

fails = []
def ok(name, cond, ev=''):
    print(('PASS' if cond else 'FAIL'), name, ev)
    if not cond: fails.append(name)

root = tempfile.mkdtemp(prefix='rev-todo-', dir='work')
try:
    d = os.path.join(root, 'spec'); os.makedirs(d)
    # empty dir: no builder-read files at all
    p = ST.placeholder_todo_problems(d)
    print('INFO empty spec dir ->', p)
    # top-level list / string JSON with TODO
    json.dump(['ok', 'TODO_DUMP:x'], open(os.path.join(d, 'sets.json'), 'w'))
    p = ST.placeholder_todo_problems(d)
    ok('top-level list TODO named', any('sets.json.[1]' in x for x in p), p)
    json.dump('TODO_DUMP:x', open(os.path.join(d, 'sets.json'), 'w'))
    p = ST.placeholder_todo_problems(d)
    ok('top-level string TODO named', len(p) == 1, p)
    # nested list/dict TODO, lowercase todo (consumer semantics: uppercase only)
    json.dump({'a': [{'b': 'x TODO y'}], 'c': 'todo later'}, open(os.path.join(d, 'sets.json'), 'w'))
    p = ST.placeholder_todo_problems(d)
    ok('nested TODO named, lowercase not (chunk_scope semantics)',
       len(p) == 1 and 'sets.json.a[0].b' in p[0], p)
    # NOT_SPEC + SCOPE excluded even with TODO; POST_BUILD exempt, sibling row not
    json.dump({'x': 'TODO'}, open(os.path.join(d, 'catalogue-allow.json'), 'w'))
    json.dump({'x': 'TODO'}, open(os.path.join(d, 'SCOPE.json'), 'w'))
    json.dump({'proof': {'worst_px': 'TODO', 'other': 'TODO'}},
              open(os.path.join(d, 'camera.json'), 'w'))
    json.dump({'groups': []}, open(os.path.join(d, 'sets.json'), 'w'))
    p = ST.placeholder_todo_problems(d)
    ok('NOT_SPEC/SCOPE excluded, POST_BUILD exempt, sibling named',
       len(p) == 1 and 'camera.json.proof.other' in p[0], p)
    # fill: nested list value starting TODO named; prose and lowercase not
    json.dump({'hub': {'point': ['TODO_DUMP:x']}, 'note': 'see TODO later'},
              open(os.path.join(root, 'spec-hub-fill.json'), 'w'))
    os.remove(os.path.join(d, 'camera.json'))
    p = ST.placeholder_todo_problems(d)
    ok('fill nested TODO value named, prose not',
       len(p) == 1 and 'spec-hub-fill.json.hub.point[0]' in p[0], p)
    # fill with leading-space TODO value
    json.dump({'hub': {'point': '  TODO_DUMP:x'}}, open(os.path.join(root, 'spec-hub-fill.json'), 'w'))
    p = ST.placeholder_todo_problems(d)
    ok('fill leading-space TODO named', len(p) == 1, p)
    # dir path is a file / None / int: named or crash?
    for bad in [os.path.join(d, 'sets.json'), None, 42, ['x']]:
        try:
            p = ST.placeholder_todo_problems(bad)
            print('INFO bad arg', repr(bad), '->', p)
        except Exception as e:
            print('INFO bad arg', repr(bad), '-> raises', type(e).__name__, e)
    # trailing slash + relative path on live chunk copy
    ok('live chunk trailing slash clean',
       ST.placeholder_todo_problems('unit3-build/spec-chunk-0001-0842/') == [])
finally:
    shutil.rmtree(root, ignore_errors=True)
print('PLANTS', 'ALL PASS' if not fails else 'FAIL %s' % fails)
sys.exit(1 if fails else 0)
