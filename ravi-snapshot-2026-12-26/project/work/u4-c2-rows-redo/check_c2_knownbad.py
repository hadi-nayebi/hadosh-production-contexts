"""check_c2.py on the known-bad fills (pre-redo backup, reviewer plant P3-c3-hold.json); prints non-OK lines and rc per fill.
cwd PROJ: python3 work/u4-c2-rows-redo/check_c2_knownbad.py"""
import os, subprocess, sys
P = os.path.expanduser('~/workspace/projects/section-zero-blender')
ok = True
for f in ('work/u4-c2-rows-redo/backup/spec-c2-fill.json', 'work/rev-u4-c2-rows/P3-c3-hold.json'):
    r = subprocess.run([sys.executable, 'work/u4-c2-rows/check_c2.py', '--fill', f], cwd=P, capture_output=True, text=True)
    print('== check_c2 --fill', f)
    for l in r.stdout.splitlines():
        if not l.startswith('OK '):
            print(l[:400])
    print('rc=%d' % r.returncode, flush=True); ok &= r.returncode == 1
print('KNOWN-BAD ALL CAUGHT' if ok else 'KNOWN-BAD MISSED'); sys.exit(0 if ok else 1)
