"""REV-KIT-DASH-DRYRUN-IDENTITY reviewer probe: unseen shapes only."""
import json, os, shutil, subprocess, sys
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(PROJ, 'kit'))
from dryrun_build import FakeMatrix, FakeModifiers, FakeVar
fails = []
def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name, detail)
    if not ok: fails.append(name)

# Identity misuse, unseen forms
for bad in (2**31, -0, 3.5, b'4', (4,)):
    try:
        FakeMatrix.Identity(bad); check(f'Identity({bad!r}) refused', False, 'silent')
    except (TypeError, ValueError) as e:
        check(f'Identity({bad!r}) refused by name', 'Matrix.Identity' in str(e), str(e))
check('Identity(3) ok', isinstance(FakeMatrix.Identity(3), FakeMatrix))

# Modifiers: missing / wrong-type / out-of-range
mods = FakeModifiers(); md = mods.new('Screen dash', 'NODES')
check('by name', mods['Screen dash'] is md)
for bad, exc in [('screen dash', KeyError), ('Screen dash ', KeyError), (99, IndexError), (1.0, TypeError), (slice(0,1), TypeError)]:
    try:
        r = mods[bad]; check(f'modifiers[{bad!r}] refused', False, f'returned {r!r}')
    except exc as e:
        check(f'modifiers[{bad!r}] refused ({exc.__name__})', True, str(e))
try:
    r = mods[-1]; print('NOTE modifiers[-1] returned', r.name, '(python-list semantics)')
except Exception as e:
    print('NOTE modifiers[-1] raised', type(e).__name__, e)

# Driver var type unseen spellings
var = FakeVar()
for bad in ('loc_diff', 'LOC_DIFF ', 'LOC-DIFF', b'LOC_DIFF'):
    try:
        var.type = bad; check(f'var.type={bad!r} refused', False, 'accepted')
    except TypeError as e:
        check(f'var.type={bad!r} refused by name', 'driver variable type' in str(e), str(e))
var.type = 'TRANSFORMS'; check('TRANSFORMS one target', len(var.targets) == 1)

# Known-bad grid specs on temp copy (live spec untouched)
SRC = os.path.join(PROJ, 'unit5-build', 'spec')
TMP = os.path.join(PROJ, 'unit5-build', '.rev-probe-spec')
MUTANTS = [
    ('hub trailing space', lambda g: g[0].update(hub=g[0]['hub'] + ' ')),
    ('z_axis int 1', lambda g: g[1].update(z_axis=1)),
    ('size string', lambda g: g[0].update(size='big')),
]
for name, mutate in MUTANTS:
    shutil.rmtree(TMP, ignore_errors=True); shutil.copytree(SRC, TMP)
    try:
        p = os.path.join(TMP, 'sets.json'); d = json.load(open(p))
        mutate(d['grids']); json.dump(d, open(p, 'w'))
        r = subprocess.run([sys.executable, 'kit/dryrun_build.py', 'unit5-build/.rev-probe-spec'],
                           cwd=PROJ, capture_output=True, text=True, timeout=300)
        out = r.stdout + r.stderr
        refusals = [ln.strip() for ln in out.splitlines() if ('GAP:' in ln or 'ERROR:' in ln)]
        check('known-bad spec: ' + name, r.returncode != 0 and bool(refusals), f'rc={r.returncode}')
        for ln in refusals: print('   ', ln)
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
print('REV PROBE', 'FAIL %s' % fails if fails else 'PASS')
sys.exit(1 if fails else 0)
