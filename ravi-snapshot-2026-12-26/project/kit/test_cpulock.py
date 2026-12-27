"""Tests for kit/cpulock.py and render-slot/cpulock (SYS-CPULOCK-PRIORITY). Real flock(2), real
concurrent processes, temp lock files only (the live render-slot/cpu.lock is never touched).

Known-bad (must fail): the old ci_snapshot.acquire_lock LOCK_NB poller against a stream of blocking
`flock` callers -- it starves, which is the measured Dec 25 19:36-20:11 failure.
No render, no queue (SYS-CPULOCK-NO-RENDER-NO-QUEUE, Dec 26 2026): wrapper queue cases force
SZ_CPULOCK_RENDER=1 (hermetic: a real render may or may not be running); identity cases use a
fake /proc; the no-queue cases force =0 beside a held lock.
"""
import os, signal, subprocess, sys, tempfile, threading, time, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import cpulock          # noqa: E402
import ci_snapshot      # noqa: E402

WRAP = os.path.join(ROOT, 'render-slot', 'cpulock')
PY = sys.executable
FAILS = []
PASSES = [0]


def ok(cond, name):
    if cond:
        PASSES[0] += 1
    else:
        FAILS.append(name)
    print(('PASS ' if cond else 'FAIL ') + name)


# a child that takes the lock via the module and appends "<tag>" to log when it holds it
CHILD = r'''
import sys, time
sys.path.insert(0, %r)
import cpulock
lock, tag, crit, hold, log = sys.argv[1], sys.argv[2], sys.argv[3] == '1', float(sys.argv[4]), sys.argv[5]
fd, w = cpulock.acquire(lock, 60, critical=crit)
open(log, 'a').write(tag + '\n')
time.sleep(hold)
cpulock.release(fd)
''' % HERE


def child(lock, tag, crit, hold, log):
    return subprocess.Popen([PY, '-c', CHILD, lock, tag, '1' if crit else '0', str(hold), log])


HOLD = ('import fcntl, os, sys, time; fd = os.open(sys.argv[1], os.O_RDWR | os.O_CREAT); '
        'fcntl.flock(fd, fcntl.LOCK_EX); time.sleep(float(sys.argv[2]))')


def hold_lock(lock, secs):
    """a single process holding the lock (no forked child keeps the fd, so SIGKILL frees it)"""
    return subprocess.Popen([PY, '-c', HOLD, lock, str(secs)])


def wait_locked(lock, timeout=5):
    """until someone holds lock"""
    t = time.time()
    while time.time() - t < timeout:
        fd = os.open(lock, os.O_RDWR | os.O_CREAT)
        try:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(fd, fcntl.LOCK_UN)
        except OSError:
            return True
        finally:
            os.close(fd)
        time.sleep(0.02)
    return False


def order(log):
    return open(log).read().split() if os.path.exists(log) else []


def t_critical_beats_queued_normal(d):
    lock, log = os.path.join(d, 'a.lock'), os.path.join(d, 'a.log')
    h = hold_lock(lock, 1.0); wait_locked(lock)
    ns = [child(lock, 'n%d' % i, False, 0.2, log) for i in range(3)]
    time.sleep(0.3)                                   # normals queued first
    c = child(lock, 'C', True, 0.2, log)
    for p in [h, c] + ns:
        p.wait(timeout=30)
    o = order(log)
    ok(o[:1] == ['C'] and sorted(o) == ['C', 'n0', 'n1', 'n2'],
       'critical queued after 3 normal wrapper callers runs first (order %s)' % o)


def t_two_criticals_before_normals(d):
    lock, log = os.path.join(d, 'b.lock'), os.path.join(d, 'b.log')
    h = hold_lock(lock, 1.0); wait_locked(lock)
    ns = [child(lock, 'n%d' % i, False, 0.2, log) for i in range(2)]
    time.sleep(0.3)
    cs = [child(lock, 'C%d' % i, True, 0.3, log) for i in range(2)]
    for p in [h] + cs + ns:
        p.wait(timeout=30)
    o = order(log)
    ok(set(o[:2]) == {'C0', 'C1'}, 'two critical waiters both run before any queued normal (order %s)' % o)


