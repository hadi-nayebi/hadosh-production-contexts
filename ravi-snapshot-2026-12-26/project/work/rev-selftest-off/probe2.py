"""Probe round 2: call build_unit.selftest_info directly with my own selftest_checks shapes (the harness
overwrites sys.modules['selftest_checks'] after load, so probe.py P2/P3/P1 were invalid)."""
import os, sys, types, tempfile, time, json, shutil
KIT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'kit'))
ROOT = os.path.dirname(KIT); sys.path.insert(0, KIT)
import test_selftest_info as T
bpy, mu, sc, calls = T.fake_bpy(); sys.modules['bpy'], sys.modules['mathutils'] = bpy, mu
B = T.load(KIT)
tmp = tempfile.mkdtemp(prefix='rev-stoff2-')
def shape(fn):
    st = types.ModuleType('selftest_checks'); st.run = fn; sys.modules['selftest_checks'] = st
def boom_exit(d): raise SystemExit(1)
cases = {'garbled dict': lambda d: {'verdict': 'FAIL'}, 'None': lambda d: None,
         'results missing ok key': lambda d: {'verdict': 'FAIL', 'passed': 0, 'total': 1, 'failed': ['x'], 'results': [{'check': 'x'}]},
         'SystemExit': boom_exit}
for n, fn in cases.items():
    shape(fn)
    try:
        info = B.selftest_info(tmp, os.path.join(tmp, 'o-%d.blend' % len(n)))
        print('%-24s returned verdict=%s err=%s side=%s' % (n, info['verdict'], info.get('error'), os.path.exists(info.get('file', ''))))
    except BaseException as e:
        print('%-24s ESCAPED %s: %s  (would stop the build before Blender)' % (n, type(e).__name__, e))
del sys.modules['selftest_checks']
import importlib, chunk_scope as CS
spec = os.path.join(ROOT, 'unit3-build', 'spec')
dd, scope = CS.scope_spec(spec, 1, 842, CS.default_dump(spec), out_dir=os.path.join(tmp, 'spec-chunk'))
import selftest_checks
t0 = time.time(); st = selftest_checks.run(dd); dt = time.time() - t0
print('P1 real C1 selftest_checks.run: %s %s/%s in %.1f s (inside the Blender session, before the factory reset)' % (st['verdict'], st['passed'], st['total'], dt))
shutil.rmtree(tmp, ignore_errors=True)
