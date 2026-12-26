"""Priority acquisition of render-slot/cpu.lock (SYS-CPULOCK-PRIORITY, Dec 25 2026).

Measured problem (19:47-20:11 Dec 25): cpu.lock was plain flock, first come with no priority.
Non-critical census/test suites took it while critical-path jobs waited 7-9 min, and kit/ci.py
polled it with LOCK_NB every 0.25 s; a blocking `flock` waiter is woken by the kernel the instant
the lock frees, so the poller lost every handoff (13 s CPU in 30 min; 26 of 28 film checks never
ran because the lock-wait budget expired).

Mechanism (two files, plain flock(2), released by the kernel when a process dies, so no stale state):
  <lock>        the CPU slot itself (the same file `flock <lock> cmd` takes; old callers keep working)
  <lock>.prio   "a critical caller is waiting": every waiting critical caller holds LOCK_SH on it

  critical:      LOCK_SH on .prio, then a BLOCKING LOCK_EX on <lock> (in the kernel wait queue,
                 never polling); drop .prio once the slot is held.
  non-critical:  BLOCKING LOCK_EX on <lock>; once held, try LOCK_EX|LOCK_NB on .prio. If that fails
                 a critical caller is waiting: release the slot at once, block on LOCK_EX .prio
                 until no critical caller waits, drop it, and start again. So a non-critical caller
                 never runs while a critical waiter exists, and it never holds .prio while waiting.

No preemption: a holder (critical or not) keeps the slot until it finishes. Callers that still use
raw `flock <lock> cmd` are non-critical but cannot yield; they race fairly with critical waiters
(both blocking) instead of starving them. Migrate them to render-slot/cpulock.

acquire() returns (fd, waited_s); fd None = wait bound exceeded. Release with release(fd) (same as
ci_snapshot.release_lock: unlock + close). max_wait 0 = one non-blocking try.
"""
import errno, fcntl, os, signal, threading, time

BUSY = (errno.EAGAIN, errno.EACCES, errno.EWOULDBLOCK)


class _Expired(Exception):
    pass


def prio_path(lock_path):
    return lock_path + '.prio'


def _try(fd, op):
    try:
        fcntl.flock(fd, op | fcntl.LOCK_NB)
        return True
    except OSError as e:
        if e.errno in BUSY:
            return False
        raise


def _wait(fd, op, deadline, poll=0.01):
    """Blocking flock(fd, op) until deadline (epoch s; None = forever). True = got it.
    Main thread: a real blocking flock (kernel wait queue) bounded by an ITIMER_REAL alarm.
    Other threads cannot take signals, so they fall back to a 10 ms poll (documented limit)."""
    if _try(fd, op):
        return True
    if deadline is not None and time.time() >= deadline:
        return False
    if threading.current_thread() is not threading.main_thread():
        while deadline is None or time.time() < deadline:
            if _try(fd, op):
                return True
            time.sleep(poll)
        return _try(fd, op)
    if deadline is None:
        fcntl.flock(fd, op)
        return True

    def _alarm(signum, frame):
        raise _Expired()

    old_handler = signal.signal(signal.SIGALRM, _alarm)
    old_timer = signal.setitimer(signal.ITIMER_REAL, 0)
    try:
        left = deadline - time.time()
        if left <= 0:
            return _try(fd, op)
        signal.setitimer(signal.ITIMER_REAL, left)
        try:
            fcntl.flock(fd, op)
            return True
        except _Expired:
            return _try(fd, op)
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
    finally:
        signal.signal(signal.SIGALRM, old_handler)
        if old_timer[0] > 0:          # restore a caller's pending alarm (approximately)
            signal.setitimer(signal.ITIMER_REAL, max(0.001, old_timer[0]), old_timer[1])


def _open(path):
    return os.open(path, os.O_RDWR | os.O_CREAT | os.O_CLOEXEC, 0o664)


def acquire(lock_path, max_wait=None, critical=False):
    """Take the CPU slot. Returns (fd or None, waited_s)."""
    t0 = time.time()
    deadline = None if max_wait is None else t0 + max(0.0, float(max_wait))
    pfd = _open(prio_path(lock_path))
    fd = _open(lock_path)
    try:
        if critical:
            if not _wait(pfd, fcntl.LOCK_SH, deadline):
                os.close(fd)
                return None, time.time() - t0
            if not _wait(fd, fcntl.LOCK_EX, deadline):
                os.close(fd)
                return None, time.time() - t0
            return fd, time.time() - t0              # pfd closed below = SH dropped
        while True:
            if not _wait(fd, fcntl.LOCK_EX, deadline):
                os.close(fd)
                return None, time.time() - t0
            if _try(pfd, fcntl.LOCK_EX):              # no critical caller waiting
                fcntl.flock(pfd, fcntl.LOCK_UN)
                return fd, time.time() - t0
            fcntl.flock(fd, fcntl.LOCK_UN)            # yield the slot to the critical waiter
            if not _wait(pfd, fcntl.LOCK_EX, deadline):
                os.close(fd)
                return None, time.time() - t0
            fcntl.flock(pfd, fcntl.LOCK_UN)
    except BaseException:
        try:
            os.close(fd)
        except OSError:
            pass
        raise
    finally:
        os.close(pfd)


def release(fd):
    if fd is not None:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def holders(lock_path, proc='/proc'):
    """['pid exe', ...] of processes with lock_path open (the people a waiter is waiting behind;
    flock(2) gives no holder list, /proc/<pid>/fd does). Best effort, sorted by pid."""
    try:
        target = os.path.realpath(lock_path)
        ino = os.stat(target).st_ino
    except OSError:
        return []
    out = []
    for pid in os.listdir(proc) if os.path.isdir(proc) else []:
        if not pid.isdigit() or int(pid) == os.getpid():
            continue
        try:
            fds = os.listdir(os.path.join(proc, pid, 'fd'))
        except OSError:
            continue
        for fd in fds:
            try:
                if os.stat(os.path.join(proc, pid, 'fd', fd)).st_ino == ino:
                    exe = os.path.basename(os.readlink(os.path.join(proc, pid, 'exe')))
                    out.append('%s %s' % (pid, exe))
                    break
            except OSError:
                continue
    return sorted(out, key=lambda s: int(s.split()[0]))


def job_is_critical(job_id, jobs_json=None):
    """True when the register marks job_id priority 'critical-path'. Unknown job = refused by name."""
    import json
    jobs_json = jobs_json or os.path.expanduser(
        '~/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json')
    with open(jobs_json, encoding='utf-8') as f:
        jobs = json.load(f).get('jobs', [])
    for j in jobs:
        if j.get('id') == job_id:
            return j.get('priority') == 'critical-path'
    raise KeyError('cpulock: job %r not in the register' % job_id)
