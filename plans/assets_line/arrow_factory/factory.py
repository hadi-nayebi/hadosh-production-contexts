#!/usr/bin/env python3
"""Arrow factory front door (plain python). Builders never call Blender directly for factory work.

  factory.py submit <spec.json> [--prio P]   validate + copy into jobs/<prio>/ ; starts that priority's runner if none
  factory.py status                          pending specs, frames done, runners, cache size
  factory.py runner <prio>                   (internal) holds one blender_lock ticket per priority and loops the
                                             persistent worker until its job dir is empty (re-queues after a yield)
  factory.py ensure                          start a runner for every priority with pending specs and none alive
                                             (reboot keep-alive, called by pusher_supervise.sh; never touches a live runner)
  factory.py selftest                        pure-python tests (spec, camera, reveal, cache key, yield) incl. planted cases

One runner per priority (flock jobs/<prio>/runner.lock), so at most three factory tickets ever sit in the queue,
each draining many specs/frames for ONE Blender start, instead of one ticket + one Blender start per beat.
"""
import sys, os, json, time, shutil, subprocess, fcntl, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import factory_spec as FSP
LOCK = os.path.join(os.path.dirname(HERE), 'blender_lock.py')
BL = os.path.expanduser('~/workspace/tools/blender-4.2.23-linux-x64/blender')
JOBS = os.path.join(HERE, 'jobs')

def jobdir(prio, root=None):
    d = os.path.join(root or JOBS, prio); os.makedirs(os.path.join(d, 'done'), exist_ok=True); return d

def runner_alive(prio, root=None):
    fd = os.open(os.path.join(jobdir(prio, root), 'runner.lock'), os.O_RDWR | os.O_CREAT, 0o664)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB); fcntl.flock(fd, fcntl.LOCK_UN); return False
    except BlockingIOError:
        return True
    finally:
        os.close(fd)

def submit(path, prio=None):
    spec = json.load(open(path)); prio = prio or spec.get('prio', 'asset'); spec['prio'] = prio
    errs = FSP.validate(spec)
    if errs: sys.exit('REFUSED: ' + '; '.join(errs))
    spec['out'] = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(path)), spec['out'])) if not os.path.isabs(spec['out']) else spec['out']
    # relative card images resolve against the submitter's dir: copy nothing, rewrite to absolute
    for o in spec['objects']:
        if o.get('kind') == 'card' and not os.path.isabs(o['image']):
            o['image'] = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(path)), o['image']))
    d = jobdir(prio); dst = os.path.join(d, '%.3f-%s.json' % (time.time(), spec['name']))
    json.dump(spec, open(dst, 'w'), indent=1)
    print('QUEUED', dst, '(%d frames)' % len(FSP.frame_list(spec['frames'])))
    if not runner_alive(prio):
        start_runner(prio)
        print('RUNNER started for', prio)
    else:
        print('RUNNER already active for', prio, '- spec joins its queue')

def start_runner(prio, root=None):
    d = jobdir(prio, root); lg = open(os.path.join(d, 'runner.log'), 'a')
    subprocess.Popen([sys.executable, os.path.abspath(__file__), 'runner', prio], stdout=lg, stderr=subprocess.STDOUT,
                     start_new_session=True, stdin=subprocess.DEVNULL, close_fds=True)

def pending_specs(prio, root=None):
    d = jobdir(prio, root)
    return sorted(p for p in glob.glob(os.path.join(d, '*.json')) if not p.endswith('.progress.json'))

# RUNNER-HEALTH 2026-12-20 (~11:25 EST): after the ~09:15 EST VM reboot the beat-fix runner was dead with 6 specs
# pending until the U3 arrows owner restarted it by hand (~10:2x). Root cause: a runner is only ever started by
# `submit`; a reboot kills it and nothing restarts it, because no supervisor knew it existed (the ager got a
# keep-alive line in pusher_supervise.sh, the runner did not). `ensure` is that keep-alive: for every priority with
# pending specs and no live runner (runner.lock not held) it starts one. It never touches a live runner, so it can
# never interrupt a render. A runner that stopped on 3 consecutive worker crashes writes STOPPED and is NOT
# restarted (that is a real fault for a human, a restart loop would hide it); `ensure` reports it every call.
def ensure(root=None, start=None, log=True):
    start = start or start_runner
    out = []
    for prio in ('hadi-gate', 'beat-fix', 'asset'):
        n = len(pending_specs(prio, root))
        if not n:
            continue
        if runner_alive(prio, root):
            out.append((prio, 'alive', n)); continue
        if os.path.exists(os.path.join(jobdir(prio, root), 'STOPPED')):
            out.append((prio, 'STOPPED', n)); continue
        start(prio, root)
        out.append((prio, 'started', n))
        if log:
            open(os.path.join(jobdir(prio, root), 'runner.log'), 'a').write(
                '%s ensure: no live runner with %d spec(s) pending -> runner started\n' % (time.strftime('%F %T'), n))
    return out

