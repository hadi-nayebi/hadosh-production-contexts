"""Tests for kit/ci.py render detection + serial lock (SYS-CI-RENDER-DETECT, SYS-CI-LOCK-STARVATION).

Known-bad (must fail): the Dec 25 2026 detector, any cmdline containing "blender" and "render" --
every worker shell `cd ~/workspace/projects/section-zero-blender && flock render-slot/cpu.lock ...`
matched, CI went serial with no Blender running, 26 of 28 film checks never ran.

HERMETIC (SYS-CI-RENDER-DETECT-REDESIGN, Dec 25 2026, after two rejected rounds): this is a film-tier
check that runs exactly while a real Blender may be running (CI goes serial then). So no case may
assert a fact about the whole machine: real-process cases judge only the pids they spawned
(blender_processes(pids=...)), every other case uses a fake /proc tree and temp lock files, and
SZ_CI_SERIAL / ci.BLENDER_LOCK are pinned for the duration. main() runs every case twice: once on
the machine as found, once with a FOREIGN blender-named process alive, the default blender.lock
path pointed at a held temp lock, and a niced CPU burner; every case must pass both times.
Known-bad kept live: the round-2 global assertion `blender_processes() == []` must be False
under the plant (proves the plant is visible and the old test would have failed).
"""
import os, subprocess, sys, tempfile, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import ci        # noqa: E402
import cpulock   # noqa: E402

PY = sys.executable
FAILS, PASSES = [], [0]


def ok(cond, name):
    PASSES[0] += bool(cond)
    if not cond:
        FAILS.append(name)
    print(('PASS ' if cond else 'FAIL ') + name)


def old_detector(cmds):
    """the replaced substring test, kept as the known-bad"""
    return any('blender' in c and (' -a' in c or 'render_full' in c or 'render' in c.split('--python')[-1])
               for c in cmds)


def t_real_processes(d):
    """live processes, real /proc: worker shell naming the project, python under the project,
    flock on cpu.lock, a binary named blender, a binary named notblender."""
    os.makedirs(os.path.join(d, 'render-slot'))
    lock = os.path.join(d, 'render-slot', 'cpu.lock')
    procs = [
        subprocess.Popen(['bash', '-c',
                          'cd %s && flock %s sleep 6; echo done' % (ROOT, lock)]),
        subprocess.Popen([PY, '-c', 'import time; time.sleep(6)'], cwd=ROOT),
        subprocess.Popen(['flock', lock, 'sleep', '6']),
    ]
    time.sleep(0.8)
    cmds = []
    for p in procs:
        try:
            cmds.append(open('/proc/%d/cmdline' % p.pid, 'rb').read().decode('utf-8', 'replace'))
        except OSError:
            pass
    ok(old_detector(cmds), 'KNOWN-BAD: old substring detector fires on worker shells (no Blender)')
    mine = [p.pid for p in procs]
    got = ci.blender_processes(pids=mine)
    ok(got == [], 'spawned shell/python/flock (no Blender among them): none counted (%s)' % got)
    for p in procs:
        p.kill()
    # a process whose executable IS named blender (copy of sleep; never the real 149 MB binary)
    import shutil
    for name, want in (('blender', True), ('notblender', False), ('blender-4.3.2', False)):
        exe = os.path.join(d, name)
        shutil.copy('/bin/sleep', exe)
        p = subprocess.Popen([exe, '6'])
        time.sleep(0.3)
        found = ci.blender_processes(pids=[p.pid])
        ok(bool(found) == want, 'exe basename %r -> %s (%s)' % (name, 'detected' if want else 'ignored', found))
        p.kill(); p.wait()
    # an exited pid and a zombie are not Blender (the pid filter must not count stale entries)
    z = subprocess.Popen([os.path.join(d, 'blender'), '0.01'])
    os.waitid(os.P_PID, z.pid, os.WEXITED | os.WNOWAIT)   # exited, NOT reaped -> zombie (no sleep race)
    ok(ci.blender_processes(pids=[z.pid]) == [], 'zombie blender-named child not counted')
    z.wait()
    ok(ci.blender_processes(pids=[z.pid]) == [], 'exited (reaped) pid not counted')
    exe = os.path.join(d, 'blender')
    p = subprocess.Popen([exe, '6'])
    time.sleep(0.3)
    before = ci.blender_processes(pids=[p.pid])
    os.unlink(exe)
    time.sleep(0.2)
    after = ci.blender_processes(pids=[p.pid])
    ok(bool(before) and bool(after),
       'real unlink while running: counted before %s and after %s' % (before, after))
    p.kill(); p.wait()


