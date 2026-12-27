"""Rule 11: overlay spec-c2-fill.json on a copy of unit4-build/spec and run the builder's own dry run.
The copy lives in work/u4-c2-rows/dry{,-base}/ as a mirror of unit4-build (every sibling symlinked: hub fill, dump, assets)
with spec/ a real copy (filled / unfilled), so gaps are attributed fill vs pre-existing. Never /tmp. cwd PROJ:
  render-slot/cpulock --job U4-C2-ROWS -- nice -n 15 python3 work/u4-c2-rows/dryrun_c2.py | tee work/u4-c2-rows/dryrun.log"""
import json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2lib as L

def mirror(name, filled):
    root = os.path.join(L.PROJ, 'work/u4-c2-rows', name)
    if os.path.exists(root):
        shutil.rmtree(root)
    os.makedirs(root)
    for n in os.listdir(L.U4):
        if n != 'spec':
            os.symlink(os.path.join(L.U4, n), os.path.join(root, n))
    shutil.copytree(L.SPEC, os.path.join(root, 'spec'))
    if filled:
        fill = L.J(L.FILL)
        for t, d in L.apply(fill['entries'], L.load_specs()).items():
            with open(os.path.join(root, 'spec', t), 'w') as fh:
                json.dump(d, fh, indent=1)
        print('overlaid', len(fill['entries']), 'entries', flush=True)
    return os.path.join(root, 'spec')

for name, filled in (('dry', True), ('dry-base', False)):
    sp = mirror(name, filled)
    for rng in (None, '681-1298'):
        cmd = [sys.executable, 'kit/dryrun_build.py', sp] + (['--range', rng] if rng else [])
        print('RUN', name, ' '.join(cmd[1:]), flush=True)
        r = subprocess.run(cmd, cwd=L.PROJ, capture_output=True, text=True)
        print(r.stdout[-5000:]); print(r.stderr[-2000:]); print('rc', r.returncode, flush=True)
