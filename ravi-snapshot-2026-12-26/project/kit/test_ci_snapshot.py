#!/usr/bin/env python3
"""Self-test for CI run machinery (SYS-CI-SNAPSHOT, Dec 25 2026): frozen snapshot + lock-wait timeout.

Plain Python, tiny fake checks in a scratch tree, ~10 s. Cases:
  A  a live-tree edit mid-run does not change the result (control: snapshot=False does change it);
     record hashes the snapshot content; the edited file is listed as changed-during-run; ops root,
     absolute argv, --opt=/abs and skipped dirs remap correctly
  B  serial mode: a lock wait longer than the check timeout does not count against it (2.0 s wait vs
     1.0 s timeout stands in for 400 s vs 420 s); control: the old `flock lock nice cmd` wrapper times
     out; wait bound exceeded -> FAIL rc 125, check never executed; lock released afterwards
  C  checks computing paths from their own __file__ work inside the snapshot; relative symlinks stay
     inside it; large/binary files linked, small code copied, __pycache__ pruned; live-tree bypass
     list computed on the real CHECKS; snapshot_hashes maps real ops/ and project keys
  D  snapshot deleted on PASS, kept on FAIL; prune drops >1 day old and all but the newest 5
  M  mutants of the machinery are caught (remap disabled; cleanup disabled)
"""
import fcntl, hashlib, os, shutil, subprocess, sys, tempfile, threading, time

KIT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KIT)
import ci, ci_snapshot as cs

FAILS = []


def ok(cond, label):
    print('%s %s' % ('PASS' if cond else 'FAIL', label))
    if not cond:
        FAILS.append(label)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


base = tempfile.mkdtemp(prefix='ci-snap-test-', dir=os.environ.get('TMPDIR') or None)
PROJ, OPSD = os.path.join(base, 'proj'), os.path.join(base, 'opsd')
SNAPS = os.path.join(PROJ, 'work', 'ci-snapshot')
LOCK = os.path.join(base, 'cpu.lock')
ROOTS = {'proj': PROJ, 'ops': OPSD}
SKIP = {'proj': [os.path.join(PROJ, 'work')]}
PY = sys.executable


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write(text)


CHECK = '''import os, sys, time
here = os.path.dirname(os.path.abspath(__file__))
time.sleep(float(sys.argv[1]) if len(sys.argv) > 1 else 0)
v = open(os.path.join(here, 'helper.txt')).read().strip()
open(os.path.join(here, 'ran.marker'), 'w').write('x')
print('value', v, 'here', here)
sys.exit(0 if v == 'GOOD' else 1)
'''
w(os.path.join(PROJ, 'kit', 'check_fake.py'), CHECK)
w(os.path.join(PROJ, 'kit', 'helper.txt'), 'GOOD\n')
w(os.path.join(OPSD, 'check_ops.py'), CHECK)
w(os.path.join(OPSD, 'helper.txt'), 'GOOD\n')
w(os.path.join(PROJ, 'kit', '__pycache__', 'junk.pyc'), 'x')
w(os.path.join(PROJ, 'data', 'big.bin'), 'B' * (cs.COPY_MAX + 10))
w(os.path.join(PROJ, 'data', 'frame.png'), 'png')
w(os.path.join(PROJ, 'work', 'ci-scratch', 'keep.txt'), 'scratch')
os.symlink(os.path.join('..', 'kit', 'helper.txt'), os.path.join(PROJ, 'data', 'rel_link.txt'))
w(os.path.join(PROJ, 'kit', 'argcheck.py'),
  'import os, sys\nok = all(not a.split("=",1)[-1].startswith(%r) or a.split("=",1)[-1].startswith(%r) for a in sys.argv[1:])\n'
  'print(sys.argv[1:]); sys.exit(0 if ok and os.path.exists(sys.argv[1]) else 1)\n'
  % (PROJ + os.sep + 'kit', os.path.join(SNAPS)))

HELPER = os.path.join(PROJ, 'kit', 'helper.txt')
GOOD_SHA = sha(HELPER)


def hashes():
    return {p: sha(p) for p in (HELPER, os.path.join(OPSD, 'helper.txt'))}