def runner(prio):
    d = jobdir(prio); fd = os.open(os.path.join(d, 'runner.lock'), os.O_RDWR | os.O_CREAT, 0o664)
    try: fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError: print('runner already active'); return
    while [p for p in glob.glob(os.path.join(d, '*.json')) if not p.endswith('.progress.json')]:
        rc = subprocess.call([sys.executable, LOCK, 'run', 'factory-' + prio, '--prio', prio, '--',
                              BL, '-b', '--disable-autoexec', '--python', os.path.join(HERE, 'factory_worker.py'), '--', d, prio])
        print(time.strftime('%F %T'), 'worker exit', rc, flush=True)
        if rc not in (0, 75):
            time.sleep(30)   # crash: back off, the spec stays queued; three crashes in a row -> stop and leave it for a human
            fails = getattr(runner, '_f', 0) + 1; runner._f = fails
            if fails >= 3:
                print('STOP: worker failed 3x, see worker.jsonl')
                open(os.path.join(d, 'STOPPED'), 'w').write('%s worker failed 3x; remove this file after fixing to let '
                                                            'factory.py ensure restart the runner\n' % time.strftime('%F %T'))
                break
        else:
            runner._f = 0

def status():
    for prio in ('hadi-gate', 'beat-fix', 'asset'):
        d = jobdir(prio); specs = sorted(p for p in glob.glob(os.path.join(d, '*.json')) if not p.endswith('.progress.json'))
        print('%-9s runner %s, %d spec(s) pending' % (prio, 'ACTIVE' if runner_alive(prio) else 'idle', len(specs)))
        for p in specs:
            s = json.load(open(p)); n = len(FSP.frame_list(s['frames']))
            pr = p + '.progress.json'; k = len(json.load(open(pr))['done']) if os.path.exists(pr) else 0
            print('   %s  %d/%d frames' % (s['name'], k, n))
    c = glob.glob(os.path.join(HERE, 'cache', '*.png')); print('cache: %d frames, %.1f MB' % (len(c), sum(os.path.getsize(x) for x in c) / 1e6))