def hold_lock(lock, secs):
    """a foreign process holding flock(2) on lock; returns only once the lock IS held (it prints
    HELD after flock returns), never after a fixed sleep: under CPU load (a real render) a sleep
    race let CI take the lock first (seen in this redesign's own loaded runs)."""
    h = subprocess.Popen([PY, '-c', 'import fcntl,os,sys,time;fd=os.open(%r,os.O_RDWR|os.O_CREAT);'
                          'fcntl.flock(fd,fcntl.LOCK_EX);print("HELD",flush=True);time.sleep(%d)'
                          % (lock, secs)], stdout=subprocess.PIPE, text=True)
    line = h.stdout.readline()
    if line.strip() != 'HELD':
        h.kill(); h.wait()
        raise RuntimeError('lock holder never reported HELD (%r)' % line)
    return h


def fake_proc(d, entries):
    """entries: {pid: (exe_target or None, argv0)} -> a fake /proc tree"""
    base = os.path.join(d, 'proc%d' % len(os.listdir(d)))
    os.makedirs(base)
    for pid, (exe, argv0) in entries.items():
        os.makedirs(os.path.join(base, str(pid)))
        if exe:
            os.symlink(exe, os.path.join(base, str(pid), 'exe'))
        with open(os.path.join(base, str(pid), 'cmdline'), 'wb') as f:
            f.write(argv0.encode() + b'\0-b\0scene.blend\0-a\0')
    open(os.path.join(base, 'uptime'), 'w').write('1 1\n')     # non-pid entry
    return base


def t_process_kinds(d):
    B = os.path.expanduser('~/workspace/tools/blender-4.3.2/blender')
    cases = [
        ('shell naming project + cpu.lock', {11: ('/bin/bash', 'bash')}, False),
        ('flock on cpu.lock', {12: ('/usr/bin/flock', 'flock')}, False),
        ('python under project', {13: ('/usr/bin/python3.12', 'python3')}, False),
        ('blender -b --python dump', {14: (B, B)}, True),
        ('blender -a render', {15: (B, 'blender')}, True),
        ('blender via argv0 only (exe unreadable)', {16: (None, 'blender')}, True),
        ('argv0 path to blender (exe unreadable)', {17: (None, B)}, True),
        ('argv0 merely containing blender', {18: (None, 'section-zero-blender-run')}, False),
        ('exe named blender.py', {19: ('/x/blender.py', 'blender.py')}, False),
        ('deleted blender binary', {20: (B + ' (deleted)', 'blender')}, True),
        ('deleted notblender binary', {22: ('/x/notblender (deleted)', 'notblender')}, False),
        ('exe with (deleted) not as suffix', {23: ('/x/blender (deleted)2', 'x')}, False),
    ]
    for name, entries, want in cases:
        got = bool(ci.blender_processes(fake_proc(d, entries), exclude_pid=-1))
        ok(got == want, 'process kind %-42s -> %s' % (name, got))
    ok(ci.blender_processes(os.path.join(d, 'no-such-proc')) == [], 'missing /proc: empty, no raise')
    two = fake_proc(d, {31: (B, 'blender'), 32: (B, 'blender')})
    ok(ci.blender_processes(two, exclude_pid=-1, pids=[32]) == [(32, B)],
       'pid filter judges only the listed pid (31 ignored)')
    ok(ci.blender_processes(two, exclude_pid=-1, pids=[]) == [], 'empty pid filter -> empty, not whole /proc')
    ok(ci.blender_processes(two, exclude_pid=-1) == [(31, B), (32, B)], 'no filter -> every pid (production path)')


def t_blender_lock_and_force(d):
    lock = os.path.join(d, 'blender.lock')
    empty = fake_proc(d, {21: ('/bin/bash', 'bash')})
    ok(ci.blender_render_running(empty, lock) is False, 'blender.lock free + no Blender -> not serial')
    h = hold_lock(lock, 10)
    ok(ci.blender_render_running(empty, lock) is True, 'blender.lock held -> serial')
    h.kill(); h.wait()
    time.sleep(0.2)
    ok(ci.blender_render_running(empty, lock) is False, 'blender.lock released -> not serial')
    for val, want in (('1', True), ('0', False)):
        os.environ['SZ_CI_SERIAL'] = val
        ok(ci.blender_render_running(empty, lock) is want, 'SZ_CI_SERIAL=%s -> %s' % (val, want))
    for val in ('yes', '', '2', 'true'):
        os.environ['SZ_CI_SERIAL'] = val
        try:
            ci.blender_render_running(empty, lock)
            ok(False, 'SZ_CI_SERIAL=%r refused by name' % val)
        except ValueError as e:
            ok('SZ_CI_SERIAL' in str(e), 'SZ_CI_SERIAL=%r refused by name (%s)' % (val, e))
    del os.environ['SZ_CI_SERIAL']


def fake_checks(d, n=4):
    return [('kit', 'probe%d' % i, d, [PY, '-c', 'import time; time.sleep(0.1)'], 30) for i in range(n)]


def run_serial(d, lock, wait):
    return ci.run(suites=('kit',), checks=fake_checks(d), serial=True, snapshot=False,
                  lock_path=lock, lock_wait_max=wait, hashes_fn=lambda: {}, discovery_fn=lambda: [],
                  live_literal_fn=lambda: [])


