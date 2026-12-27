#!/usr/bin/env python3
"""Hostile probes for KIT-SELFTEST-INFO-STANDIN fix, on temp kit copies only.
Imports the live test module (kit/test_selftest_info.py) for layer_names/run_main/proceeded."""
import importlib.util, os, shutil, sys, tempfile

KIT = os.path.expanduser('~/workspace/projects/section-zero-blender/kit')
spec = importlib.util.spec_from_file_location('tsi', os.path.join(KIT, 'test_selftest_info.py'))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
RES = []
def ok(name, cond, detail=''):
    RES.append(bool(cond)); print('%-4s %s%s' % ('PASS' if cond else 'FAIL', name, '' if cond else '  ' + str(detail)[:500]))

def mutant_kit(transform):
    d = tempfile.mkdtemp(prefix='selftest-info-mutant-')
    for f in os.listdir(KIT):
        if f.endswith('.py') and f != 'build_unit.py':
            os.symlink(os.path.join(KIT, f), os.path.join(d, f))
    src = open(os.path.join(KIT, 'build_unit.py')).read()
    open(os.path.join(d, 'build_unit.py'), 'w').write(transform(src))
    return d

# 1. live derivation: main() calls == L* defs minus helpers, each once, includes L6d
layers = T.layer_names(KIT)
ok('live layers derived from main() include L6d_camera_children, no duplicates',
   'L6d_camera_children' in layers and len(layers) == len(set(layers)), layers)
print('     derived:', layers)

# 2. mutant: delete L7_sound call from main -> derivation refuses by name
d = mutant_kit(lambda s: s.replace('    L7_sound(sc, d)\n', ''))
try:
    try:
        got = T.layer_names(d); ok('mutant main without L7_sound call refused by name', False, got)
    except AssertionError as e:
        ok('mutant main without L7_sound call refused by name', 'L7_sound' in str(e), e)
finally:
    shutil.rmtree(d, ignore_errors=True)

# 3. mutant: new layer L9_probe def + call in main -> auto-derived, auto-stubbed, build proceeds
def add_layer(s):
    s = s.replace('def main():', 'def L9_probe(sc, d):\n    raise RuntimeError("real L9 ran unstubbed")\n\n\ndef main():', 1)
    return s.replace('    L7_sound(sc, d)\n', '    L7_sound(sc, d); L9_probe(sc, d)\n')
d = mutant_kit(add_layer)
try:
    layers9 = T.layer_names(d)
    r = T.run_main(d, 'fail')
    ok('mutant new layer L9_probe derived + stubbed, selftest FAIL still proceeds',
       'L9_probe' in layers9 and T.proceeded(r, layers9), {k: r[k] for k in ('exc', 'layers')})
finally:
    shutil.rmtree(d, ignore_errors=True)

# 4. mutant: helper called from main as well as its layer -> duplicate/helper refusal by name
d = mutant_kit(lambda s: s.replace('    L7_sound(sc, d)\n', '    L7_sound(sc, d); L2c_link_arrow_materials(sc, d, ap)\n'))
try:
    try:
        got = T.layer_names(d); ok('mutant helper L2c_link_arrow_materials in main refused by name', False, got)
    except AssertionError as e:
        ok('mutant helper L2c_link_arrow_materials in main refused by name',
           'L2c_link_arrow_materials' in str(e), e)
finally:
    shutil.rmtree(d, ignore_errors=True)

# 5. malformed: build_unit.py missing main -> refused by name, not empty list
d = tempfile.mkdtemp(prefix='selftest-info-nomain-')
try:
    open(os.path.join(d, 'build_unit.py'), 'w').write('def L0_render(sc, d):\n    pass\n')
    try:
        got = T.layer_names(d); ok('no main() refused by name', False, got)
    except AssertionError as e:
        ok('no main() refused by name', 'main' in str(e), e)
finally:
    shutil.rmtree(d, ignore_errors=True)

print('PROBE %s %d/%d' % ('PASS' if all(RES) else 'FAIL', sum(RES), len(RES)))
sys.exit(0 if all(RES) else 1)