def selftest():
    import tempfile, math
    ok = lambda c, m: (_ for _ in ()).throw(AssertionError(m)) if not c else None
    base = {'name': 't', 'out': '/tmp/x', 'frames': [0, 10], 'camera': {'keys': [{'f': 0, 'eye': [0, 0, 0], 'target': [0, 1, 0]},
            {'f': 10, 'eye': [0, 100, 0], 'target': [0, 101, 0]}]}, 'objects': [{'id': 'a', 'kind': 'arrow', 'pts': [[0, 0, 0], [0, 1000, 0]]}]}
    ok(FSP.validate(base) == [], 'valid spec refused')
    bad = json.loads(json.dumps(base)); bad['render'] = {'samples': 128}; ok(any('64' in e for e in FSP.validate(bad)), 'planted: samples 128 must be refused')
    bad = json.loads(json.dumps(base)); bad['objects'][0]['reveal'] = {'anchor': [0, 0, 0], 'near': 50, 'far': 10}
    ok(FSP.validate(bad), 'planted: reveal far<near must be refused')
    bad = json.loads(json.dumps(base)); bad['objects'].append({'id': 'a', 'kind': 'grid'}); ok(FSP.validate(bad), 'planted: duplicate id')
    # camera: ends exact, linear midpoint, smooth passes through keys and has no velocity jump at an inner key
    ok(FSP.camera_at(base['camera'], 0)['eye'] == [0, 0, 0] and FSP.camera_at(base['camera'], 10)['eye'] == [0, 100, 0], 'camera ends')
    lin = dict(base['camera'], interp='linear'); ok(abs(FSP.camera_at(lin, 5)['eye'][1] - 50) < 1e-9, 'linear mid')
    cam3 = {'keys': [{'f': 0, 'eye': [0, 0, 0], 'target': [0, 1, 0]}, {'f': 10, 'eye': [0, 100, 0], 'target': [0, 101, 0]},
                     {'f': 20, 'eye': [0, 300, 0], 'target': [0, 301, 0]}]}
    v_before = FSP.camera_at(cam3, 10)['eye'][1] - FSP.camera_at(cam3, 9.99)['eye'][1]
    v_after = FSP.camera_at(cam3, 10.01)['eye'][1] - FSP.camera_at(cam3, 10)['eye'][1]
    ok(abs(v_before - v_after) / max(v_after, 1e-9) < 0.02, 'smooth camera must not jump speed at a key (%.4f vs %.4f)' % (v_before, v_after))
    lv_b = FSP.camera_at(lin, 5)['eye'][1]  # linear has constant speed inside a segment
    # reveal: far -> 0, near -> 1, monotone between
    rv = {'anchor': [0, 400, 0], 'near': 60, 'far': 160}
    ok(FSP.reveal_value(rv, [0, 0, 0]) == 0 and FSP.reveal_value(rv, [0, 380, 0]) == 1, 'reveal ends')
    vals = [FSP.reveal_value(rv, [0, y, 0]) for y in range(200, 360, 10)]; ok(vals == sorted(vals), 'reveal monotone as camera approaches')
    st = FSP.object_state({'id': 'j', 'kind': 'joiners', 'reveal': dict(rv, mode='grow')}, 0, [0, 300, 0]); ok(st['alpha'] == 1 and 0 < st['grow'] < 1, 'grow mode')
    st = FSP.object_state({'id': 'k', 'kind': 'arrow', 'keys': [{'f': 0, 'alpha': 0}, {'f': 10, 'alpha': 1}]}, 5, [0, 0, 0]); ok(abs(st['alpha'] - 0.5) < 1e-9, 'keyed alpha')
    # cache key: identical inputs equal, any camera/state/code change differs
    s1 = FSP.static_hash(base, 'c1'); k1 = FSP.frame_key(s1, FSP.camera_at(base['camera'], 3), {'a': {'alpha': 1, 'grow': 1}})
    ok(k1 == FSP.frame_key(s1, FSP.camera_at(base['camera'], 3), {'a': {'alpha': 1, 'grow': 1}}), 'cache key stable')
    ok(k1 != FSP.frame_key(s1, FSP.camera_at(base['camera'], 4), {'a': {'alpha': 1, 'grow': 1}}), 'camera change must miss cache')
    ok(k1 != FSP.frame_key(s1, FSP.camera_at(base['camera'], 3), {'a': {'alpha': 0.5, 'grow': 1}}), 'state change must miss cache')
    ok(k1 != FSP.frame_key(FSP.static_hash(base, 'c2'), FSP.camera_at(base['camera'], 3), {'a': {'alpha': 1, 'grow': 1}}), 'code change must miss cache')
    # yield: planted live higher-prio ticket -> yield; same prio fresh -> stay; dead ticket ignored
    q = tempfile.mkdtemp(dir=os.path.expanduser('~/workspace/scratch')); now = time.time()
    json.dump({'who': 'u9ride', 'prio': 'hadi-gate', 't': now, 'pid': os.getpid()}, open(os.path.join(q, 'a.json'), 'w'))
    ok(FSP.should_yield(q, 'asset', now - 200, now), 'planted: asset worker must yield to waiting hadi-gate')
    ok(FSP.should_yield(q, 'asset', now - 30, now) is None, 'min hold: no yield in the first 2 min')
    ok(FSP.should_yield(q, 'hadi-gate', now - 200, now) is None, 'hadi-gate worker must not yield to equal fresh ticket')
    os.unlink(os.path.join(q, 'a.json'))
    json.dump({'who': 'ghost', 'prio': 'hadi-gate', 't': now, 'pid': 999999999}, open(os.path.join(q, 'g.json'), 'w'))
    ok(FSP.should_yield(q, 'asset', now - 200, now) is None, 'dead ticket must be ignored')
    json.dump({'who': 'old', 'prio': 'asset', 't': now - 3000, 'pid': os.getpid()}, open(os.path.join(q, 'o.json'), 'w'))
    ok(FSP.should_yield(q, 'asset', now - 3000, now), 'planted: same-prio ticket waiting 50 min while we held 50 min -> yield')
    ok(FSP.should_yield(q, 'asset', now - 600, now) is None, 'held 10 min < 20 min quantum -> keep going')
    os.unlink(os.path.join(q, 'o.json'))
    # quantum is on OUR hold: a FRESH same-prio waiter behind a long holder must trigger the yield at once
    # (old rule required the waiter itself to wait 20 min: held 60 min + waiter 1 min -> no yield, unbounded hold)
    json.dump({'who': 'u7fix-fresh', 'prio': 'beat-fix', 't': now - 60, 'pid': os.getpid()}, open(os.path.join(q, 'u.json'), 'w'))
    ok(FSP.should_yield(q, 'beat-fix', now - 3600, now), 'planted: held 60 min + fresh same-prio waiter 1 min -> yield')
    ok(FSP.should_yield(q, 'beat-fix', now - 1260, now), 'planted: held 21 min (past quantum) + fresh same-prio waiter -> yield')
    ok(FSP.should_yield(q, 'beat-fix', now - 600, now) is None, 'held 10 min + fresh same-prio waiter -> keep going (inside quantum)')
    ok(FSP.should_yield(q, 'hadi-gate', now - 3600, now) is None, 'lower-prio waiter never triggers yield (priority unchanged)')
    # aging (blender_lock 2026-12-20): a slot granted by aging is not handed straight back to the top priority
    os.unlink(os.path.join(q, 'u.json'))
    json.dump({'who': 'u5fix', 'prio': 'hadi-gate', 't': now, 'pid': os.getpid()}, open(os.path.join(q, 'h.json'), 'w'))
    os.environ['BLENDER_AGED'] = '1'
    ok(FSP.should_yield(q, 'beat-fix', now - 200, now) is None, 'planted: aged beat-fix holder must not yield to hadi-gate inside quantum')
    ok(FSP.should_yield(q, 'beat-fix', now - 1300, now), 'aged holder still yields after one quantum')
    del os.environ['BLENDER_AGED']
    ok(FSP.should_yield(q, 'beat-fix', now - 200, now), 'non-aged beat-fix yields to hadi-gate')
    held = {'keys': [{'f': 0, 'eye': [0, 0, 0], 'target': [0, 1, 0]}, {'f': 10, 'eye': [5, 5, 0], 'target': [5, 6, 0]},
                     {'f': 14, 'eye': [5, 5, 0], 'target': [5, 6, 0]}]}
    ok(all(FSP.camera_at(held, f)['eye'] == [5, 5, 0] for f in (10, 11, 12.5, 14)), 'held key pair must stand still')
    shutil.rmtree(q)
    ok(FSP.frame_list([0, 4]) == [0, 1, 2, 3, 4] and FSP.frame_list([0, 10, 5]) == [0, 5, 10] and FSP.frame_list([3, 1, 9, 7]) == [3, 1, 9, 7], 'frame lists')
    print('selftest PASS: spec gates (3 planted refusals), camera ends/linear/smooth-continuity, reveal ends+monotone+grow, keyed alpha, cache key (4), yield (11 incl. planted quantum + aging cases), frame lists')