def stream(lock, log, stop, n=3):
    """n legacy raw-flock callers re-queuing continuously (the 19:52-20:11 census/suite traffic)"""
    def loop(i):
        while not stop.is_set():
            subprocess.run(['flock', lock, 'sh', '-c', 'echo r%d >> %s; sleep 0.15' % (i, log)])
    ts = [threading.Thread(target=loop, args=(i,), daemon=True) for i in range(n)]
    for t in ts:
        t.start()
    return ts


def t_critical_not_starved_by_raw_stream(d):
    lock, log = os.path.join(d, 'c.lock'), os.path.join(d, 'c.log')
    stop = threading.Event(); ts = stream(lock, log, stop)
    time.sleep(0.5)
    fd, w = cpulock.acquire(lock, 10, critical=True)
    got = fd is not None
    cpulock.release(fd)
    stop.set()
    for t in ts:
        t.join(timeout=5)
    ok(got and w < 5, 'critical caller (main thread, blocking) gets the slot under a raw-flock stream (waited %.2fs)' % w)


def t_known_bad_poller_starves(d):
    lock, log = os.path.join(d, 'k.lock'), os.path.join(d, 'k.log')
    stop = threading.Event(); ts = stream(lock, log, stop)
    time.sleep(0.5)
    fd, w = ci_snapshot.acquire_lock(lock, 5)          # the old LOCK_NB 0.25 s poll
    starved = fd is None
    ci_snapshot.release_lock(fd)
    stop.set()
    for t in ts:
        t.join(timeout=5)
    ok(starved, 'KNOWN-BAD: old non-blocking poller starves under the same stream (5 s budget %s)'
       % ('expired' if starved else 'NOT expired - known-bad did not reproduce'))


def t_ci_style_not_starved_by_normal_wrappers(d):
    """kit/ci.py takes the slot once per check (acquire, run, release, next). Normal wrapper callers
    queue continuously; every one of 5 ci-style acquisitions must succeed quickly."""
    lock, log = os.path.join(d, 'e.lock'), os.path.join(d, 'e.log')
    stop = threading.Event()

    def loop(i):
        while not stop.is_set():
            p = child(lock, 'n%d' % i, False, 0.15, log); p.wait()
    ts = [threading.Thread(target=loop, args=(i,), daemon=True) for i in range(3)]
    for t in ts:
        t.start()
    time.sleep(0.5)
    waits = []
    for k in range(5):
        fd, w = cpulock.acquire(lock, 10, critical=True)
        waits.append(w if fd is not None else None)
        time.sleep(0.05)
        cpulock.release(fd)
    stop.set()
    for t in ts:
        t.join(timeout=10)
    ok(all(w is not None and w < 1.0 for w in waits),
       'ci-style per-check critical acquisitions x5 among normal wrappers each wait <1 s (%s)'
       % ['%.2f' % w if w is not None else 'NONE' for w in waits])


def t_holder_dies(d):
    lock = os.path.join(d, 'f.lock')
    h = hold_lock(lock, 30); wait_locked(lock)
    threading.Timer(0.5, lambda: h.send_signal(signal.SIGKILL)).start()
    fd, w = cpulock.acquire(lock, 10, critical=True)
    ok(fd is not None and w < 3, 'holder SIGKILLed: critical waiter gets the slot (%.2fs)' % w)
    cpulock.release(fd); h.wait()
    h = hold_lock(lock, 30); wait_locked(lock)
    threading.Timer(0.5, lambda: h.send_signal(signal.SIGKILL)).start()
    fd, w = cpulock.acquire(lock, 10, critical=False)
    ok(fd is not None and w < 3, 'holder SIGKILLed: normal waiter gets the slot (%.2fs)' % w)
    cpulock.release(fd); h.wait()