def t_serial_one_wait(d):
    """3 workers alternately holding cpu.lock for short probes: CI waits ONCE, then runs all checks
    back to back (SYS-CI-LOCK-STARVATION known-bad)."""
    lock = os.path.join(d, 'cpu2.lock')
    stop = threading.Event()
    starts = []

    def probe():
        while not stop.is_set():
            fd, _ = cpulock.acquire(lock, 30)          # normal caller, like a worker probe
            starts.append(time.time())
            time.sleep(0.25)
            cpulock.release(fd)
    ts = [threading.Thread(target=probe, daemon=True) for _ in range(3)]
    for t in ts:
        t.start()
    time.sleep(0.5)
    t0 = time.time()
    rep = run_serial(d, lock, 20)
    wall = time.time() - t0
    stop.set()
    for t in ts:
        t.join(timeout=5)
    ok(rep['verdict'] == 'PASS' and rep['passed'] == 4,
       'serial under probe traffic: all 4 checks ran (%s)' % rep['verdict'])
    ok(rep['queue_s'] < 2.0 and wall < 4.0,
       'one wait only: queue %.2fs wall %.2fs (per-check queueing would re-queue 4 times)'
       % (rep['queue_s'], wall))
    ok(rep.get('lock_waited_behind') is not None, 'holders waited behind are named: %s' % rep.get('lock_waited_behind'))


def t_serial_budget_fails_fast(d):
    lock = os.path.join(d, 'cpu3.lock')
    h = hold_lock(lock, 10)
    t0 = time.time()
    rep = run_serial(d, lock, 1.0)
    wall = time.time() - t0
    h.kill(); h.wait()
    rs = rep['results']
    ok(rep['verdict'] == 'FAIL' and all(r['rc'] == 125 and 'LOCK WAIT' in r['tail'][-1] for r in rs),
       'lock held past budget: every check FAIL rc125 named, none run')
    ok(0.9 <= rep['queue_s'] < 1.5 and wall < 2.5,
       'fails fast after one budget: queue %.2fs wall %.2fs' % (rep['queue_s'], wall))
    ok(any(str(h.pid) in str(x) for x in rep.get('lock_waited_behind') or []),
       'the holder pid is named (%s)' % rep.get('lock_waited_behind'))


class Plant:
    """Adverse live state for the second pass: a FOREIGN blender-named process (copy of /bin/sleep),
    ci.BLENDER_LOCK pointed at a temp lock held by a foreign process, and a nice-15 CPU burner
    (a real render competing for the CPU while CI is serial)."""

    def __init__(self, d):
        import shutil
        self.dir = os.path.join(d, 'foreign')
        os.makedirs(self.dir)
        exe = os.path.join(self.dir, 'blender')
        shutil.copy('/bin/sleep', exe)
        self.lock = os.path.join(self.dir, 'blender.lock')
        self.procs = [
            subprocess.Popen([exe, '600']),
            hold_lock(self.lock, 600),
            subprocess.Popen(['nice', '-n', '15', PY, '-c', 'while True: pass']),
        ]
        self.blender_pid = self.procs[0].pid
        self.saved_lock = ci.BLENDER_LOCK
        ci.BLENDER_LOCK = self.lock
        time.sleep(0.6)

    def close(self):
        ci.BLENDER_LOCK = self.saved_lock
        for p in self.procs:
            p.kill()
            p.wait()


def t_plant_visible(plant):
    """the plant must really be the adverse state, else pass 2 proves nothing"""
    glob = ci.blender_processes()
    ok(any(pid == plant.blender_pid for pid, _ in glob),
       'plant: foreign blender visible to the production (unfiltered) path')
    ok(ci._lock_held(ci.BLENDER_LOCK), 'plant: default blender.lock path is held')
    ok(not (glob == []),
       'KNOWN-BAD: round-2 global assertion blender_processes()==[] is False under the plant')


def run_cases(d, label):
    print('--- pass: %s' % label)
    for t in (t_real_processes, t_process_kinds, t_blender_lock_and_force,
              t_serial_one_wait, t_serial_budget_fails_fast):
        sub = os.path.join(d, label + '-' + t.__name__)
        os.makedirs(sub)
        try:
            t(sub)
        except Exception as e:
            ok(False, '%s %s raised %r' % (label, t.__name__, e))


def main():
    saved = os.environ.pop('SZ_CI_SERIAL', None)   # an inherited value must not decide any case
    try:
        with tempfile.TemporaryDirectory(prefix='ci-detect-test-') as d:
            run_cases(d, 'as-found')
            plant = Plant(d)
            try:
                t_plant_visible(plant)
                run_cases(d, 'planted')
            finally:
                plant.close()
    finally:
        if saved is not None:
            os.environ['SZ_CI_SERIAL'] = saved
    print('ci render-detect + serial lock: %d passed, %d failed' % (PASSES[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
