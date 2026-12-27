"""KIT-DASH-DRYRUN-IDENTITY self-probe.

1. FakeMatrix.Identity: class + instance call, sizes 2/3/4 pass; hostile sizes
   refused by name (never a silent identity, never a bare crash).
2. Known-bad grid specs (temp copy of unit5-build/spec, live spec untouched):
   unknown hub, z_axis wrong type, negative size -- dry run must FAIL naming
   the grid layer, proving L6c_grid judges rather than skips.
"""
import json, os, shutil, subprocess, sys

PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(PROJ, 'kit'))
from dryrun_build import FakeMatrix, FakeModifiers, FakeVar

fails = []
def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + detail if detail else ''))
    if not ok:
        fails.append(name)

for size in (2, 3, 4):
    check('Identity(%d) class' % size, isinstance(FakeMatrix.Identity(size), FakeMatrix))
    check('Identity(%d) instance' % size, isinstance(FakeMatrix().Identity(size), FakeMatrix))
check('Identity() default', isinstance(FakeMatrix.Identity(), FakeMatrix))
check('identity result is_identity', FakeMatrix.Identity(4).is_identity is True)

for bad in (0, 1, 5, -1, 10 ** 400, '4', None, True, 4.0, [], {}):
    try:
        FakeMatrix.Identity(bad)
        check('Identity(%r) refused' % (bad,), False, 'returned silently')
    except (TypeError, ValueError) as e:
        check('Identity(%r) refused by name' % (bad,), 'Matrix.Identity' in str(e), str(e))

mods = FakeModifiers()
md = mods.new('Screen dash', 'NODES')
check("modifiers['Screen dash'] by name", mods['Screen dash'] is md)
check('modifiers[0] by index', mods[0] is md)
for bad in ('Nope', None, 1.5, True, []):
    try:
        mods[bad]
        check('modifiers[%r] refused' % (bad,), False, 'returned silently')
    except (KeyError, TypeError) as e:
        check('modifiers[%r] refused by name' % (bad,), True, str(e))

var = FakeVar()
check('SINGLE_PROP one target', len(var.targets) == 1)
var.targets[0].id = 'kept'
var.type = 'LOC_DIFF'
check('LOC_DIFF two targets, first kept', len(var.targets) == 2 and var.targets[0].id == 'kept')
var.type = 'ROTATION_DIFF'
check('ROTATION_DIFF two targets', len(var.targets) == 2)
var.type = 'SINGLE_PROP'
check('back to SINGLE_PROP one target kept', len(var.targets) == 1 and var.targets[0].id == 'kept')
for bad in ('BOGUS', None, 3, []):
    try:
        var.type = bad
        check('var.type=%r refused' % (bad,), False, 'accepted silently')
    except TypeError as e:
        check('var.type=%r refused by name' % (bad,), 'driver variable type' in str(e), str(e))

SRC = os.path.join(PROJ, 'unit5-build', 'spec')
TMP = os.path.join(PROJ, 'unit5-build', '.probe-spec-dash-identity')
MUTANTS = [
    ('unknown hub', lambda g: g[0].update(hub='Hub | nowhere')),
    ('z_axis string', lambda g: g[1].update(z_axis='yes')),
    ('negative size', lambda g: g[0].update(size=-1)),
]
for name, mutate in MUTANTS:
    if os.path.exists(TMP):
        shutil.rmtree(TMP)
    shutil.copytree(SRC, TMP)
    try:
        p = os.path.join(TMP, 'sets.json')
        d = json.load(open(p))
        mutate(d['grids'])
        json.dump(d, open(p, 'w'))
        r = subprocess.run([sys.executable, 'kit/dryrun_build.py', 'unit5-build/.probe-spec-dash-identity'],
                           cwd=PROJ, capture_output=True, text=True, timeout=300)
        out = r.stdout + r.stderr
        refusals = [ln.strip() for ln in out.splitlines()
                    if ('GAP:' in ln or 'ERROR:' in ln) and 'grid' in ln.lower()]
        check('known-bad grid spec: ' + name, r.returncode != 0 and bool(refusals),
              'rc=%d' % r.returncode)
        for line in refusals:
            print('   ', line)
    finally:
        shutil.rmtree(TMP, ignore_errors=True)

print('PROBE', 'FAIL %s' % fails if fails else 'PASS')
sys.exit(1 if fails else 0)
