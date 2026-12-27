#!/usr/bin/env python3
"""Mutant probe for KIT-SELFTEST-CHUNK-PIN: the new selftest cases must FAIL when read_pin
(1) ignores the chunk pin, (2) falls back to the unit pin when the chunk pin is invalid.
Runs test_chunk_pin alone against a temp copy of draft/*.py with a mutated film_gate.py;
live files untouched. Exit 0 only if honest passes all and both mutants are caught."""
import importlib.util, os, shutil, sys, tempfile

PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(PROJ, 'kit'))
MUTANTS = {
    'ignores chunk pin': ("        if os.path.lexists(cp):\n            p = cp\n", "        if False:\n            p = cp\n"),
    'falls back on invalid chunk pin': (
        "    if not os.path.isfile(p) or os.path.islink(p):\n        return None, None, 'no compare pin %s (whoever writes the unit GEN compare writes its pin)' % p\n",
        "    if chunk and p != os.path.join(DRAFT, unit, PIN) and (not os.path.isfile(p) or os.path.islink(p)):\n        p = os.path.join(DRAFT, unit, PIN)\n"
        "    if not os.path.isfile(p) or os.path.islink(p):\n        return None, None, 'no compare pin %s (whoever writes the unit GEN compare writes its pin)' % p\n"),
}

def run(label, mutate=None):
    root = tempfile.mkdtemp(prefix='chunk-pin-mutant-')
    try:
        d = os.path.join(root, 'draft'); os.makedirs(d)
        os.symlink(os.path.join(PROJ, 'kit'), os.path.join(root, 'kit'))
        os.makedirs(os.path.join(root, 'unit2-build'))
        os.symlink(os.path.join(PROJ, 'unit2-build', 'preview'), os.path.join(root, 'unit2-build', 'preview'))
        for f in os.listdir(os.path.join(PROJ, 'draft')):
            if f.endswith('.py'):
                shutil.copy(os.path.join(PROJ, 'draft', f), os.path.join(d, f))
        if mutate:
            p = os.path.join(d, 'film_gate.py'); src = open(p).read()
            assert mutate[0] in src, 'mutant anchor missing'
            open(p, 'w').write(src.replace(mutate[0], mutate[1], 1))
        spec = importlib.util.spec_from_file_location('selftest_mutant_%s' % abs(hash(label)), os.path.join(d, 'selftest_draft.py'))
        S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
        tmp = tempfile.mkdtemp(prefix='chunk-pin-tmp-', dir=root)
        S.test_chunk_pin(tmp)
        bad = [r[0] for r in S.RES if not r[1]]
        print('%s: %d/%d pass; failures: %s' % (label, len(S.RES) - len(bad), len(S.RES), bad or 'none'))
        return bad
    finally:
        shutil.rmtree(root, ignore_errors=True)

honest = run('honest')
caught = all(run('mutant ' + name, m) for name, m in MUTANTS.items())
print('MUTANT PROBE %s' % ('PASS' if not honest and caught else 'FAIL'))
sys.exit(0 if not honest and caught else 1)
