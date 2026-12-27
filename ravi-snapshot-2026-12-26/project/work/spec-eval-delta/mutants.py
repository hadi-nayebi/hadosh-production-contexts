"""Mutants of kit/spec_eval.py delta composition; each must make kit/test_spec_eval_delta.py fail. Temp copies only."""
import os, shutil, subprocess, sys, tempfile
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender'); KIT = os.path.join(ROOT, 'kit')
src = open(os.path.join(KIT, 'spec_eval.py')).read()
M = {
 'old file (delta ignored)': None,
 'dloc dropped': ("loc = [a + b for a, b in zip(v['location'], v['delta_location'])] if any(v['delta_location']) else v['location']", "loc = v['location']"),
 'dscale dropped': ("sca = [a * b for a, b in zip(v['scale'], v['delta_scale'])]", "sca = v['scale']"),
 'rotation order swapped': ("R = euler_xyz(drot) @ R", "R = R @ euler_xyz(drot)"),
 'no refusal on non-XYZ': ("        raise ValueError('delta rotation %r on rot_mode %r: spec_eval composes XYZ Euler only' % (drot, rot_mode))", "        pass"),
 'identity skip removed (arith always)': ("if any(v['delta_location']) else v['location']", "if True else v['location']"),
}
killed = 0
for name, rep in M.items():
    d = tempfile.mkdtemp(prefix='sed-mut-', dir=os.path.join(ROOT, 'work/spec-eval-delta'))
    k = os.path.join(d, 'kit'); os.makedirs(k)
    for f in os.listdir(KIT):
        if f.endswith('.py') and f != 'spec_eval.py':
            os.symlink(os.path.join(KIT, f), os.path.join(k, f))
    if rep is None:
        shutil.copy(os.path.join(ROOT, 'work/spec-eval-delta/spec_eval.before.py'), os.path.join(k, 'spec_eval.py'))
    else:
        assert src.count(rep[0]) == 1, ('NOT-APPLIED', name)
        open(os.path.join(k, 'spec_eval.py'), 'w').write(src.replace(rep[0], rep[1]))
    os.symlink(os.path.join(ROOT, 'unit3-build'), os.path.join(d, 'unit3-build'))
    # test resolves ROOT from its own location: copy the test into the temp kit (symlink would resolve back)
    os.unlink(os.path.join(k, 'test_spec_eval_delta.py'))
    shutil.copy(os.path.join(KIT, 'test_spec_eval_delta.py'), os.path.join(k, 'test_spec_eval_delta.py'))
    r = subprocess.run([sys.executable, os.path.join(k, 'test_spec_eval_delta.py')], capture_output=True, text=True, timeout=120)
    caught = r.returncode != 0
    killed += caught
    print('%-8s %s  (%s)' % ('KILLED' if caught else 'SURVIVED', name, (r.stdout.strip().splitlines() or ['?'])[-1]))
    shutil.rmtree(d, ignore_errors=True)
print('MUTANTS %d/%d killed' % (killed, len(M)))
sys.exit(0 if killed == len(M) else 1)