def fake_run(checks, **kw):
    kw.setdefault('roots', ROOTS); kw.setdefault('skip', SKIP); kw.setdefault('snap_base', SNAPS)
    return ci.run(suites=('kit', 'ops'), checks=checks, hashes_fn=hashes, discovery_fn=lambda: [],
                  bypass_fn=lambda: [], serial=kw.pop('serial', False), **kw)


def edit_later(path, text, delay):
    def go():
        time.sleep(delay)
        open(path, 'w').write(text)
    t = threading.Thread(target=go); t.start()
    return t


def reset():
    w(HELPER, 'GOOD\n'); w(os.path.join(OPSD, 'helper.txt'), 'GOOD\n')


# ---------------- A: live edit mid-run
checks = [('kit', 'fake', PROJ, [PY, 'kit/check_fake.py', '1.0'], 30),
          ('ops', 'ops-fake', OPSD, [PY, 'check_ops.py', '0.2'], 30)]
t = edit_later(HELPER, 'BAD\n', 0.4)
rep = fake_run(checks, keep_snapshot=True)
t.join()
ok(rep['verdict'] == 'PASS', 'A1 live edit mid-run: result unchanged (PASS on snapshot)')
ok(rep['kit_sha256'][HELPER] == GOOD_SHA, 'A2 record hashes the tested snapshot content, not the edited live file')
ok(rep['kit_changed_during_run'] == [HELPER], 'A3 edited live file listed as changed during run (gate refuses until rerun)')
snap = rep['snapshot']['path']
ok(all(r['cwd'].startswith(snap) for r in rep['results']), 'A4 every check ran inside the snapshot (proj and ops roots)')
ok(rep['snapshot']['kept'] is True and os.path.isdir(snap), 'A5 keep_snapshot honoured')
here = [l for r in rep['results'] for l in r['tail'] if l.startswith('value ')]
ok(len(here) == 2 and all(l.split(' here ')[1].startswith(snap) for l in here) and
   os.path.isfile(os.path.join(snap, 'proj', 'kit', 'ran.marker')) and
   not os.path.exists(os.path.join(PROJ, 'kit', 'ran.marker')),
   'C6 checks resolving paths from their own __file__ read and write inside the snapshot')
shutil.rmtree(snap)
reset()
t = edit_later(HELPER, 'BAD\n', 0.4)
rep_c = fake_run(checks, snapshot=False)
t.join()
ok(rep_c['verdict'] == 'FAIL', 'A6 control: without snapshot the same edit flips the result (probe bites)')
reset()
absarg = [('kit', 'args', PROJ, [PY, 'kit/argcheck.py', os.path.join(PROJ, 'kit', 'check_fake.py'),
                                  '--opt=' + os.path.join(PROJ, 'kit', 'helper.txt'),
                                  os.path.join(PROJ, 'work', 'ci-scratch', 'x')], 30)]
rep = fake_run(absarg, keep_snapshot=True)
argv = rep['results'][0]['cmd'].split()
ok(rep['verdict'] == 'PASS' and argv[2].startswith(rep['snapshot']['path']) and
   argv[3].startswith('--opt=' + rep['snapshot']['path']), 'A7 absolute argv and --opt=/abs remapped into snapshot')
ok(argv[4] == os.path.join(PROJ, 'work', 'ci-scratch', 'x'), 'A8 path under skipped work/ left live (scratch)')
snap = rep['snapshot']['path']

# ---------------- C: snapshot contents
ok(not os.path.islink(os.path.join(snap, 'proj', 'kit', 'check_fake.py')), 'C1 small code copied, not linked')
ok(os.path.islink(os.path.join(snap, 'proj', 'data', 'big.bin')) and
   os.path.islink(os.path.join(snap, 'proj', 'data', 'frame.png')), 'C2 large and binary files linked')
ok(not os.path.exists(os.path.join(snap, 'proj', 'kit', '__pycache__')), 'C3 __pycache__ pruned')
_wk = os.path.join(snap, 'proj', 'work')
ok(os.path.islink(_wk) and os.path.realpath(_wk) == os.path.realpath(os.path.join(PROJ, 'work')),
   'C4 skipped work/ linked to the live dir, not copied (no snapshot recursion)')