def t_critical_waiter_dies(d):
    """a normal caller that yielded to a critical waiter must not hang when that waiter dies"""
    lock, log = os.path.join(d, 'g.lock'), os.path.join(d, 'g.log')
    h = hold_lock(lock, 1.0); wait_locked(lock)
    c = child(lock, 'C', True, 30, log)               # will get the slot, then be killed
    time.sleep(0.3)
    n = child(lock, 'n', False, 0.1, log)
    t = time.time()
    while 'C' not in order(log) and time.time() - t < 10:
        time.sleep(0.05)
    c.send_signal(signal.SIGKILL); c.wait()
    rc = n.wait(timeout=10)
    ok(rc == 0 and order(log) == ['C', 'n'], 'critical holder killed: yielded normal caller proceeds (order %s)' % order(log))
    h.wait()


def t_prio_holder_killed_mid_wait(d):
    """critical caller killed while WAITING (holding .prio SH): normals must not block forever"""
    lock, log = os.path.join(d, 'h.lock'), os.path.join(d, 'h.log')
    h = hold_lock(lock, 1.5); wait_locked(lock)
    c = child(lock, 'C', True, 0.1, log)
    time.sleep(0.3)
    n = child(lock, 'n', False, 0.1, log)
    time.sleep(0.3)
    c.send_signal(signal.SIGKILL); c.wait()
    rc = n.wait(timeout=10)
    h.wait()
    ok(rc == 0 and order(log) == ['n'], 'critical waiter killed mid-wait: normal proceeds after holder (order %s)' % order(log))


def t_timeouts(d):
    lock = os.path.join(d, 'i.lock')
    h = hold_lock(lock, 5); wait_locked(lock)
    for crit in (True, False):
        t = time.time(); fd, w = cpulock.acquire(lock, 1.0, critical=crit)
        el = time.time() - t
        ok(fd is None and 0.9 <= el < 2.0, 'timeout 1 s %s: returns None after %.2fs' % ('critical' if crit else 'normal', el))
        t = time.time(); fd, w = cpulock.acquire(lock, 0, critical=crit)
        ok(fd is None and time.time() - t < 0.3, 'max_wait 0 %s: one try, no wait' % ('critical' if crit else 'normal'))
    # a normal caller yielding to a critical waiter that never gets the slot still times out
    c = child(lock, 'C', True, 0.1, os.path.join(d, 'i.log'))
    time.sleep(0.3)
    t = time.time(); fd, w = cpulock.acquire(lock, 1.0, critical=False)
    ok(fd is None and time.time() - t < 2.0, 'normal behind critical waiter: timeout still honoured')
    h.kill(); h.wait(); c.wait(timeout=10)
    # caller's own SIGALRM handler and pending timer survive
    fired = []
    old = signal.signal(signal.SIGALRM, lambda s, f: fired.append(1))
    signal.setitimer(signal.ITIMER_REAL, 1.5)
    h = hold_lock(lock, 0.5); wait_locked(lock)
    fd, w = cpulock.acquire(lock, 0.2, critical=True)
    cpulock.release(fd)
    time.sleep(1.6)
    signal.signal(signal.SIGALRM, old)
    ok(fired == [1], "caller's own SIGALRM handler/timer restored after a timed wait")
    h.wait()


def t_thread_path(d):
    lock = os.path.join(d, 'j.lock')
    h = hold_lock(lock, 0.5); wait_locked(lock)
    res = {}

    def run():
        res['r'] = cpulock.acquire(lock, 5, critical=True)
    t = threading.Thread(target=run); t.start(); t.join(10)
    fd, w = res.get('r', (None, 0))
    ok(fd is not None and w < 2, 'non-main thread (poll fallback) acquires after holder (%.2fs)' % w)
    cpulock.release(fd); h.wait()
    h = hold_lock(lock, 3); wait_locked(lock)
    t = threading.Thread(target=run); t0 = time.time(); res.clear()
    cpulock_wait = 0.5
    t = threading.Thread(target=lambda: res.__setitem__('r', cpulock.acquire(lock, cpulock_wait, critical=False)))
    t.start(); t.join(10)
    ok(res['r'][0] is None and time.time() - t0 < 2, 'non-main thread timeout honoured')
    h.kill(); h.wait()


