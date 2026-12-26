"""Known-good/known-bad for the scratch lock: holding .selftest.lock makes a second run exit 2 within seconds
(before writing anything); a free dir is admitted (we only check it gets past the lock, then kill it)."""
import fcntl, os, subprocess, sys, time
R = os.path.expanduser('~/workspace/projects/section-zero-blender'); D = os.path.join(R, 'unit2-build/scratch/ci741/dd')
os.makedirs(D, exist_ok=True)
h = open(os.path.join(D, '.selftest.lock'), 'w'); fcntl.flock(h, fcntl.LOCK_EX | fcntl.LOCK_NB)
t = time.time(); p = subprocess.run([sys.executable, 'unit1-build/selftest_compare_gen.py', D], cwd=R, capture_output=True, text=True, timeout=60)
assert p.returncode == 2 and 'SCRATCH DIR IN USE' in p.stdout, (p.returncode, p.stdout[-300:], p.stderr[-300:])
assert not any(f.endswith('.json') for f in os.listdir(D)), 'wrote files despite lock'
print('PASS known-bad: second run on a locked dir refused (exit 2, %.1fs, nothing written)' % (time.time() - t))
fcntl.flock(h, fcntl.LOCK_UN); h.close()
q = subprocess.Popen([sys.executable, 'unit1-build/selftest_compare_gen.py', D], cwd=R, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
t = time.time()
while time.time() - t < 40 and not any(f.endswith('.json') for f in os.listdir(D)):
    time.sleep(0.5)
ok = any(f.endswith('.json') for f in os.listdir(D)); q.kill(); q.wait()
assert ok, 'free dir not admitted (no output written in 40 s)'
print('PASS known-good: free dir admitted (run started writing its dumps), then stopped by the test')
for f in os.listdir(D): os.remove(os.path.join(D, f))
os.rmdir(D)