rl = os.path.join(snap, 'proj', 'data', 'rel_link.txt')
ok(os.path.islink(rl) and os.path.realpath(rl).startswith(os.path.realpath(snap)), 'C5 relative symlink resolves inside snapshot')
shutil.rmtree(snap)
# snapshot_hashes on real ROOT/OPS keys
fs = tempfile.mkdtemp(dir=base)
w(os.path.join(fs, 'proj', 'kit', 'zz_fake.py'), 'snap')
w(os.path.join(fs, 'ops', 'zz_fake.py'), 'snapops')
live = {'kit/zz_fake.py': 'LIVE1', 'ops/zz_fake.py': 'LIVE2', 'work/ci-scratch/zz.py': 'LIVE3',
        '../../tools/zz.py': 'LIVE4', 'kit/zz_missing.py': 'LIVE5'}
sh = ci.snapshot_hashes(live, fs)
ok(set(sh) == set(live), 'C7 snapshot_hashes keeps the freshness key set exactly')
ok(sh['kit/zz_fake.py'] == hashlib.sha256(b'snap').hexdigest() and
   sh['ops/zz_fake.py'] == hashlib.sha256(b'snapops').hexdigest(), 'C8 project and ops/ keys hashed from snapshot copies')
ok(sh['work/ci-scratch/zz.py'] == 'LIVE3' and sh['../../tools/zz.py'] == 'LIVE4', 'C9 keys outside snapshot keep live hash')
ok(sh['kit/zz_missing.py'] == 'MISSING', 'C10 key absent from snapshot is MISSING, not live')
byp = ci.snapshot_bypass()
ok(isinstance(byp, list) and 'ops/constraint_panel.py' in byp, 'C11 live-path bypass list computed on real CHECKS (%d files)' % len(byp))
print('INFO bypass:', ', '.join(byp))

# ---------------- B: lock wait vs timeout
def hold(seconds):
    ready = threading.Event()
    def go():
        fd = os.open(LOCK, os.O_RDWR | os.O_CREAT)
        fcntl.flock(fd, fcntl.LOCK_EX); ready.set()
        time.sleep(seconds); fcntl.flock(fd, fcntl.LOCK_UN); os.close(fd)
    t = threading.Thread(target=go); t.start(); ready.wait()
    return t

c1 = ('kit', 'locked', PROJ, [PY, 'kit/check_fake.py', '0.3'], 1)
t = hold(2.0)
r = ci.run_one(c1, dict(os.environ), serial=True, lock_path=LOCK, lock_wait_max=30)
t.join()
ok(r['verdict'] == 'PASS' and r['queue_s'] >= 1.7 and r['seconds'] < 1.0,
   'B1 2.0 s lock wait does not count against 1.0 s timeout (queue %.1fs, run %.1fs)' % (r['queue_s'], r['seconds']))
t = hold(2.0)
p0 = time.time()
try:
    subprocess.run(['flock', LOCK, 'nice', '-n', '15', PY, os.path.join(PROJ, 'kit', 'check_fake.py'), '0.3'],
                   timeout=1, capture_output=True)
    old = 'PASS'
except subprocess.TimeoutExpired:
    old = 'TIMEOUT'
t.join()
ok(old == 'TIMEOUT', 'B2 control: old flock-wrapped run times out on the same wait (the ci-1817 failure shape)')
w(os.path.join(PROJ, 'b3', 'check_fake.py'), CHECK); w(os.path.join(PROJ, 'b3', 'helper.txt'), 'GOOD\n')
t = hold(2.0)
r = ci.run_one(('kit', 'locked3', PROJ, [PY, 'b3/check_fake.py', '0'], 1), dict(os.environ), serial=True,
               lock_path=LOCK, lock_wait_max=0.5)
t.join()
ok(r['verdict'] == 'FAIL' and r['rc'] == 125 and 'LOCK WAIT' in r['tail'][-1], 'B3 wait bound exceeded -> FAIL rc 125 named')
ok(not os.path.exists(os.path.join(PROJ, 'b3', 'ran.marker')), 'B4 check never executed when lock not acquired')
fd = os.open(LOCK, os.O_RDWR)
try:
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB); free = True
except OSError:
    free = False