def t_wrapper(d):
    lock = os.path.join(d, 'w.lock')
    env = dict(os.environ, SZ_CPULOCK_RENDER='1')   # queue behaviour, hermetic
    p = subprocess.run([PY, WRAP, '--lock', lock, '--', 'sh', '-c', 'exit 7'], env=env)
    ok(p.returncode == 7, 'wrapper returns the child exit code (7)')
    p = subprocess.Popen([PY, WRAP, '--lock', lock, '--', 'sleep', '1'], env=env)
    time.sleep(0.4)
    ok(wait_locked(lock, 1), 'wrapper holds the slot while the child runs')
    p.wait()
    ok(not wait_locked(lock, 0.3), 'slot free after the child exits')
    h = hold_lock(lock, 3); wait_locked(lock)
    t = time.time()
    p = subprocess.run([PY, WRAP, '--lock', lock, '-w', '0.5', '-E', '125', '--', 'true'], stderr=subprocess.PIPE, text=True, env=env)
    ok(p.returncode == 125 and 'exceeded' in p.stderr and time.time() - t < 2, 'wrapper -w 0.5 -E 125 times out with 125')
    h.kill(); h.wait()
    p = subprocess.run([PY, WRAP, '--lock', lock, '--bogus', '--', 'true'], stderr=subprocess.PIPE, env=env)
    ok(p.returncode == 2, 'wrapper refuses an unknown option')
    p = subprocess.run([PY, WRAP, '--lock', lock], stderr=subprocess.PIPE, env=env)
    ok(p.returncode == 2, 'wrapper refuses a missing command')
    for bad in (['--job'], ['-w'], ['-E'], ['--lock'], ['--job', '--', 'true'],
                ['-w', 'abc', '--', 'true'], ['-E', 'x', '--', 'true']):
        p = subprocess.run([PY, WRAP] + bad, stderr=subprocess.PIPE, text=True, env=env)
        ok(p.returncode == 2 and 'Traceback' not in p.stderr and 'cpulock:' in p.stderr,
           'wrapper refuses %r by name, no traceback' % (bad,))
    jj = os.path.join(d, 'jobs.json')
    json.dump({'jobs': [{'id': 'CRIT', 'priority': 'critical-path'}, {'id': 'NORM', 'priority': 'later'}]}, open(jj, 'w'))
    ok(cpulock.job_is_critical('CRIT', jj) and not cpulock.job_is_critical('NORM', jj), '--job reads register priority')
    try:
        cpulock.job_is_critical('NOPE', jj); ok(False, 'unknown job refused by name')
    except KeyError as e:
        ok('NOPE' in str(e), 'unknown job refused by name')
    # wrapper killed: child keeps the slot (fd passed), like flock(1)
    p = subprocess.Popen([PY, WRAP, '--lock', lock, '--', 'sleep', '1.5'], env=env)
    time.sleep(0.5); p.send_signal(signal.SIGKILL); p.wait()
    ok(wait_locked(lock, 0.5), 'wrapper SIGKILLed: the running child still holds the slot')
    time.sleep(2.5)
    ok(not wait_locked(lock, 0.3), '...and the slot frees when the child ends')
    # wrapper critical beats queued wrapper normals
    log = os.path.join(d, 'w.log')
    h = hold_lock(lock, 1.0); wait_locked(lock)
    ns = [subprocess.Popen([PY, WRAP, '--lock', lock, '--', 'sh', '-c', 'echo n >> %s; sleep 0.1' % log], env=env) for _ in range(2)]
    time.sleep(0.4)
    c = subprocess.Popen([PY, WRAP, '--lock', lock, '--critical', '--', 'sh', '-c', 'echo C >> %s; sleep 0.1' % log], env=env)
    for x in [h, c] + ns:
        x.wait(timeout=30)
    ok(order(log)[:1] == ['C'], 'wrapper --critical runs before queued wrapper normals (order %s)' % order(log))


