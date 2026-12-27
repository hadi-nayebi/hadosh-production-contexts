"""REV-SYS-CI-SNAPSHOT-2 independent probes (reviewer). Temp trees only; never edits the live project."""
import os, sys, json, time, shutil, subprocess, tempfile, hashlib, fcntl
KIT = os.path.expanduser('~/workspace/projects/section-zero-blender/kit')
sys.path.insert(0, KIT)
import ci_snapshot as cs, ci
R = []
def rec(name, ok, info=''):
    R.append((name, ok)); print(('PASS ' if ok else 'FAIL ') + name + (' :: ' + str(info) if info else ''), flush=True)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

base = tempfile.mkdtemp(prefix='revsnap2-', dir='/tmp')
home = os.path.join(base, 'home'); proj = os.path.join(home, 'workspace/projects/p'); ops = os.path.join(home, 'workspace/goals/g/ops')
for d in (proj + '/kit', proj + '/work', proj + '/render-slot', proj + '/data', ops, home + '/workspace/tools/bl', home + '/hooks/definitions'):
    os.makedirs(d, exist_ok=True)
open(proj + '/kit/a.py', 'w').write('X=1\n')
open(proj + '/data/big.png', 'wb').write(b'\x89PNG' + b'0' * 100)
open(proj + '/kit/big.json', 'w').write('{"a":"' + 'x' * 2_100_000 + '"}')
open(proj + '/data/big.json', 'w').write('{"a":"' + 'x' * 2_100_000 + '"}')
open(home + '/workspace/tools/bl/blender', 'w').write('#!/bin/sh\necho blender\n'); os.chmod(home + '/workspace/tools/bl/blender', 0o755)
open(home + '/hooks/definitions/h.json', 'w').write('{}')
open(proj + '/work/live_scratch.txt', 'w').write('w')
open(proj + '/render-slot/cpu.lock', 'w').close()
open(ops + '/jobs.json', 'w').write('{"jobs":[]}')
roots = {'proj': proj, 'ops': ops}; skip = {'proj': [proj + '/work']}
snap = os.path.join(proj, 'work/ci-snapshot/20991231-000000-000000-1')
st = cs.take_snapshot(snap, roots, skip, full={'proj': [proj + '/kit'], 'ops': [ops]})
rec('copy: >2MB text in consumer dir copied (not link)', not os.path.islink(snap + '/proj/kit/big.json'))
rec('copy: >2MB text outside consumer dirs linked (stated boundary)', os.path.islink(snap + '/proj/data/big.json'))
rec('copy: binary linked', os.path.islink(snap + '/proj/data/big.png'))
rec('copy: work/ skipped dir is a link to live', os.path.islink(snap + '/proj/work'))
oh = cs.make_home(os.path.join(snap, '_home'), home, {proj: snap + '/proj', ops: snap + '/ops'})
rec('home: ~/workspace/projects/p resolves into snapshot', os.path.realpath(oh + '/workspace/projects/p') == os.path.realpath(snap + '/proj'))
rec('home: ~/workspace/goals/g/ops resolves into snapshot', os.path.realpath(oh + '/workspace/goals/g/ops') == os.path.realpath(snap + '/ops'))
rec('home: tools/Blender path still reachable', subprocess.run([oh + '/workspace/tools/bl/blender'], capture_output=True, text=True).stdout.strip() == 'blender')
rec('home: hooks reachable', os.path.isfile(oh + '/hooks/definitions/h.json'))
g = cs.write_guard(os.path.join(snap, '_guard'))
env = cs.guard_env(dict(os.environ), g, [proj, ops], [proj + '/work', proj + '/render-slot'], oh)
def child(code):
    p = subprocess.run([sys.executable, '-c', code], env=env, capture_output=True, text=True, cwd=snap + '/proj')
    return p.returncode, (p.stdout + p.stderr)[-300:]
