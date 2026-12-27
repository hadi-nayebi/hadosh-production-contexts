"""Reviewer probes REV-KIT-SETS-OPTIONAL-2: shapes beyond builder probe.py.
Census of consumers: grep sets.library in kit/*.py -> build_unit.set_library,
preflight _probe_L1, check_expect builder_resolution, dryrun seed.
Each case: both consumers must name it (or accept, where declared-absent)."""
import copy, json, os, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import preflight_build as P, check_expect as X
fails = []
def check(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + name, '' if cond else detail)
    if not cond: fails.append(name)
u5 = json.load(open(os.path.join(ROOT, 'unit5-build/spec/sets.json')))
def both(s):
    p = P._probe_L1({'sets': copy.deepcopy(s), 'layout': {'objects': {}}})
    probs, _ = X.builder_resolution({'sets': copy.deepcopy(s)}, {})
    return p, [x for x in probs if 'sets' in x]
def mut(fn):
    s = copy.deepcopy(u5); fn(s); return s
# accepted: null+reason+rigged declared (dictionary built, no set) -- no sets problem
s = mut(lambda s: s['groups'].__setitem__('rigged_assets', {'dictionary': {'collection': 'C', 'members': []}}))
p, b = both(s)
check('null+reason+rigged: preflight no sets.library problem',
      not [x for x in p if 'sets.library' in x], p)
check('null+reason+rigged: builder_resolution no sets_collection problem',
      not [x for x in b if 'sets_collection' in x], b)
# refused by name in BOTH consumers: unseen shapes builder probe lacks
cases = [
 ('library []', mut(lambda s: s.__setitem__('library', [])), 'must be an object'),
 ('library {}', mut(lambda s: s.__setitem__('library', {})), 'sets.library'),
 ('library "x"', mut(lambda s: s.__setitem__('library', 'x')), 'must be an object'),
 ('library 0', mut(lambda s: s.__setitem__('library', 0)), 'must be an object'),
 ('library 123', mut(lambda s: s.__setitem__('library', 123)), 'must be an object'),
 ('reason 123 (unseen)', mut(lambda s: s.__setitem__('library_reason', 123)), 'library_reason is missing'),
 ('reason [] (unseen)', mut(lambda s: s.__setitem__('library_reason', [])), 'library_reason is missing'),
 ('groups missing', mut(lambda s: s.pop('groups')), 'sets.groups'),
 ('groups []', mut(lambda s: s.__setitem__('groups', [])), 'sets.groups'),
 ('null+movers list (unseen)', mut(lambda s: s['groups'].__setitem__('rigid_movers', ['g'])), 'rigid_movers'),
]
for name, s, needle in cases:
    try:
        p, b = both(s)
    except Exception as e:
        check(name + ' named, no crash', False, '%s: %s' % (type(e).__name__, e)); continue
    check('preflight refuses ' + name, any(needle in x for x in p), p)
    check('builder_resolution refuses ' + name, any(needle in x for x in b), b)
# composition static_set under no-set: layout object claiming static_set
# must not resolve against the empty sets census (named, count 0)
layers = {'sets': copy.deepcopy(u5),
          'layout': {'objects': {'Ghost | bench': {'group': 'static_set'}}}}
probs, _ = X.builder_resolution(layers, {})
hit = [x for x in probs if 'Ghost | bench' in x]
check('static_set under no-set named unresolved', bool(hit), probs)
# census: live sets.json shapes units 1-5
shapes = {}
for u in (1, 2, 3, 4, 5):
    d = os.path.join(ROOT, 'unit%d-build/spec/sets.json' % u)
    if os.path.exists(d):
        lib = json.load(open(d)).get('library', 'MISSING')
        shapes[u] = type(lib).__name__ if lib is not None else 'null'
print('live sets.library shapes', shapes)
check('census: U1-4 object, U5 null', shapes == {1:'dict',2:'dict',3:'dict',4:'dict',5:'null'}, shapes)
print('FAILS', fails); sys.exit(1 if fails else 0)