def _fake_proc(d, entries):
    """entries: {pid: (exe_target or None, argv list)} -> fake /proc tree."""
    base = os.path.join(d, 'proc%d' % len(os.listdir(d)))
    os.makedirs(base)
    for pid, (exe, argv) in entries.items():
        os.makedirs(os.path.join(base, str(pid)))
        if exe:
            os.symlink(exe, os.path.join(base, str(pid), 'exe'))
        with open(os.path.join(base, str(pid), 'cmdline'), 'wb') as f:
            f.write(b'\0'.join(a.encode() for a in argv) + b'\0')
    open(os.path.join(base, 'uptime'), 'w').write('1 1\n')
    return base


def t_render_identity(d):
    """SYS-CPULOCK-NO-RENDER-NO-QUEUE: exe basename + render flags, never a mention."""
    B = os.path.expanduser('~/workspace/tools/blender-4.3.2/blender')
    cases = [
        ('blender -a', {11: (B, [B, '-b', 'x.blend', '-a'])}, True),
        ('blender -f 12', {12: (B, [B, '-b', 'x.blend', '-f', '12'])}, True),
        ('blender --render-anim', {13: (B, [B, '--render-anim'])}, True),
        ('blender --render-frame=3', {14: (B, [B, '--render-frame=3'])}, True),
        ('blender dump, no flags', {15: (B, [B, '-b', 'x.blend', '--python', 'dump.py'])}, False),
        ('flag after -- is script arg', {16: (B, [B, '--python', 's.py', '--', '-a'])}, False),
        ('shell naming blender render -a', {17: ('/bin/bash', ['bash', '-c', 'blender -a'])}, False),
        ('flock wrapper naming blender -a', {18: ('/usr/bin/flock', ['flock', 'blender.lock', B, '-a'])}, False),
        ('notblender -a', {19: ('/x/notblender', ['notblender', '-a'])}, False),
        ('blender.py -a', {20: ('/x/blender.py', ['blender.py', '-a'])}, False),
        ('argv0 blender -a, exe unreadable', {21: (None, ['blender', '-a'])}, True),
        ('argv0 merely containing blender', {22: (None, ['section-zero-blender', '-a'])}, False),
        ('deleted blender binary -a', {23: (B + ' (deleted)', ['blender', '-a'])}, True),
        ('empty cmdline (zombie)', {24: (B, [])}, False),
        ('-a as blend-name-like token only', {25: (B, [B, '-b', '-a.blend'])}, False),
    ]
    for name, entries, want in cases:
        got = bool(cpulock.render_processes(_fake_proc(d, entries), exclude_pid=-1))
        ok(got == want, 'render identity %-36s -> %s' % (name, got))
    ok(cpulock.render_processes(os.path.join(d, 'no-such-proc')) == [],
       'missing /proc: no renders, no raise')
    two = _fake_proc(d, {31: (B, [B, '-a']), 32: (B, [B, '-a'])})
    ok(cpulock.render_processes(two, exclude_pid=-1, pids=[32]) == [(32, B)],
       'pid filter judges only the listed pid')
    ok(cpulock.render_processes(two, exclude_pid=-1, pids=[]) == [],
       'empty pid filter -> empty, not whole /proc')
    # queue_needed: force values, refusal, fake-proc decision
    ok(cpulock.queue_needed(env={'SZ_CPULOCK_RENDER': '1'}) is True, 'SZ_CPULOCK_RENDER=1 forces queue')
    ok(cpulock.queue_needed(env={'SZ_CPULOCK_RENDER': '0'}) is False, 'SZ_CPULOCK_RENDER=0 forces no queue')
    for bad in ('yes', '', '2', 'true'):
        try:
            cpulock.queue_needed(env={'SZ_CPULOCK_RENDER': bad})
            ok(False, 'SZ_CPULOCK_RENDER=%r refused by name' % bad)
        except ValueError as e:
            ok('SZ_CPULOCK_RENDER' in str(e), 'SZ_CPULOCK_RENDER=%r refused by name' % bad)
    render = _fake_proc(d, {41: (B, [B, '-a'])})
    quiet = _fake_proc(d, {42: ('/bin/bash', ['bash'])})
    ok(cpulock.queue_needed(render, env={}) is True, 'fake proc with render -> queue')
    ok(cpulock.queue_needed(quiet, env={}) is False, 'fake proc without render -> no queue')