h0 = sha(proj + '/data/big.png')
cases = {
 'open(w) linked binary': "open('data/big.png','wb').write(b'x')",
 'open(a) linked binary': "open('data/big.png','ab').write(b'x')",
 'os.open O_WRONLY linked': "import os;os.open('data/big.png',os.O_WRONLY)",
 'pathlib write_bytes linked': "import pathlib;pathlib.Path('data/big.png').write_bytes(b'x')",
 'absolute live path write': "open(%r,'w').write('x')" % (proj + '/kit/a.py'),
 'os.remove live via abs': "import os;os.remove(%r)" % (proj + '/kit/a.py'),
 'os.replace onto live': "import os;open('kit/t','w').write('1');os.replace('kit/t',%r)" % (proj + '/kit/a.py'),
 'shutil.copy onto live': "import shutil;shutil.copy('kit/a.py',%r)" % (proj + '/kit/b.py'),
 'ops jobs.json abs write': "open(%r,'w').write('x')" % (ops + '/jobs.json'),
 'subprocess python child write': "import subprocess,sys;sys.exit(subprocess.run([sys.executable,'-c',\"open(%r,'w').write('x')\"]).returncode)" % (proj + '/kit/a.py'),
}
for n, code in cases.items():
    rc, out = child(code)
    rec('guard refuses: ' + n, rc != 0 and 'guard' in out, out.strip().splitlines()[-1] if out.strip() else rc)
rec('guard: linked binary unchanged', sha(proj + '/data/big.png') == h0)
rec('guard: live kit/a.py unchanged', open(proj + '/kit/a.py').read() == 'X=1\n' and not os.path.exists(proj + '/kit/b.py'))
allowed = {
 'write snapshot copy': "open('kit/a.py','w').write('X=2\\n')",
 'write via ~ into snapshot': "import os;open(os.path.expanduser('~/workspace/projects/p/kit/c.py'),'w').write('1')",
 'write live work/': "open('work/new.txt','w').write('1')",
 'flock render-slot lock': "import fcntl,os;fd=os.open(%r,os.O_RDWR|os.O_CREAT);fcntl.flock(fd,fcntl.LOCK_EX);fcntl.flock(fd,fcntl.LOCK_UN)" % (proj + '/render-slot/cpu.lock'),
 'unlink a link to live (dir entry only)': "import os;os.remove('data/big.png')",
 'read live binary': "open('data/big.png','rb').read()",
 'write ~/.cache outside roots': "import os;os.makedirs(os.path.expanduser('~/.cache'),exist_ok=True);open(os.path.expanduser('~/.cache/x'),'w').write('1')",
}
for n, code in allowed.items():
    rc, out = child(code)
    rec('guard allows: ' + n, rc == 0, out.strip()[-200:])
rec('allowed unlink left live binary intact', os.path.isfile(proj + '/data/big.png') and sha(proj + '/data/big.png') == h0)
not_cov = {
 'os.mkdir in live': "import os;os.mkdir(%r)" % (proj + '/kit/newdir'),
 'os.symlink into live': "import os;os.symlink('/etc/hostname',%r)" % (proj + '/kit/lnk'),
 'python -I bypass': None, 'shell write': None,
}
rc, out = child(not_cov['os.mkdir in live']); rec('INFO not covered: os.mkdir live (rc=%d)' % rc, True)
rc, out = child(not_cov['os.symlink into live']); rec('INFO not covered: os.symlink live (rc=%d)' % rc, True)
p = subprocess.run([sys.executable, '-I', '-c', "open(%r,'a').write('')" % (proj + '/kit/a.py')], env=env, capture_output=True, text=True)
rec('INFO python -I bypasses guard (rc=%d)' % p.returncode, True)
for x in (proj + '/kit/newdir',):
    if os.path.isdir(x): os.rmdir(x)