fcntl.flock(fd, fcntl.LOCK_UN); os.close(fd)
ok(free, 'B5 lock released after the check')
r = ci.run_one(('kit', 'to', PROJ, [PY, 'kit/check_fake.py', '3'], 1), dict(os.environ), serial=True,
               lock_path=LOCK, lock_wait_max=5)
ok(r['rc'] == 124, 'B6 real timeout still enforced after lock acquired')

# ---------------- D: cleanup
reset()
rep = fake_run(checks[:1])
ok(rep['verdict'] == 'PASS' and rep['snapshot']['kept'] is False and not os.path.exists(rep['snapshot']['path']),
   'D1 snapshot deleted on PASS')
w(HELPER, 'BAD\n')
rep = fake_run(checks[:1])
ok(rep['verdict'] == 'FAIL' and rep['snapshot']['kept'] is True and os.path.isdir(rep['snapshot']['path']),
   'D2 snapshot kept on FAIL for diagnosis')
reset()
pb = os.path.join(base, 'prune')
for i in range(8):
    d = os.path.join(pb, 's%d' % i); os.makedirs(d)
    age = 90000 if i == 0 else i
    os.utime(d, (time.time() - age, time.time() - age))
gone = cs.prune(pb, min_age_s=0)
left = sorted(os.listdir(pb))
ok(os.path.join(pb, 's0') in gone and len(left) == 5 and left == ['s1', 's2', 's3', 's4', 's5'],
   'D3 prune: >1 day removed, newest 5 kept (%s)' % left)
# D4 (SYS-CI-SNAPSHOT-2): a concurrent run's snapshot survives prune - live owner pid, or younger
# than the longest run - even when it is beyond the newest 5
pb2 = os.path.join(base, 'prune2')
for i in range(8):
    d = os.path.join(pb2, 's%d-%d' % (i, 999999)); os.makedirs(d)
    os.utime(d, (time.time() - 100 - i, time.time() - 100 - i))
live_d = os.path.join(pb2, 'old-%d' % os.getpid()); os.makedirs(live_d)
os.utime(live_d, (time.time() - 90000, time.time() - 90000))
gone2 = cs.prune(pb2)
ok(gone2 == [] , 'D4 prune keeps snapshots younger than MIN_AGE_S and any whose pid is alive (%d removed)' % len(gone2))
gone3 = cs.prune(pb2, min_age_s=0)
ok(live_d not in gone3 and len(gone3) == 3, 'D4b with min_age 0: live-pid snapshot kept, 3 beyond newest 5 removed (%d)' % len(gone3))


# ---------------- S2: SYS-CI-SNAPSHOT-2 (review holes 1-4)
# S2.1 hole 1: a check that reaches the tree through expanduser('~/...') (the live-tree spelling of
# gen_proof_dump / fit_cam_rig before this job) stays frozen under the HOME overlay. Synthetic home:
# HOME_T/workspace/projects/section-zero-blender = the project root under test.
HOME_T = os.path.join(base, 'home')
PROJ_H = os.path.join(HOME_T, 'workspace', 'projects', 'section-zero-blender')
OPS_H = os.path.join(HOME_T, 'workspace', 'goals', 'g', 'hidden_files', 'ops')
w(os.path.join(HOME_T, 'workspace', 'tools', 'tool.txt'), 'tool\n')        # sibling: must stay reachable
w(os.path.join(HOME_T, '.profile'), 'x\n')
TILDE = """import os, sys, time
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
time.sleep(float(sys.argv[1]))
import helpmod
t = open(os.path.expanduser('~/workspace/tools/tool.txt')).read().strip()
o = open(os.path.expanduser('~/workspace/goals/g/hidden_files/ops/flag.txt')).read().strip()
print('helpmod', helpmod.V, 'tool', t, 'ops', o, helpmod.__file__)
sys.exit(0 if helpmod.V == 'GOOD' and t == 'tool' and o == 'GOOD' else 1)
"""
w(os.path.join(PROJ_H, 'kit', 'check_tilde.py'), TILDE)
HM = os.path.join(PROJ_H, 'kit', 'helpmod.py')
w(HM, "V = 'GOOD'\n")
FLAG = os.path.join(OPS_H, 'flag.txt')
w(FLAG, 'GOOD\n')
ROOTS_H = {'proj': PROJ_H, 'ops': OPS_H}
SKIP_H = {'proj': [os.path.join(PROJ_H, 'work')]}
SNAPS_H = os.path.join(PROJ_H, 'work', 'ci-snapshot')
os.makedirs(os.path.join(PROJ_H, 'work'), exist_ok=True)
tc = [('kit', 'tilde', PROJ_H, [PY, 'kit/check_tilde.py', '1.0'], 30)]


