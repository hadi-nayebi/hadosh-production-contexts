"""Reviewer own plants for REV-KIT-CHECK-EXPECT-MPI-TRANSPOSE.
Beyond builder probe: every one of 16 mpi positions judged both sides,
tol boundary, extra hostile shapes. Deep copies only; live untouched."""
import copy, json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import check_expect as X, selftest_checks as ST
SPEC = os.path.join(ROOT, 'unit3-build', 'spec')
def load(n): return json.load(open(os.path.join(SPEC, n + '.json')))
assets, layout, anim = load('assets'), load('layout'), load('anim')
S = ST._load(SPEC)
layers, censuses, _ = ST._resolution_layers_censuses(S)
paths = layers['library_paths']
T = 'Shimmer bead | speedboat | rim'
fails = []
def named(ps): return [p for p in ps if repr(T) in p and ('mpi' in p or 'parentinv' in p)]
def check(label, cond):
    print(('PASS ' if cond else 'FAIL ') + label)
    if not cond: fails.append(label)

# every layout position judged: +0.01 anywhere must fail by name
for r in range(4):
    for c in range(4):
        lay = copy.deepcopy(layout)
        lay['objects'][T]['mpi'][r][c] += 0.01
        ps, _ = X.placement_problems(assets, lay, anim, censuses, paths)
        check('layout mpi[%d][%d] +0.01 named' % (r, c), bool(named(ps)))
# every census position judged
for i in range(16):
    cs = copy.deepcopy(censuses)
    for e in cs['assets']['object_parents']:
        if e['name'] == T: e['parentinv'][i] += 0.01
    ps, _ = X.placement_problems(assets, layout, anim, cs, paths)
    check('census parentinv[%d] +0.01 named' % i, bool(named(ps)))
# tol boundary 1e-3: inside passes (no mpi problem), outside fails
for delta, want in ((0.0009, False), (0.0011, True)):
    lay = copy.deepcopy(layout)
    lay['objects'][T]['mpi'][0][3] += delta
    ps, _ = X.placement_problems(assets, lay, anim, censuses, paths)
    check('tol delta %g named=%s' % (delta, want), bool(named(ps)) == want)
# single-object column-major (builder did all 4 at once)
lay = copy.deepcopy(layout)
m = lay['objects'][T]['mpi']
lay['objects'][T]['mpi'] = [[m[c][r] for c in range(4)] for r in range(4)]
ps, _ = X.placement_problems(assets, lay, anim, censuses, paths)
check('single column-major named', bool(named(ps)))
# extra hostile shapes, both sides
shapes = {
 'layout mpi inf': lambda o: o['mpi'][0].__setitem__(0, float('inf')),
 'layout mpi string entry': lambda o: o['mpi'][0].__setitem__(0, '1'),
 'layout mpi dict row': lambda o: o['mpi'].__setitem__(0, {}),
 'layout mpi None': lambda o: o.__setitem__('mpi', None),
 'layout mpi list entry (unhashable)': lambda o: o['mpi'][0].__setitem__(0, []),
 'layout mpi huge negative int': lambda o: o['mpi'][0].__setitem__(0, -(10 ** 400)),
}
for label, mut in shapes.items():
    lay = copy.deepcopy(layout); mut(lay['objects'][T])
    try:
        ps, _ = X.placement_problems(assets, lay, anim, censuses, paths)
        check(label + ' named', bool(named(ps)))
    except Exception as ex:
        check(label + ' named (crashed %r)' % ex, False)
cshapes = {
 'census parentinv huge int': lambda e: e['parentinv'].__setitem__(0, 10 ** 400),
 'census parentinv inf': lambda e: e['parentinv'].__setitem__(0, float('inf')),
 'census parentinv string': lambda e: e['parentinv'].__setitem__(0, 'x'),
 'census parentinv None': lambda e: e.__setitem__('parentinv', None),
 'census parentinv 17 long': lambda e: e['parentinv'].append(0.0),
 'census parentinv dict entry': lambda e: e['parentinv'].__setitem__(0, {}),
}
for label, mut in cshapes.items():
    cs = copy.deepcopy(censuses)
    for e in cs['assets']['object_parents']:
        if e['name'] == T: mut(e)
    try:
        ps, _ = X.placement_problems(assets, layout, anim, cs, paths)
        check(label + ' named', bool(named(ps)))
    except Exception as ex:
        check(label + ' named (crashed %r)' % ex, False)
# _finite_number direct
for v, want in ((10**400, False), (-(10**400), False), (True, False),
                (float('nan'), False), (float('inf'), False), (1, True),
                (1.5, True), ('1', False), (None, False), ([], False)):
    check('_finite_number(%r)=%s' % (type(v).__name__, want),
          X._finite_number(v) == want)
print('PLANTS', 'ALL PASS' if not fails else 'FAIL %s' % fails)
sys.exit(1 if fails else 0)