if os.path.islink(proj + '/kit/lnk'): os.remove(proj + '/kit/lnk')
# rmtree of snapshot never reaches live through links
live_files = [proj + '/work/live_scratch.txt', proj + '/data/big.png', home + '/hooks/definitions/h.json', home + '/workspace/tools/bl/blender', proj + '/kit/a.py', ops + '/jobs.json']
shutil.rmtree(snap, ignore_errors=True)
rec('rmtree(snapshot) leaves every live file', all(os.path.exists(f) for f in live_files) and not os.path.exists(snap))
# prune
pb = os.path.join(base, 'pb'); os.makedirs(pb)
now = time.time()
mk = lambda n, age: (os.makedirs(os.path.join(pb, n)), os.utime(os.path.join(pb, n), (now - age, now - age)))
mk('20991231-000000-000001-%d' % os.getpid(), 3 * 86400)     # live pid, old
mk('20991231-000000-000002-999999', 3600)                    # dead pid, young
mk('20991231-000000-000003-999998', 3 * 86400)               # dead pid, old
for i in range(7): mk('2099-%d-99999%d' % (i, i), 5 * 3600 + i)  # dead, mid-age, 7 of them
gone = {os.path.basename(x) for x in cs.prune(pb, now=now)}
left = set(os.listdir(pb))
rec('prune keeps live-pid snapshot', '20991231-000000-000001-%d' % os.getpid() in left)
rec('prune keeps <4h snapshot', '20991231-000000-000002-999999' in left)
rec('prune removes old dead', '20991231-000000-000003-999998' in gone)
rec('prune keeps at most 5 eligible (+protected)', len(left) <= 5 + 2, sorted(left))
# lock budget: three serial checks behind a held lock
lk = os.path.join(base, 'l.lock'); fd = os.open(lk, os.O_RDWR | os.O_CREAT); fcntl.flock(fd, fcntl.LOCK_EX)
chk = [('kit', 'c%d' % i, base, ['true'], 30) for i in range(3)]
t0 = time.time(); bud = {'left': 1.0}
res = [ci.run_one(c, dict(os.environ), serial=True, lock_path=lk, lock_wait_max=1.0, budget=bud) for c in chk]
w = time.time() - t0
rec('budget: 3 checks behind held lock all rc 125, total wait ~1 s', all(r['rc'] == 125 for r in res) and w < 2.5, round(w, 2))
fcntl.flock(fd, fcntl.LOCK_UN); os.close(fd)
bud = {'left': 1.0}
r2 = ci.run_one(chk[0], dict(os.environ), serial=True, lock_path=lk, lock_wait_max=1.0, budget={'left': 5.0})
rec('budget: free lock runs check', r2['rc'] == 0)
# mid-run live edit through ci.run on temp tree: check reads ~/ path and __file__ path
open(proj + '/kit/val.txt', 'w').write('GOOD')
open(proj + '/kit/check_home.py', 'w').write(
 "import os,time,sys\nH=os.path.expanduser('~/workspace/projects/p/kit/val.txt')\nF=os.path.join(os.path.dirname(os.path.abspath(__file__)),'val.txt')\n"
 "time.sleep(2)\nv=[open(H).read(),open(F).read()]\nprint(v)\nsys.exit(0 if v==['GOOD','GOOD'] else 1)\n")
import threading
def edit():
    time.sleep(1.0); open(proj + '/kit/val.txt', 'w').write('BAD')
th = threading.Thread(target=edit)
checks = [('kit', 'home-read', proj + '/kit', [sys.executable, proj + '/kit/check_home.py'], 30)]
th.start()
rep = ci.run(suites=('kit',), checks=checks, roots=roots, skip=skip, snap_base=proj + '/work/ci-snapshot',
             hashes_fn=lambda: {}, discovery_fn=lambda: [], bypass_fn=lambda: [], live_literal_fn=lambda: [],
             live_home=home, full={'proj': [proj + '/kit'], 'ops': [ops]}, serial=False, keep_snapshot=True)
th.join()
rec('mid-run live edit: ~/ and __file__ reads both see frozen GOOD', rep['verdict'] == 'PASS', rep['results'][0]['tail'])
open(proj + '/kit/val.txt', 'w').write('BAD')
rep2 = ci.run(suites=('kit',), checks=checks, roots=roots, skip=skip, snapshot=False,
              hashes_fn=lambda: {}, discovery_fn=lambda: [], bypass_fn=lambda: [], live_literal_fn=lambda: [], serial=False)
rec('control: without snapshot the BAD live value fails', rep2['verdict'] == 'FAIL')
# live literal refusal on real film tier + planted file
probs = ci.film_live_literal_problems()
rec('real film tier: live-literal refusals', probs == [], probs[:3])
tf = os.path.join(base, 'lit.py'); open(tf, 'w').write('P = %r\n"""%s doc"""\n' % (ci.LIVE_PROJ + '/kit', ci.LIVE_PROJ))
hits = ci.live_literal_files(['x'], resolve=lambda k: tf)
rec('planted absolute literal flagged', hits.get('x') == [1], hits)
tf2 = os.path.join(base, 'lit2.py'); open(tf2, 'w').write("import os\nP = os.path.join('/home/hatch', 'workspace/projects/section-zero-blender')\n")
rec('INFO not covered: split literal join escapes (%s)' % ci.live_literal_files(['x'], resolve=lambda k: tf2), True)
shutil.rmtree(base, ignore_errors=True)
print(json.dumps({'pass': sum(1 for _, o in R if o), 'fail': [n for n, o in R if not o]}))