def run_h(**kw):
    return ci.run(suites=('kit',), checks=tc, roots=ROOTS_H, skip=SKIP_H, snap_base=SNAPS_H,
                  hashes_fn=lambda: {}, discovery_fn=lambda: [], bypass_fn=lambda: [],
                  live_literal_fn=lambda: [], serial=False, live_home=HOME_T, **kw)


t1 = edit_later(HM, "V = 'BAD'\n", 0.3); t2 = edit_later(FLAG, 'BAD\n', 0.3)
rep = run_h(keep_snapshot=True)
t1.join(); t2.join()
r0 = rep['results'][0]
ok(rep['verdict'] == 'PASS' and rep['snapshot']['path'] in ' '.join(r0['tail']),
   'S2.1 ~/ reader frozen by HOME overlay: live kit+ops edits mid-run, still PASS from snapshot (%s)' % r0['tail'][-1:])
hm = os.path.join(rep['snapshot']['home'], 'workspace', 'projects', 'section-zero-blender')
ok(os.path.realpath(hm) == os.path.join(rep['snapshot']['path'], 'proj')
   and os.path.realpath(os.path.join(rep['snapshot']['home'], 'workspace', 'tools')) == os.path.join(HOME_T, 'workspace', 'tools')
   and os.path.islink(os.path.join(rep['snapshot']['home'], '.profile')),
   'S2.1b overlay: project dir -> snapshot copy, siblings and dotfiles -> live')
shutil.rmtree(rep['snapshot']['path'], ignore_errors=True)
w(HM, "V = 'GOOD'\n"); w(FLAG, 'GOOD\n')
# control: same check, overlay off (home = the live home) -> the mid-run edit reaches it -> FAIL
t1 = edit_later(HM, "V = 'BAD'\n", 0.3)
rep = run_h(home=HOME_T)
t1.join()
ok(rep['verdict'] == 'FAIL', 'S2.1c control: without the overlay the same mid-run edit flips the check FAIL')
w(HM, "V = 'GOOD'\n")

# S2.2 hole 2: one lock-wait budget per run. 3 checks behind a held lock with a 1 s bound: the run
# waits ~1 s in total, not 3 s; checks 2-3 fail fast as LOCK WAIT without running.
holder = subprocess.Popen(['flock', LOCK, 'sleep', '30'], start_new_session=True)
time.sleep(0.5)
reset()
c3 = [('kit', 'l%d' % i, PROJ, [PY, 'kit/check_fake.py', '0'], 20) for i in range(3)]
t0 = time.time()
rep = fake_run(c3, serial=True, lock_path=LOCK, lock_wait_max=1.0)
el = time.time() - t0
os.killpg(holder.pid, 9); holder.wait()
rcs = sorted(r['rc'] for r in rep['results'])
qs = sum(r['queue_s'] for r in rep['results'])
ok(rcs == [125, 125, 125] and qs < 1.6 and rep['lock_budget_left_s'] == 0,
   'S2.2 run-level lock budget: 3 checks, total queue %.1fs (bound 1 s), all LOCK WAIT, budget left 0' % qs)
