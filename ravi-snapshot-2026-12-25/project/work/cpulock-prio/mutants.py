"""Mutants for SYS-CPULOCK-PRIORITY. Each mutant edits a TEMP COPY (never the live files) and runs
the copied kit/test_cpulock.py; every mutant must make it fail."""
import os, shutil, subprocess, sys, tempfile

LIVE = os.path.expanduser('~/workspace/projects/section-zero-blender')
import sys as _s
MUT = [
    ('kit/cpulock.py', 'critical skips .prio registration',
     'if not _wait(pfd, fcntl.LOCK_SH, deadline):', 'if False:'),
    ('kit/cpulock.py', 'normal never yields to a critical waiter',
     'if _try(pfd, fcntl.LOCK_EX):              # no critical caller waiting', 'if True:'),
    ('kit/cpulock.py', 'timeout ignored',
     "deadline = None if max_wait is None else t0 + max(0.0, float(max_wait))", 'deadline = None'),
    ('kit/cpulock.py', 'main thread polls (no kernel wait queue)',
     'if threading.current_thread() is not threading.main_thread():', 'if True:'),
    ('kit/cpulock.py', "caller's SIGALRM handler not restored",
     '        signal.signal(signal.SIGALRM, old_handler)\n', '        pass\n'),
    ('kit/cpulock.py', 'job priority ignored',
     "return j.get('priority') == 'critical-path'", 'return False'),
    ('render-slot/cpulock', 'wrapper does not pass the fd to the child',
     'pass_fds=(fd,)', 'pass_fds=()'),
    ('kit/ci.py', 'ci.py back to the LOCK_NB poller',
     'fd, waited = cpulock.acquire(lock_path or CPU_LOCK, cap, critical=True)',
     'fd, waited = cs.acquire_lock(lock_path or CPU_LOCK, cap)'),
]


def copy_tree(dst):
    os.makedirs(os.path.join(dst, 'kit')); os.makedirs(os.path.join(dst, 'render-slot'))
    for f in ('cpulock.py', 'ci_snapshot.py', 'test_cpulock.py', 'ci.py'):
        shutil.copy(os.path.join(LIVE, 'kit', f), os.path.join(dst, 'kit', f))
    shutil.copy(os.path.join(LIVE, 'render-slot', 'cpulock'), os.path.join(dst, 'render-slot', 'cpulock'))


def main():
    killed = 0
    with tempfile.TemporaryDirectory(prefix='cpulock-mut-') as base:
        d0 = os.path.join(base, 'clean'); copy_tree(d0)
        rc = subprocess.run([sys.executable, os.path.join(d0, 'kit', 'test_cpulock.py')],
                            capture_output=True, text=True, timeout=300).returncode
        print('unmutated copy: rc', rc)
        if rc != 0:
            return 2
        for i, (f, name, old, new) in enumerate(MUT):
            if len(_s.argv) > 1 and int(_s.argv[1]) != i: continue
            d = os.path.join(base, 'm%d' % i); copy_tree(d)
            p = os.path.join(d, f); s = open(p).read()
            assert s.count(old) == 1, 'mutant anchor not unique: %s' % name
            open(p, 'w').write(s.replace(old, new))
            try:
                r = subprocess.run([sys.executable, os.path.join(d, 'kit', 'test_cpulock.py')],
                                   capture_output=True, text=True, timeout=150)
            except subprocess.TimeoutExpired:
                killed += 1
                print('KILLED  %s  (test hung: the mutant never returns)' % name)
                continue
            fails = [l for l in r.stdout.splitlines() if l.startswith('FAIL')]
            k = r.returncode != 0
            killed += k
            print('%s %s  (%s)' % ('KILLED ' if k else 'SURVIVED', name, fails[0][:90] if fails else '-'))
    print('mutants killed %d/%d' % (killed, len(MUT)))
    return 0 if killed == len(MUT) else 1


if __name__ == '__main__':
    sys.exit(main())
