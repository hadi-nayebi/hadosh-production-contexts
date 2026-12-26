"""Reviewer probes for kit/cpulock.py + render-slot/cpulock (REV-SYS-CI-LOCK-BUNDLE). Temp locks only."""
import os, subprocess, sys, tempfile, time, signal
P = os.path.expanduser('~/workspace/projects/section-zero-blender')
W = os.path.join(P, 'render-slot', 'cpulock')
PY = sys.executable
res = []
def ok(c, n): res.append((c, n)); print(('PASS ' if c else 'FAIL ') + n, flush=True)

def wrap(lock, log, tag, crit=False, hold=0.3, extra=()):
    a = [PY, W, '--lock', lock] + (['--critical'] if crit else []) + list(extra) + ['--', 'sh', '-c', 'echo %s >> %s; sleep %s' % (tag, log, hold)]
    return subprocess.Popen(a, stderr=subprocess.DEVNULL)

def order(raw_holder, trial):
    d = tempfile.mkdtemp(dir=os.path.join(P, 'work/rev-lock-bundle'))
    lock, log = os.path.join(d, 'cpu.lock'), os.path.join(d, 'log')
    if raw_holder:
        h = subprocess.Popen(['flock', lock, 'sh', '-c', 'echo H >> %s; sleep 1.2' % log])
    else:
        h = wrap(lock, log, 'H', hold=1.2)
    time.sleep(0.3)
    ps = []
    ps.append(wrap(lock, log, 'N1')); time.sleep(0.15)
    ps.append(subprocess.Popen(['flock', lock, 'sh', '-c', 'echo R1 >> %s; sleep 0.3' % log])); time.sleep(0.15)
    ps.append(wrap(lock, log, 'C', crit=True)); time.sleep(0.15)
    ps.append(wrap(lock, log, 'N2'))
    for p in [h] + ps: p.wait(timeout=30)
    seq = open(log).read().split()
    return seq

# 1 critical goes before waiting wrapper-normals; raw flock waiter races fairly
for raw in (False, True):
    firsts = []
    for t in range(6):
        s = order(raw, t)
        firsts.append(s)
    cbeforeN = all(s.index('C') < s.index('N1') and s.index('C') < s.index('N2') for s in firsts)
    ok(cbeforeN, 'holder=%s: critical starts before both waiting wrapper-normals in 6/6 trials %s' % ('raw' if raw else 'wrapper', [''.join(x) for x in firsts]))
    rbefore = sum(s.index('R1') < s.index('C') for s in firsts)
    print('   info: raw waiter R1 got the slot before C in %d/6 (cannot yield; documented)' % rbefore)

# 2 critical waiter SIGKILLed while waiting -> normals not blocked forever
d = tempfile.mkdtemp(dir=os.path.join(P, 'work/rev-lock-bundle'))
lock, log = os.path.join(d, 'cpu.lock'), os.path.join(d, 'log')
h = wrap(lock, log, 'H', hold=0.8); time.sleep(0.2)
c = wrap(lock, log, 'C', crit=True); time.sleep(0.2)
n = wrap(lock, log, 'N'); time.sleep(0.1)
os.kill(c.pid, signal.SIGKILL); c.wait()
t0 = time.time(); n.wait(timeout=10); h.wait()
ok('N' in open(log).read().split() and time.time() - t0 < 3, 'critical waiter killed: normal still runs (%.1fs)' % (time.time() - t0))

# 3 holder wrapper SIGKILLed: child keeps slot (like flock(1)); when child ends, waiter runs
d = tempfile.mkdtemp(dir=os.path.join(P, 'work/rev-lock-bundle'))
lock, log = os.path.join(d, 'cpu.lock'), os.path.join(d, 'log')
h = wrap(lock, log, 'H', hold=1.0); time.sleep(0.3)
os.kill(h.pid, signal.SIGKILL); h.wait()
t0 = time.time(); n = wrap(lock, log, 'N', hold=0); n.wait(timeout=10)
w = time.time() - t0
ok(0.4 < w < 2.0, 'wrapper SIGKILL: child kept slot, waiter ran after child ended (waited %.2fs)' % w)

# 4 timeout: -w 0.5 -E 125 with slot held, also for critical
for crit in (False, True):
    d = tempfile.mkdtemp(dir=os.path.join(P, 'work/rev-lock-bundle'))
    lock, log = os.path.join(d, 'cpu.lock'), os.path.join(d, 'log')
    h = subprocess.Popen(['flock', lock, 'sleep', '3']); time.sleep(0.2)
    t0 = time.time()
    p = subprocess.run([PY, W, '--lock', lock, '-w', '0.5', '-E', '125'] + (['--critical'] if crit else []) + ['--', 'true'], stderr=subprocess.DEVNULL)
    ok(p.returncode == 125 and time.time() - t0 < 1.5, 'timeout critical=%s rc=%d in %.2fs' % (crit, p.returncode, time.time() - t0))
    h.kill(); h.wait()

# 5 normal waiter blocked on .prio respects its own -w while a critical waits for a long holder
d = tempfile.mkdtemp(dir=os.path.join(P, 'work/rev-lock-bundle'))
lock, log = os.path.join(d, 'cpu.lock'), os.path.join(d, 'log')
h = subprocess.Popen(['flock', lock, 'sleep', '3']); time.sleep(0.2)
c = wrap(lock, log, 'C', crit=True, hold=0.1); time.sleep(0.2)
t0 = time.time()
p = subprocess.run([PY, W, '--lock', lock, '-w', '0.8', '-E', '9', '--', 'true'], stderr=subprocess.DEVNULL)
ok(p.returncode == 9 and time.time() - t0 < 1.6, 'normal with critical waiting honours -w (rc=%d %.2fs)' % (p.returncode, time.time() - t0))
h.kill(); h.wait(); c.wait()

# 6 wrapper argument edge: --job with no value; unknown job
p = subprocess.run([PY, W, '--job'], capture_output=True, text=True)
ok(p.returncode == 2, '--job with no value -> rc 2 by name (got %d: %s)' % (p.returncode, (p.stderr or '').strip().splitlines()[-1:] ))
p = subprocess.run([PY, W, '--job', 'NO-SUCH-JOB-XYZ', '--lock', os.path.join(d, 'x.lock'), '--', 'true'], capture_output=True, text=True)
ok(p.returncode == 2 and 'NO-SUCH-JOB-XYZ' in p.stderr, 'unknown job refused by name')

# 7 signal forwarding: SIGTERM to wrapper reaches child; exit 143
d = tempfile.mkdtemp(dir=os.path.join(P, 'work/rev-lock-bundle'))
lock = os.path.join(d, 'cpu.lock')
p = subprocess.Popen([PY, W, '--lock', lock, '--', 'sleep', '5']); time.sleep(0.5)
p.send_signal(signal.SIGTERM); rc = p.wait(timeout=5)
ok(rc == 143, 'SIGTERM forwarded, rc %d' % rc)

print('probe_prio: %d passed, %d failed' % (sum(c for c, _ in res), sum(not c for c, _ in res)))