# mutant: per-check bound only (the round-1 behaviour) waits ~3 s for the same three.
# SYS-CI-LOCK-STARVATION: run() now holds the lock once, so the mutant is exercised on run_one
# directly (the per-check path run_one still supports), where dropping the budget must show.
holder = subprocess.Popen(['flock', LOCK, 'sleep', '30'], start_new_session=True)
time.sleep(0.5)
qs_m = sum(ci.run_one(c, dict(os.environ), serial=True, lock_path=LOCK, lock_wait_max=1.0,
                      budget=None)['queue_s'] for c in c3)
os.killpg(holder.pid, 9); holder.wait()
ok(qs_m >= 2.5, 'S2.2b mutant per-check-only bound waits %.1fs for the same 3 checks (caught by S2.2)' % qs_m)
# a free lock does not consume the budget beyond the wait
rep = fake_run(c3, serial=True, lock_path=LOCK, lock_wait_max=1.0)
ok(rep['verdict'] == 'PASS' and rep['lock_budget_left_s'] > 0.5, 'S2.2c free lock: all 3 run, budget intact')

# S2.3 hole 3: a text input over COPY_MAX inside a consumer dir is COPIED (frozen); outside a consumer
# dir it stays linked (stated boundary); binary is linked everywhere.
BIGT = os.path.join(PROJ, 'kit', 'big.json')
w(BIGT, '{"a": "' + 'x' * (cs.COPY_MAX + 100) + '"}')
w(os.path.join(PROJ, 'olddata', 'big.json'), '{"a": "' + 'y' * (cs.COPY_MAX + 100) + '"}')
w(os.path.join(PROJ, 'kit', 'blob.bin'), 'B' * 10)
d3 = os.path.join(base, 'snap3')
cs.take_snapshot(d3, ROOTS, SKIP, full={'proj': [os.path.join(PROJ, 'kit')]})
ok(not os.path.islink(os.path.join(d3, 'proj', 'kit', 'big.json'))
   and os.path.getsize(os.path.join(d3, 'proj', 'kit', 'big.json')) > cs.COPY_MAX,
   'S2.3 >2 MB text in a consumer dir copied (frozen)')
ok(os.path.islink(os.path.join(d3, 'proj', 'olddata', 'big.json')) and os.path.islink(os.path.join(d3, 'proj', 'kit', 'blob.bin')),
   'S2.3b >2 MB text outside consumer dirs and binary linked (stated boundary)')
d3b = os.path.join(base, 'snap3b')
cs.take_snapshot(d3b, ROOTS, SKIP)                       # no full dirs = round-1 threshold behaviour
ok(os.path.islink(os.path.join(d3b, 'proj', 'kit', 'big.json')),
   'S2.3c control: without consumer dirs the same file is linked (what S2.3 guards against)')
ok(any(os.path.join(ci.ROOT, 'kit') == d for d in ci.consumer_dirs()['proj'])
   and ci.OPS in ci.consumer_dirs()['ops'], 'S2.3d real CHECKS: consumer dirs include kit/ and ops')
for p_ in (BIGT, os.path.join(PROJ, 'olddata', 'big.json'), os.path.join(PROJ, 'kit', 'blob.bin')):
    os.remove(p_)
shutil.rmtree(os.path.join(PROJ, 'olddata'), ignore_errors=True)

# S2.4 hole 4: a Python check that writes to a linked input is refused; the live file is unchanged;
# writing its own snapshot copy is allowed; writes under work/ (scratch) are allowed.
BIN = os.path.join(PROJ, 'data', 'big.bin')
bin_sha = sha(BIN)
w(os.path.join(PROJ, 'kit', 'writer.py'), """import os, sys
mode = sys.argv[1]
if mode == 'linked':
    open('data/big.bin', 'r+b').write(b'Z')
elif mode == 'remove':
    os.remove('data/big.bin')
elif mode == 'osopen':
    fd = os.open('data/big.bin', os.O_WRONLY); os.write(fd, b'Z'); os.close(fd)
elif mode == 'unlinklink':
    os.makedirs('work/ci-scratch/t', exist_ok=True)
    l = 'work/ci-scratch/t/lnk'
    if os.path.lexists(l): os.remove(l)
    os.symlink(os.path.abspath('data/big.bin'), l); os.remove(l)
elif mode == 'copy':
    open('kit/helper.txt', 'a').write('')
    open('work/ci-scratch/out.txt', 'w').write('ok')
print('wrote', mode)
""")
rep = fake_run([('kit', 'wr-remove', PROJ, [PY, 'kit/writer.py', 'remove'], 20)])
ok(os.path.exists(BIN) and sha(BIN) == bin_sha,
   'S2.4e removing a linked input inside the snapshot drops only the snapshot link; live file intact')
