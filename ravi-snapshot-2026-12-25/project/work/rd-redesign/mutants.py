"""Mutants for SYS-CI-RENDER-DETECT-REDESIGN, on temp copies of kit/ only (never live files).
Each mutant must make kit/test_ci_render_detect.py exit nonzero."""
import os, shutil, subprocess, sys, tempfile
LIVE = os.path.expanduser('~/workspace/projects/section-zero-blender/kit')
T, C = 'test_ci_render_detect.py', 'ci.py'
MUT = [
 ('M1 round-2 global assertion restored', T,
  "    got = ci.blender_processes(pids=mine)\n", "    got = ci.blender_processes()\n", {}),
 ('M2 pid filter ignored in ci.py', C,
  "    if pids is not None:\n        names = [str(int(p)) for p in pids]\n    else:\n",
  "    if False:\n        pass\n    else:\n", {}),
 ('M3 inherited SZ_CI_SERIAL not cleared (env =1)', T,
  "    saved = os.environ.pop('SZ_CI_SERIAL', None)", "    saved = os.environ.get('SZ_CI_SERIAL')", {'SZ_CI_SERIAL': '1'}),
 ('M4 lock case reads default blender.lock', T,
  "    ok(ci.blender_render_running(empty, lock) is False, 'blender.lock free + no Blender -> not serial')",
  "    ok(ci.blender_render_running(empty) is False, 'blender.lock free + no Blender -> not serial')", {}),
 ('M5 (deleted) suffix not stripped', C,
  "                exe = exe[:-len(' (deleted)')]", "                pass", {}),
 ('M6 plant not visible check removed -> plant disabled', T,
  "        self.blender_pid = self.procs[0].pid\n", "        self.procs[0].kill(); self.procs[0].wait()\n        self.blender_pid = self.procs[0].pid\n", {}),
]
def run(name, fname, old, new, env):
    d = tempfile.mkdtemp(prefix='rdmut-', dir=os.path.expanduser('~/workspace/projects/section-zero-blender/work/rd-redesign'))
    k = os.path.join(d, 'kit'); shutil.copytree(LIVE, k, ignore=shutil.ignore_patterns('__pycache__'))
    p = os.path.join(k, fname); s = open(p).read()
    assert s.count(old) == 1, (name, s.count(old)); open(p, 'w').write(s.replace(old, new))
    e = dict(os.environ); e.pop('SZ_CI_SERIAL', None); e.update(env)
    r = subprocess.run([sys.executable, os.path.join(k, T)], env=e, capture_output=True, text=True, timeout=300)
    fails = [l for l in r.stdout.splitlines() if l.startswith('FAIL')]
    shutil.rmtree(d)
    return r.returncode, fails
killed = 0
for m in MUT:
    rc, fails = run(*m)
    print('%s %s rc=%d %s' % ('KILLED' if rc else 'SURVIVED', m[0], rc, fails[:2]))
    killed += bool(rc)
print('mutants killed %d/%d' % (killed, len(MUT)))
sys.exit(0 if killed == len(MUT) else 1)
