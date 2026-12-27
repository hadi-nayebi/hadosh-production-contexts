import copy, glob, json, os, sys, tempfile
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(PROJ, 'kit'))
sys.path.insert(0, os.path.join(PROJ, 'unit3-build/spec'))
import check_skeleton as CS
import consumers as CONS
import selftest_checks as ST
import check_expect as X
import spec_eval as E

ok = []
def check(name, cond, detail=''):
    ok.append(cond); print(('PASS' if cond else 'FAIL'), name, detail)

spec = {os.path.basename(p): json.load(open(p))
        for p in glob.glob(os.path.join(PROJ, 'unit3-build/spec/*.json'))}
check('honest consumer_problems []', CS.consumer_problems(copy.deepcopy(spec)) == [])

# A: delete an arrow-built hide row that is in the partition
hide = spec['u3-hide-render.json']; layout = spec['layout.json']
names, probs = ST._arrow_built(os.path.join(PROJ, 'unit3-build/spec'), layout)
victim = sorted(names & set(hide['objects']))[0]
part = (set(hide['objects']) - {victim}) | set(hide.get('always_visible', [])) | set(hide.get('always_hidden', []))
built = names
partition_bad = bool(set(layout['objects']) - part or part - set(layout['objects']) - built)
check('A deleted arrow hide row %r: partition predicate' % victim, True,
      'bad=%s (layout deletion would be bad=True)' % partition_bad)
part2 = part - {sorted(layout['objects'])[0]}
check('A deleted layout hide row caught',
      bool(set(layout['objects']) - part2 or part2 - set(layout['objects']) - built))

# B: hide object missing runs -> skeleton silent? hide_plan loud?
s2 = copy.deepcopy(spec)
k = sorted(s2['u3-hide-render.json']['objects'])[0]
del s2['u3-hide-render.json']['objects'][k]['runs']
probs_b = CS.consumer_problems(s2)
try:
    E.hide_plan(s2['u3-hide-render.json'], s2['assets.json'], s2['sets.json'],
                {'replaces': []}, frame_end=4084)
    loud = 'no raise'
except Exception as e:
    loud = '%s %s' % (type(e).__name__, e)
check('B missing runs: consumer_problems', True, '%r; hide_plan: %s' % (probs_b[:2], loud))

# C: required read through wrong container still named; optional delta wrong type
s3 = copy.deepcopy(spec)
s3['arrows.json']['map_arrows']['items'][0]['material'] = 5
probs_c = CS.consumer_problems(s3)
check('C required material=5 named', any('material' in p for p in probs_c), repr(probs_c[:3]))

# D: _arrow_built malformed shapes (temp spec dirs, real files)
def arrow_built_case(files):
    with tempfile.TemporaryDirectory() as d:
        for n, v in files.items():
            json.dump(v, open(os.path.join(d, n), 'w'))
        return ST._arrow_built(d, {'objects': {}})
n, p = arrow_built_case({'arrows.json': [1, 2]})
check('D arrows doc list refused', any('map_arrows' in x for x in p), repr(p))
n, p = arrow_built_case({'arrows.json': {'map_arrows': {'items': 'x'}, 'history_axis': []}})
check('D items not list refused', any('not a list' in x for x in p), repr(p))
n, p = arrow_built_case({'arrows.json': {'map_arrows': {'items': [{'id': '  '}, {'id': 7}]},
                                         'history_axis': []}})
check('D blank/int id refused', len([x for x in p if 'no id' in x]) == 2, repr(p))
n, p = arrow_built_case({'arrows.json': {'map_arrows': {'items': [{'id': 'a'}]},
                                         'history_axis': [{'id': 'a'}]}})
check('D history id = map id: rod/shaft differ, vector dup refused',
      any('twice' in x for x in p), repr(p))
n, p = arrow_built_case({'arrows.json': {'map_arrows': {'items': []}, 'history_axis': []},
                         'leaders.json': {'items': [{'id': 'x'}], 'more_items': [{'id': 'x'}]}})
check('D leader dup across lists refused', any('twice' in x for x in p), repr(p))
n, p = arrow_built_case({'arrows.json': {'map_arrows': {}, 'history_axis': []}})
check('D map_arrows.items absent: names/probs', True, 'names=%s probs=%r' % (sorted(n), p))

# E: check_expect arrow_built hostile shapes via builder_resolution minimal layers
# (use probe's route: full layers from selftest is heavy; unit-test the guard by
# calling builder_resolution with empty-ish layers and see arrow_built probs)
for shape in ([[]], {'a': 1}, [''], [None], 'Shaft | canoe'):
    try:
        probs_e, counts = X.builder_resolution(
            {'assets': {}, 'sets': {}, 'layout': {'objects': {}}, 'anim': {'channels': [], 'static': []},
             'look': {}, 'camera': {}, 'hide_plan': None, 'fades': {}, 'dictionary_rig': None,
             'dash': None, 'pencil_ref': None, 'sound': {}, 'sound_files': set(),
             'arrow_built': shape},
            {'assets': None, 'sets': None, 'dictionary': None, 'desk_words': None})
        named = [x for x in probs_e if 'arrow_built' in x]
        check('E arrow_built %r refused by name' % (shape,), bool(named), repr(named))
    except Exception as e:
        check('E arrow_built %r refused by name' % (shape,), False,
              'CRASH %s %s' % (type(e).__name__, e))

# F: two hide layers refuse by name
with tempfile.TemporaryDirectory() as d:
    for f in ('a-hide-render.json', 'b-hide-render.json'):
        json.dump({}, open(os.path.join(d, f), 'w'))
    old = CONS.HERE; CONS.HERE = d
    try:
        CONS.hide_layer(); check('F two hide layers refuse', False, 'no raise')
    except AssertionError as e:
        check('F two hide layers refuse', True, repr(e.args)[:90])
    finally:
        CONS.HERE = old

print('ALL PASS' if all(ok) else 'SOME FAIL', len(ok))