for mode in ('linked', 'osopen'):
    rep = fake_run([('kit', 'wr-' + mode, PROJ, [PY, 'kit/writer.py', mode], 20)])
    r0 = rep['results'][0]
    ok(rep['verdict'] == 'FAIL' and 'CI snapshot guard' in ' '.join(r0['tail']) and os.path.exists(BIN)
       and sha(BIN) == bin_sha, 'S2.4 write to linked input refused (%s), live file unchanged' % mode)
rep = fake_run([('kit', 'wr-copy', PROJ, [PY, 'kit/writer.py', 'copy'], 20)])
ok(rep['verdict'] == 'PASS', 'S2.4b writes to own snapshot copy and to work/ scratch allowed (%s)' % rep['results'][0]['tail'][-1:])
rep = fake_run([('kit', 'wr-ul', PROJ, [PY, 'kit/writer.py', 'unlinklink'], 20)])
ok(rep['verdict'] == 'PASS' and sha(BIN) == bin_sha,
   'S2.4d removing a scratch symlink that points at a linked input is allowed, target untouched (check_dump selftest pattern)')
# control: the same write without the guard goes through to the live file (the write-through hole)
real_ge = cs.guard_env
cs.guard_env = lambda env, g, live, allow, home=None: dict(env, HOME=home) if home else dict(env)
rep = fake_run([('kit', 'wr-ctl', PROJ, [PY, 'kit/writer.py', 'linked'], 20)])
cs.guard_env = real_ge
ok(sha(BIN) != bin_sha, 'S2.4c control: guard off -> the linked write lands in the live tree')
w(BIN, 'B' * (cs.COPY_MAX + 10))

# S2.5 film-tier absolute live literal: refused by name; docstrings ignored; real tree clean now.
lit = os.path.join(base, 'lit.py')
w(lit, '"""usage: flock -w 60 %s/render-slot/blender.lock"""\nimport sys\nsys.path.insert(0, %r)\n'
  % (ci.LIVE_PROJ, ci.LIVE_PROJ + '/kit'))
hits = ci.live_literal_files(['lit.py'], resolve=lambda k: lit)
ok(hits == {'lit.py': [3]}, 'S2.5 absolute live literal found at its line, docstring ignored (%s)' % hits)
w(lit, '"""%s"""\nX = 1\n' % ci.LIVE_PROJ)
ok(ci.live_literal_files(['lit.py'], resolve=lambda k: lit) == {}, 'S2.5b docstring-only mention not refused')
w(lit, 'def (:\n')
ok(ci.live_literal_files(['lit.py'], resolve=lambda k: lit) == {'lit.py': [0]}, 'S2.5c unparseable closure file refused (line 0)')
ok(ci.film_live_literal_problems() == [], 'S2.5d real film tier: no closure file names the live tree by absolute path')

# ---------------- M: mutants
real_remap, real_rmtree = cs.remap, ci.shutil.rmtree
cs.remap = lambda path, *a, **k: path
reset()
t = edit_later(HELPER, 'BAD\n', 0.4)
rep = fake_run(checks[:1], keep_snapshot=True)
t.join()
cs.remap = real_remap
ok(rep['verdict'] == 'FAIL', 'M1 mutant remap-disabled caught by case A')
shutil.rmtree(rep['snapshot']['path'], ignore_errors=True)
reset()
ci.shutil.rmtree = lambda *a, **k: None
rep = fake_run(checks[:1])
ci.shutil.rmtree = real_rmtree
ok(os.path.exists(rep['snapshot']['path']), 'M2 mutant cleanup-disabled caught by case D1 check')

shutil.rmtree(base, ignore_errors=True)
print('ALL PASS' if not FAILS else 'FAILURES: %s' % FAILS)
sys.exit(1 if FAILS else 0)