def selftest_ensure():
    import tempfile
    root = tempfile.mkdtemp(prefix='fac-ens-', dir=os.path.expanduser('~/workspace/scratch'))
    started = []
    fake = lambda prio, r: started.append(prio)
    assert ensure(root, fake, log=False) == [] and not started, 'no specs -> nothing started'
    open(os.path.join(jobdir('beat-fix', root), '1.000-a.json'), 'w').write('{}')
    open(os.path.join(jobdir('beat-fix', root), '1.000-a.json.progress.json'), 'w').write('{}')
    # planted: the 09:15 reboot state -- specs pending, runner dead -> must start exactly that priority
    r = ensure(root, fake, log=False)
    assert started == ['beat-fix'] and r == [('beat-fix', 'started', 1)], ('planted reboot: dead runner must be started', r)
    # live runner (lock held, as a running runner holds it) -> never started twice / never disturbed
    started.clear(); fd = os.open(os.path.join(jobdir('beat-fix', root), 'runner.lock'), os.O_RDWR)
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    r = ensure(root, fake, log=False)
    assert not started and r == [('beat-fix', 'alive', 1)], ('live runner must be left alone', r)
    fcntl.flock(fd, fcntl.LOCK_UN); os.close(fd)
    # crashed 3x -> STOPPED -> not restarted (human gate), reported
    open(os.path.join(jobdir('beat-fix', root), 'STOPPED'), 'w').write('x')
    r = ensure(root, fake, log=False)
    assert not started and r == [('beat-fix', 'STOPPED', 1)], r
    shutil.rmtree(root)
    print('selftest-ensure PASS: no specs -> idle; planted reboot (pending specs, dead runner) -> started; live runner untouched; STOPPED held + reported')

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['submit']: submit(a[1], a[a.index('--prio') + 1] if '--prio' in a else None)
    elif a[:1] == ['runner']: runner(a[1])
    elif a[:1] == ['status']: status()
    elif a[:1] == ['selftest']: selftest(); selftest_ensure()
    elif a[:1] == ['selftest-ensure']: selftest_ensure()
    elif a[:1] == ['ensure']:
        for prio, st, n in ensure(): print('factory runner %s: %s (%d spec(s) pending)' % (prio, st, n))
    else: sys.exit(__doc__)
