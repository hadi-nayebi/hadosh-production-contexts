"""REV-U3-PREFLIGHT-SELFTEST-FAIL own plants. Run from PROJ:
python3 work/rev-u3-preflight-selftest-fail/plants.py"""
import ast, glob, os, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import blend_census as B
fails = []
def check(name, cond, detail=''):
    print('  %-56s %s %s' % (name, 'PASS' if cond else 'FAIL', str(detail)[:160]))
    if not cond: fails.append(name)
real = os.path.join(ROOT, 'kit', 'workshop_set.blend')
direct = B.census(real)
with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'work')) as td:
    # symlink chain + relative symlink read identical census
    l1 = os.path.join(td, 'a.blend'); os.symlink(real, l1)
    l2 = os.path.join(td, 'b.blend'); os.symlink('a.blend', l2)
    c = B.census(l2)
    check('symlink chain (relative) census == direct',
          c['collections'] == direct['collections'] and c['objects'] == direct['objects'])
    # dangling symlink refused by name
    d = os.path.join(td, 'dangling.blend'); os.symlink(os.path.join(td, 'nope.blend'), d)
    for name, path, needle in [
            ('dangling symlink refused by name', d, 'library file missing'),
            ('directory refused by name', td, 'library file missing'),
            ('None path refused by name', None, 'library file missing'),
            ('empty path refused by name', '', 'library file missing')]:
        try:
            B.census(path); check(name, False, 'no refusal')
        except ValueError as e:
            check(name, needle in str(e), e)
    # zstd magic + garbage payload, empty file, BLENDER header only
    for name, data, needle in [
            ('zstd magic + garbage refused', b'\x28\xb5\x2f\xfd' + b'x' * 100, 'zstd decompress failed'),
            ('empty file refused', b'', 'not a .blend file'),
            ('BLENDER header only refused', b'BLENDER-v403', None)]:
        p = os.path.join(td, 'plant.blend'); open(p, 'wb').write(data)
        try:
            r = B.census(p)
            check(name, False, 'returned %r' % (r,))
        except Exception as e:
            check(name, needle is None or needle in str(e), '%s: %s' % (type(e).__name__, e))
    # symlinked truncated zstd still refused (fix does not weaken)
    trunc = os.path.join(td, 'trunc.blend'); open(trunc, 'wb').write(open(real, 'rb').read(40))
    lt = os.path.join(td, 'lt.blend'); os.symlink(trunc, lt)
    try:
        B.census(lt); check('symlinked truncated zstd refused', False, 'no refusal')
    except ValueError as e:
        check('symlinked truncated zstd refused', 'zstd decompress failed' in str(e), e)
# getattr 'value' census over kit modules: every site the new
# classification covers, so the blanket name hides no RNA enum read.
sites = []
for f in sorted(glob.glob(os.path.join(ROOT, 'kit', '*.py'))):
    tree = ast.parse(open(f).read())
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) \
                and n.func.id in ('getattr', 'hasattr') and len(n.args) >= 2 \
                and isinstance(n.args[1], ast.Constant) and n.args[1].value == 'value':
            sites.append('%s:%d' % (os.path.basename(f), n.lineno))
print('  getattr/hasattr value sites in kit/:', sites)
check('value sites are plain ast reads only (ci builder, cpulock test)',
      sites == ['ci.py:876', 'test_cpulock.py:312'], sites)
print('PLANTS %s (%d failures)' % ('PASS' if not fails else 'FAIL', len(fails)))
sys.exit(1 if fails else 0)
