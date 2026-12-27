#!/usr/bin/env python3
"""Reviewer plant: mutant read_pin that always reads c02's chunk pin (leaks to siblings)
must FAIL test_chunk_pin. Temp copies only, live files untouched."""
import importlib.util, os, shutil, sys, tempfile
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(PROJ, 'kit'))
src = open(os.path.join(PROJ, 'draft', 'film_gate.py')).read()
anchor = "cp = os.path.join(DRAFT, unit, chunk, PIN)"
assert anchor in src, 'anchor missing'
mut = src.replace(anchor, "cp = os.path.join(DRAFT, unit, 'c02', PIN)", 1)
root = tempfile.mkdtemp(prefix='rev-chunk-pin-')
try:
    d = os.path.join(root, 'draft'); os.makedirs(d)
    os.symlink(os.path.join(PROJ, 'kit'), os.path.join(root, 'kit'))
    os.makedirs(os.path.join(root, 'unit2-build'))
    os.symlink(os.path.join(PROJ, 'unit2-build', 'preview'), os.path.join(root, 'unit2-build', 'preview'))
    for f in os.listdir(os.path.join(PROJ, 'draft')):
        if f.endswith('.py'):
            shutil.copy(os.path.join(PROJ, 'draft', f), os.path.join(d, f))
    open(os.path.join(d, 'film_gate.py'), 'w').write(mut)
    spec = importlib.util.spec_from_file_location('rev_selftest', os.path.join(d, 'selftest_draft.py'))
    S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
    tmp = tempfile.mkdtemp(prefix='rev-chunk-pin-tmp-', dir=root)
    S.test_chunk_pin(tmp)
    bad = [r[0] for r in S.RES if not r[1]]
    print('sibling-leak mutant: %d/%d pass; failures: %s' % (len(S.RES)-len(bad), len(S.RES), bad))
    print('PLANT %s' % ('PASS (mutant caught)' if bad else 'FAIL (mutant escaped)'))
    sys.exit(0 if bad else 1)
finally:
    shutil.rmtree(root, ignore_errors=True)
