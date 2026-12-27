import json, os, shutil, sys, tempfile
sys.path.insert(0, 'kit')
import selftest_checks as ST

fails = []
def ok(name, cond, ev=''):
    print(('PASS' if cond else 'FAIL'), name, ev)
    if not cond: fails.append(name)

# live census: every chunk copy + U1/U2 clean; merged names exactly the owned overlap TODO
for d in ['unit3-build/spec-chunk-0001-0842','unit3-build/spec-chunk-0843-1302',
          'unit3-build/spec-chunk-1303-2188','unit3-build/spec-chunk-2189-2948',
          'unit3-build/spec-chunk-2949-3461','unit3-build/spec-chunk-3462-4084',
          'unit1-build/spec','unit2-build/spec']:
    p = ST.placeholder_todo_problems(d)
    ok('live clean %s' % d, p == [], p)
p = ST.placeholder_todo_problems('unit3-build/spec')
ok('live merged names only overlap TODO', len(p) == 1 and 'arrows.json.overlap_episodes' in p[0], p)

root = tempfile.mkdtemp(prefix='kb-full-', dir='work')
try:
    # full copy of the real C1 chunk copy + adjacent fills, TODO planted in sets.json
    d = os.path.join(root, 'spec-chunk-0001-0842')
    shutil.copytree('unit3-build/spec-chunk-0001-0842', d)
    for f in os.listdir('unit3-build'):
        if f.startswith('spec-') and f.endswith('-fill.json'):
            shutil.copy(os.path.join('unit3-build', f), os.path.join(root, f))
    ok('full chunk copy + fills clean before plant', ST.placeholder_todo_problems(d) == [])
    sets = json.load(open(os.path.join(d, 'sets.json'))); sets['planted'] = 'TODO_DUMP:unfilled'
    json.dump(sets, open(os.path.join(d, 'sets.json'), 'w'))
    p = ST.placeholder_todo_problems(d)
    ok('planted TODO in in-range chunk file named', any('sets.json.planted' in x for x in p), p)
    del sets['planted']; json.dump(sets, open(os.path.join(d, 'sets.json'), 'w'))
    # adjacent fill plant
    fill = json.load(open(os.path.join(root, 'spec-hub-fill.json')))
    fill['hub'] = dict(fill['hub'], point='TODO_DUMP:unfilled')
    json.dump(fill, open(os.path.join(root, 'spec-hub-fill.json'), 'w'))
    p = ST.placeholder_todo_problems(d)
    ok('planted TODO in adjacent fill named', any('spec-hub-fill.json.hub.point' in x for x in p), p)
    # prose TODO in fill note is not an unfilled value (live hub-fill shape)
    fill['hub'] = dict(fill['hub'], point=[0, 0, 0])
    fill['consumers'] = {'x': 'BOUND shaft; TODO_DUMP refused'}
    json.dump(fill, open(os.path.join(root, 'spec-hub-fill.json'), 'w'))
    ok('fill prose TODO not flagged', ST.placeholder_todo_problems(d) == [])
    # '_' note key in spec file skipped; POST_BUILD row exempt; NOT_SPEC/SCOPE excluded
    idx = json.load(open(os.path.join(d, 'INDEX.json'))); idx['_note'] = 'TODO rows owned'
    json.dump(idx, open(os.path.join(d, 'INDEX.json'), 'w'))
    ok('underscore note + POST_BUILD + SCOPE TODOs not flagged',
       ST.placeholder_todo_problems(d) == [], ST.placeholder_todo_problems(d))
    # malformed JSON fails closed by name
    open(os.path.join(d, 'sets.json'), 'w').write('{not json')
    p = ST.placeholder_todo_problems(d)
    ok('malformed spec JSON named', any('sets.json unreadable' in x for x in p), p)
    json.dump(sets, open(os.path.join(d, 'sets.json'), 'w'))
    open(os.path.join(root, 'spec-hub-fill.json'), 'w').write('[1,')
    p = ST.placeholder_todo_problems(d)
    ok('malformed fill JSON named', any('spec-hub-fill.json unreadable' in x for x in p), p)
finally:
    shutil.rmtree(root, ignore_errors=True)
ok('missing dir named', ST.placeholder_todo_problems('work/no-such-spec-dir-xyz') != [])
ok('neg helper spec caught', ST._todo_planted('spec')[0] is False)
ok('neg helper fill caught', ST._todo_planted('fill')[0] is False)
print('HOSTILE', 'ALL PASS' if not fails else 'FAIL %s' % fails)
sys.exit(1 if fails else 0)
