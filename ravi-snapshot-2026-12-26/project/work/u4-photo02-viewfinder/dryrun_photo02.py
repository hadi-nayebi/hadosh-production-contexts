"""Builder dry run on a mirror of unit4-build (siblings symlinked, spec/ a real copy
with the guard fill applied), range covering the photo window.
cwd PROJ: python3 work/u4-photo02-viewfinder/dryrun_photo02.py"""
import json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import photo02_lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
U4 = os.path.join(L.PROJ, 'unit4-build')
root = os.path.join(HERE, 'dry')
if os.path.exists(root):
    shutil.rmtree(root)
os.makedirs(root)
for n in os.listdir(U4):
    if n != 'spec' and not n.startswith('spec-chunk-'):
        os.symlink(os.path.join(U4, n), os.path.join(root, n))
shutil.copytree(os.path.join(U4, 'spec'), os.path.join(root, 'spec'))
spec = L.load_spec(os.path.join(root, 'spec'))
fill = L.J(os.path.join(U4, 'spec-rows-photo02-fill.json'))
applied, changed = L.apply_fill(spec, fill)
print('guard fill applied, changed paths', len(changed), flush=True)
cmd = [sys.executable, 'kit/dryrun_build.py', os.path.join(root, 'spec'), '--range', '681-1298']
print('RUN', ' '.join(cmd[1:]), flush=True)
r = subprocess.run(cmd, cwd=L.PROJ, capture_output=True, text=True)
print(r.stdout[-3000:])
print(r.stderr[-1000:])
print('rc', r.returncode)
sys.exit(r.returncode)