def t_no_render_no_queue(d):
    lock = os.path.join(d, 'nr.lock')
    env0 = dict(os.environ, SZ_CPULOCK_RENDER='0')
    h = hold_lock(lock, 3); wait_locked(lock)
    t = time.time()
    p = subprocess.run([PY, WRAP, '--lock', lock, '-w', '0.5', '-E', '125', '--', 'true'],
                       env=env0, stderr=subprocess.PIPE, text=True)
    ok(p.returncode == 0 and time.time() - t < 1.0,
       'no render: wrapper runs beside a held lock, no queue (rc %s)' % p.returncode)
    t = time.time()
    ps = [subprocess.Popen([PY, WRAP, '--lock', lock, '--', 'sleep', '1'], env=env0)
          for _ in range(2)]
    rcs = [x.wait(timeout=20) for x in ps]
    ok(rcs == [0, 0] and time.time() - t < 1.8,
       'no render: two sibling steps overlap (%.2fs)' % (time.time() - t))
    h.kill(); h.wait()
    p = subprocess.run([PY, WRAP, '--lock', lock, '--', 'sh', '-c', 'exit 7'],
                       env=env0, stderr=subprocess.PIPE, text=True)
    ok(p.returncode == 7, 'no render: child exit code still returned (7)')
    p = subprocess.run([PY, WRAP, '--lock', lock, '--', 'true'],
                       env=dict(os.environ, SZ_CPULOCK_RENDER='yes'),
                       stderr=subprocess.PIPE, text=True)
    ok(p.returncode == 2 and 'SZ_CPULOCK_RENDER' in p.stderr,
       'wrapper refuses SZ_CPULOCK_RENDER=yes by name, runs nothing')


def t_ci_uses_priority(d):
    """kit/ci.py's serial run_one must take the slot as a critical caller through cpulock."""
    import ast
    src = open(os.path.join(HERE, 'ci.py')).read()
    tree = ast.parse(src)
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)]
    crit = [c for c in calls if c.func.attr == 'acquire' and getattr(c.func.value, 'id', '') == 'cpulock'
            and any(k.arg == 'critical' and getattr(k.value, 'value', None) is True for k in c.keywords)]
    poll = [c for c in calls if c.func.attr == 'acquire_lock']
    ok(len(crit) >= 1 and not poll, 'ci.py acquires via cpulock.acquire(critical=True) x%d, no LOCK_NB poller call' % len(crit))
    sys.path.insert(0, HERE)
    import ci
    lock, log = os.path.join(d, 'ci.lock'), os.path.join(d, 'ci.log')
    stop = threading.Event(); ts = stream(lock, log, stop)
    time.sleep(0.5)
    budget = {'left': 10.0}
    rs = [ci.run_one(('kit', 'probe%d' % i, d, [PY, '-c', 'pass'], 30), dict(os.environ), serial=True,
                     lock_path=lock, lock_wait_max=10, budget=budget) for i in range(3)]
    stop.set()
    for t in ts:
        t.join(timeout=5)
    ok(all(r['verdict'] == 'PASS' for r in rs) and max(r['queue_s'] for r in rs) < 5,
       'ci.run_one serial x3 under a raw-flock stream: all run (queue %s)' % [r['queue_s'] for r in rs])


def main():
    with tempfile.TemporaryDirectory(prefix='cpulock-test-') as d:
        for t in (t_critical_beats_queued_normal, t_two_criticals_before_normals,
                  t_critical_not_starved_by_raw_stream, t_known_bad_poller_starves,
                  t_ci_style_not_starved_by_normal_wrappers, t_holder_dies, t_critical_waiter_dies,
                  t_prio_holder_killed_mid_wait, t_timeouts, t_thread_path, t_wrapper, t_render_identity, t_no_render_no_queue,
                  t_ci_uses_priority):
            try:
                t(d)
            except Exception as e:                      # a crashing test is a failure, named
                ok(False, '%s raised %r' % (t.__name__, e))
    print('cpulock: %d passed, %d failed' % (PASSES[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
