"""Probe for SYS-CPULOCK-NO-RENDER-NO-QUEUE. Run from PROJ:
python3 work/sys-cpulock-no-render-no-queue/probe.py
Before the fix (pre/ wrapper): a heavy step queues behind a sibling holder
even with no render running -- the known-bad. After: no render = no queue;
planted render identity (compiled sleeper named blender, -a) = queues and
yields to critical; a cmdline merely naming blender/render = no queue.
Hermetic except the planted-process cases, which judge only wrapper
behaviour while the plant is alive (a real render would also queue, so the
no-queue cases force SZ_CPULOCK_RENDER=0 or check no real render first).
"""
import os, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
WRAP = os.path.join(ROOT, 'render-slot', 'cpulock')
PY = sys.executable
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import cpulock  # noqa: E402

FAILS, PASSES = [], [0]


def ok(cond, name):
    PASSES[0] += bool(cond)
    if not cond:
        FAILS.append(name)
    print(('PASS ' if cond else 'FAIL ') + name)


def hold(lock, secs):
    p = subprocess.Popen([PY, '-c',
                          'import fcntl,os,sys,time;fd=os.open(sys.argv[1],os.O_RDWR|os.O_CREAT);'
                          'fcntl.flock(fd,fcntl.LOCK_EX);print("HELD",flush=True);time.sleep(float(sys.argv[2]))',
                          lock, str(secs)], stdout=subprocess.PIPE, text=True)
    assert p.stdout.readline().strip() == 'HELD'
    return p


def wrap(lock, args, env_extra=None, timeout=20):
    env = dict(os.environ)
    env.pop('SZ_CPULOCK_RENDER', None)
    if env_extra:
        env.update(env_extra)
    t = time.time()
    p = subprocess.run([PY, WRAP, '--lock', lock] + args, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                       timeout=timeout)
    return p, time.time() - t


def main():
    with tempfile.TemporaryDirectory(prefix='cpulock-probe-') as d:
        lock = os.path.join(d, 'cpu.lock')
        # 1. sibling holder, forced no-render: step starts at once, no queue
        h = hold(lock, 3)
        p, el = wrap(lock, ['-w', '0.5', '-E', '125', '--', 'true'],
                     {'SZ_CPULOCK_RENDER': '0'})
        ok(p.returncode == 0 and el < 1.0,
           'no render: step runs beside sibling holder, no queue (rc %s, %.2fs)'
           % (p.returncode, el))
        # 2. two sibling heavy steps overlap (concurrent, not serialised)
        t = time.time()
        ps = [subprocess.Popen([PY, WRAP, '--lock', lock, '--', 'sleep', '1'],
                               env=dict(os.environ, SZ_CPULOCK_RENDER='0'))
              for _ in range(2)]
        rcs = [x.wait(timeout=20) for x in ps]
        el = time.time() - t
        ok(rcs == [0, 0] and el < 1.8,
           'no render: two sibling steps overlap (%.2fs for two 1s sleeps)' % el)
        h.kill(); h.wait()
        # 3. forced render: queue unchanged (timeout honoured, exit code)
        h = hold(lock, 3)
        p, el = wrap(lock, ['-w', '0.5', '-E', '125', '--', 'true'],
                     {'SZ_CPULOCK_RENDER': '1'})
        ok(p.returncode == 125 and 0.4 <= el < 2.0,
           'render forced: step queues behind holder, -w honoured (rc %s, %.2fs)'
           % (p.returncode, el))
        h.kill(); h.wait()
        # 4. bad override refused by name, nothing run
        p, el = wrap(lock, ['--', 'true'], {'SZ_CPULOCK_RENDER': 'yes'})
        ok(p.returncode == 2 and 'SZ_CPULOCK_RENDER' in p.stderr,
           'SZ_CPULOCK_RENDER=yes refused by name (rc %s)' % p.returncode)
        # 5. planted render identity: compiled sleeper named blender with -a
        src = os.path.join(d, 'sleeper.c')
        open(src, 'w').write('#include <unistd.h>\nint main(){sleep(30);return 0;}\n')
        exe = os.path.join(d, 'blender')
        subprocess.run(['cc', '-o', exe, src], check=True)
        plant = subprocess.Popen([exe, '-b', 'scene.blend', '-a'])
        time.sleep(0.3)
        try:
            found = cpulock.render_processes(pids=[plant.pid])
            ok(found == [(plant.pid, exe)],
               'planted blender -a is a render process (%s)' % (found,))
            h = hold(lock, 3)
            p, el = wrap(lock, ['-w', '0.5', '-E', '125', '--', 'true'])
            ok(p.returncode == 125,
               'planted render running: wrapper queues (rc %s)' % p.returncode)
            h.kill(); h.wait()
            # critical still beats queued normal while render plant alive
            log = os.path.join(d, 'order.log')
            h = hold(lock, 1.0)
            ns = [subprocess.Popen([PY, WRAP, '--lock', lock, '--', 'sh', '-c',
                                    'echo n >> %s; sleep 0.1' % log])
                  for _ in range(2)]
            time.sleep(0.4)
            c = subprocess.Popen([PY, WRAP, '--lock', lock, '--critical', '--',
                                  'sh', '-c', 'echo C >> %s; sleep 0.1' % log])
            for x in [h, c] + ns:
                x.wait(timeout=30)
            order = open(log).read().split()
            ok(order[:1] == ['C'],
               'planted render: critical beats queued normals (order %s)' % order)
        finally:
            plant.kill(); plant.wait()
        # 6. cmdline merely naming blender/render: not a render, no queue
        mention = subprocess.Popen(
            ['bash', '-c', 'echo blender render -a; sleep 5'])
        time.sleep(0.3)
        try:
            ok(cpulock.render_processes(pids=[mention.pid]) == [],
               'shell naming blender/render/-a is not a render process')
            if not cpulock.render_processes():
                h = hold(lock, 3)
                p, el = wrap(lock, ['-w', '0.5', '-E', '125', '--', 'true'])
                ok(p.returncode == 0 and el < 1.0,
                   'mention only, no real render: wrapper does not queue (rc %s)'
                   % p.returncode)
                h.kill(); h.wait()
            else:
                print('SKIP mention-no-queue: a real render is running')
        finally:
            mention.kill(); mention.wait()
        # 7. blender without render flags (dump/session): not a render
        plant = subprocess.Popen([exe, '-b', 'scene.blend', '--python', 'dump.py'])
        time.sleep(0.3)
        try:
            ok(cpulock.render_processes(pids=[plant.pid]) == [],
               'blender --python dump.py (no render flags) is not a render')
        finally:
            plant.kill(); plant.wait()
    print('probe: %d passed, %d failed' % (PASSES[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
