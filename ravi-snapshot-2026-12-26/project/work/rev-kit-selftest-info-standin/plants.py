#!/usr/bin/env python3
"""Reviewer plants for REV-KIT-SELFTEST-INFO-STANDIN, temp kit copies only (real copy of build_unit.py)."""
import importlib.util, os, shutil, sys, tempfile
KIT = os.path.expanduser('~/workspace/projects/section-zero-blender/kit')
spec = importlib.util.spec_from_file_location('tsi', os.path.join(KIT, 'test_selftest_info.py'))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
RES=[]
def ok(name, cond, detail=''):
    RES.append(bool(cond)); print('%-4s %s%s' % ('PASS' if cond else 'FAIL', name, '' if cond else '  '+str(detail)[:400]))
def mutant(transform):
    d = tempfile.mkdtemp(prefix='rev-selftest-info-')
    for f in os.listdir(KIT):
        if f.endswith('.py') and f != 'build_unit.py':
            os.symlink(os.path.join(KIT, f), os.path.join(d, f))
    src = open(os.path.join(KIT, 'build_unit.py')).read()
    open(os.path.join(d, 'build_unit.py'), 'w').write(transform(src))
    return d
def refused(name, d, needle):
    try:
        got = T.layer_names(d); ok(name, False, got)
    except AssertionError as e:
        ok(name, needle in str(e), e)
    finally:
        shutil.rmtree(d, ignore_errors=True)

# 1 duplicate layer call in main refused by name
refused('duplicate L7_sound call in main refused by name',
        mutant(lambda s: s.replace('    L7_sound(sc, d)\n', '    L7_sound(sc, d); L7_sound(sc, d)\n')), 'duplicated')
# 2 alias call: derivation sees missing L7, refuses (loud, not silent shrink)
refused('alias call f=L7_sound refused as missing by name',
        mutant(lambda s: s.replace('    L7_sound(sc, d)\n', '    f = L7_sound; f(sc, d)\n')), 'L7_sound')
# 3 non-L raising layer wired into main: not derived/stubbed, runs real, proceeded False (loud)
d = mutant(lambda s: s.replace('def main():', 'def probe_layer(sc, d):\n    raise RuntimeError("real probe_layer ran")\n\n\ndef main():', 1)
                     .replace('    L7_sound(sc, d)\n', '    L7_sound(sc, d); probe_layer(sc, d)\n'))
try:
    layers = T.layer_names(d); r = T.run_main(d, 'fail')
    ok('non-L raising layer in main fails loud (proceeded False)',
       'probe_layer' not in layers and not T.proceeded(r, layers), {k: r[k] for k in ('exc','layers')})
finally:
    shutil.rmtree(d, ignore_errors=True)
# 4 non-L no-op layer: derived set excludes it, proceeded True (documented convention hole)
d = mutant(lambda s: s.replace('def main():', 'def probe_layer(sc, d):\n    pass\n\n\ndef main():', 1)
                     .replace('    L7_sound(sc, d)\n', '    L7_sound(sc, d); probe_layer(sc, d)\n'))
try:
    layers = T.layer_names(d); r = T.run_main(d, 'fail')
    print('     NOTE non-L no-op layer: derived excludes it =', 'probe_layer' not in layers,
          '; proceeded =', T.proceeded(r, layers))
    ok('non-L no-op layer shape measured (archive candidate)', 'probe_layer' not in layers, layers)
finally:
    shutil.rmtree(d, ignore_errors=True)
# 5 async L9 layer: not a FunctionDef, excluded from defs and calls, no refusal (measured)
d = mutant(lambda s: s.replace('def main():', 'async def L9_probe(sc, d):\n    raise RuntimeError("async")\n\n\ndef main():', 1)
                     .replace('    L7_sound(sc, d)\n', '    L7_sound(sc, d); L9_probe(sc, d)\n'))
try:
    layers = T.layer_names(d)
    print('     NOTE async L9_probe in derived =', 'L9_probe' in layers)
    ok('async layer shape measured (archive candidate)', 'L9_probe' not in layers, layers)
finally:
    shutil.rmtree(d, ignore_errors=True)
# 6 dead-branch call makes L7 a helper; main call removed: derivation passes, L7 unasserted (measured)
d = mutant(lambda s: s.replace('    L7_sound(sc, d)\n', '')
                     .replace('def L2c_arrows', 'def L2c_arrows', 1))
# inject dead call inside L2c_arrows body: after its def line
src = open(os.path.join(d, 'build_unit.py')).read().split('\n')
for i, line in enumerate(src):
    if line.startswith('def L2c_arrows'):
        src.insert(i+1, '    if False: L7_sound(sc, d)')
        break
open(os.path.join(d, 'build_unit.py'), 'w').write('\n'.join(src))
try:
    layers = T.layer_names(d)
    print('     NOTE dead-branch helper: L7_sound in derived =', 'L7_sound' in layers)
    ok('dead-branch helper shape measured (archive candidate)', 'L7_sound' not in layers, layers)
finally:
    shutil.rmtree(d, ignore_errors=True)
# 7 missing build_unit.py fails closed (FileNotFoundError naming the path)
d = tempfile.mkdtemp(prefix='rev-selftest-info-empty-')
try:
    try:
        got = T.layer_names(d); ok('missing build_unit.py fails closed', False, got)
    except FileNotFoundError as e:
        ok('missing build_unit.py fails closed naming path', 'build_unit.py' in str(e), e)
finally:
    shutil.rmtree(d, ignore_errors=True)
# 8 wrong-type kitdir fails closed
try:
    got = T.layer_names(None); ok('kitdir None fails closed', False, got)
except TypeError as e:
    ok('kitdir None fails closed (TypeError)', True)
print('PLANTS %s %d/%d' % ('PASS' if all(RES) else 'FAIL', sum(RES), len(RES)))
sys.exit(0 if all(RES) else 1)
