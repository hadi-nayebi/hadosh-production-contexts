import sys, os, tempfile, shutil
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/draft'))
import selftest_draft as S
tmp = tempfile.mkdtemp(prefix='fg4-', dir=os.path.expanduser('~/workspace/projects/section-zero-blender/work/no-ci-gate-4'))
try:
    S.D.DEFAULT_STEP = 3
    S.test_film_gate(tmp)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
bad = [r for r in S.RES if not r[1]]
for r in bad: print('FAIL', r[0], str(r[2:])[:600])
print(len(S.RES) - len(bad), '/', len(S.RES))
