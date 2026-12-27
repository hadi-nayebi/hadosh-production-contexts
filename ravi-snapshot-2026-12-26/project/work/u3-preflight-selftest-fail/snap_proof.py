"""Fresh CI snapshot of the live tree, then builder-preflight --ci inside
it with the CI env (HOME overlay + write guard), exactly as kit/ci.py
runs it. Proves the snapshot shape after the fix. Run from PROJ under
cpulock: python3 work/u3-preflight-selftest-fail/snap_proof.py
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import ci_snapshot as cs  # noqa: E402

snap = os.path.join(ROOT, 'work', 'u3-preflight-selftest-fail', 'snap-after')
if os.path.exists(snap):
    shutil.rmtree(snap)
roots = {'proj': ROOT, 'ops': OPS}
skip = {'proj': [os.path.join(ROOT, 'work')]}
stats = cs.take_snapshot(snap, roots, skip)
print('snapshot', snap, stats)
home = cs.make_home(os.path.join(snap, '_home'), os.path.expanduser('~'),
                    {os.path.abspath(v): os.path.join(snap, k)
                     for k, v in roots.items()})
guard = cs.write_guard(os.path.join(snap, '_guard'))
env = cs.guard_env(dict(os.environ, OMP_NUM_THREADS='1',
                        OPENBLAS_NUM_THREADS='1',
                        TMPDIR=os.path.join(ROOT, 'work', 'ci-scratch')),
                   guard, [os.path.abspath(v) for v in roots.values()],
                   [os.path.join(ROOT, 'work'),
                    os.path.join(ROOT, 'render-slot')], home)
p = subprocess.run([sys.executable, 'kit/preflight_build.py', '--ci'],
                   cwd=os.path.join(snap, 'proj'), env=env,
                   capture_output=True, text=True)
sys.stdout.write(p.stdout)
sys.stderr.write(p.stderr)
print('preflight rc', p.returncode)
for needle in ("getattr of unclassified attribute 'value'",
               'Workshop environment not in', 'Workshop set not in',
               'census via symlinked'):
    print('needle %r present: %s' % (needle, needle in p.stdout))
shutil.rmtree(snap)
print('snapshot removed')
