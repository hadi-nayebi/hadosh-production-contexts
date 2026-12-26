#!/usr/bin/env python3
"""KIT-BUILD-NO-CI-GATE proof: kit/build_unit.py main() proceeds when kit CI is stale (and when the CI reader
crashes), records the CI state in scene['build'] as information, and the ORIGINAL build_unit (work copy
build_unit.py.orig) refuses on the same stale CI (known-bad reproduced). Plain Python, no Blender: a fake bpy /
mathutils are put in sys.modules, every layer and verify are stubbed, ci.check_fresh / ci.require_fresh are
replaced in the imported ci module. Never edits a live file; the .orig copy is imported from a temp dir that
links the rest of kit/ read-only.

usage: python3 work/no-ci-gate/test_build_no_ci_gate.py
"""
import importlib, json, os, shutil, sys, tempfile, types

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(os.path.dirname(HERE))
KIT = os.path.join(PROJECT, 'kit')
RES = []


def ok(name, cond, detail=''):
    RES.append((name, bool(cond)))
    print('%-4s %s%s' % ('PASS' if cond else 'FAIL', name, '' if cond else '  ' + str(detail)[:400]))


class Scene(dict):
    pass


def fake_bpy():
    bpy = types.ModuleType('bpy')
    sc = Scene()
    calls = []
    bpy.context = types.SimpleNamespace(scene=sc)
    bpy.ops = types.SimpleNamespace(wm=types.SimpleNamespace(
        read_factory_settings=lambda **k: calls.append('factory'),
        save_as_mainfile=lambda **k: calls.append('save')))
    bpy.data = types.SimpleNamespace()
    mu = types.ModuleType('mathutils')
    mu.Matrix = object
    return bpy, mu, sc, calls


def load(kitdir, modname):
    for m in [m for m in list(sys.modules) if m in ('build_unit', 'build_unit_orig', 'ci', 'chunk_scope')]:
        del sys.modules[m]
    sys.path.insert(0, kitdir)
    try:
        spec = importlib.util.spec_from_file_location(modname, os.path.join(kitdir, 'build_unit.py'))
        B = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(B)
    finally:
        sys.path.remove(kitdir)
    return B


def run_main(kitdir, ci_mode):
    bpy, mu, sc, calls = fake_bpy()
    sys.modules['bpy'], sys.modules['mathutils'] = bpy, mu
    B = load(kitdir, 'build_unit_t')
    import ci as CI
    if ci_mode == 'stale':
        CI.check_fresh = lambda *a, **k: (False, 'film code changed since last CI PASS (SHA-256): build_unit.py')
    elif ci_mode == 'crash':
        def boom(*a, **k):
            raise RuntimeError('ci reader exploded')
        CI.check_fresh = boom
    elif ci_mode == 'fresh':
        CI.check_fresh = lambda *a, **k: (True, 'film checks PASS, fresh')
    # the real ci.require_fresh looks check_fresh up in ci's module globals, so the replacement above is what the
    # ORIGINAL build_unit's require_fresh() sees too
    stub = lambda *a, **k: None
    for n in ('L0_render', 'L2_assets', 'L3_desk_words', 'L4_anim', 'L5_look', 'L6b_rigs', 'L7_sound'):
        setattr(B, n, stub)
    B.L1_sets = lambda *a: {}
    B.L4b_hide = lambda *a: {}
    B.L5b_fades = lambda *a: {}
    B.L6_camera = lambda *a: 'cam'
    B.verify = lambda *a: {'stub': True}
    B.spec = lambda d, n: {'inputs': {'stub': 'x'}}
    B.E.refuse_placeholder = stub
    st = types.ModuleType('selftest_checks')
    st.run = lambda d: {'verdict': 'PASS', 'passed': 1, 'total': 1, 'failed': []}
    sys.modules['selftest_checks'] = st
    tmp = tempfile.mkdtemp(prefix='nocigate-')
    sys.argv = ['blender', '--', os.path.join(tmp, 'spec'), os.path.join(tmp, 'Out-GEN.blend'), '--no-save']
    out = {'exc': None}
    try:
        B.main()
    except SystemExit as e:
        out['exc'] = 'SystemExit: %s' % e
    except Exception as e:
        out['exc'] = '%s: %s' % (e.__class__.__name__, e)
    out['build'] = json.loads(sc['build']) if 'build' in sc else None
    out['calls'] = calls
    out['log'] = list(B.LOG)
    shutil.rmtree(tmp, ignore_errors=True)
    return out


def _req(CI):
    ok_, why = CI.check_fresh()
    if not ok_:
        raise SystemExit('CI GATE REFUSED: ' + why)
    print('CI GATE OK:', why)


def orig_kit():
    """temp kit dir: every live kit .py linked read-only, build_unit.py = the pre-change copy."""
    d = tempfile.mkdtemp(prefix='nocigate-kit-')
    for f in os.listdir(KIT):
        if f.endswith('.py') and f != 'build_unit.py':
            os.symlink(os.path.join(KIT, f), os.path.join(d, f))
    shutil.copy(os.path.join(HERE, 'build_unit.py.orig'), os.path.join(d, 'build_unit.py'))
    return d


if __name__ == '__main__':
    for mode in ('stale', 'crash', 'fresh'):
        r = run_main(KIT, mode)
        ok('new build_unit, CI %s: main() reaches BUILD OK (no refusal), factory reset ran' % mode,
           r['exc'] is None and 'factory' in r['calls'] and r['build'] is not None, r)
        b = (r['build'] or {}).get('ci') or {}
        want = {'stale': False, 'crash': None, 'fresh': True}[mode]
        ok('new build_unit, CI %s: scene[build].ci records fresh=%r with the reason (information only)' % (mode, want),
           b.get('fresh') is want and isinstance(b.get('why'), str) and b['why'], b)
        ok('new build_unit, CI %s: log line says information only' % mode,
           any('information only' in str(x) for x in r['log']), r['log'][:3])
    ok('new build_unit: source has no ci.require_fresh() call left',
       'ci.require_fresh()' not in open(os.path.join(KIT, 'build_unit.py')).read())
    d = orig_kit()
    try:
        r = run_main(d, 'stale')
        ok('KNOWN-BAD reproduced: ORIGINAL build_unit refuses on stale CI before Blender work (CI GATE REFUSED)',
           r['exc'] and 'CI GATE REFUSED' in r['exc'] and 'factory' not in r['calls'], r)
        r = run_main(d, 'fresh')
        ok('ORIGINAL build_unit with fresh CI: reaches BUILD OK (harness itself sound)',
           r['exc'] is None and r['build'] is not None, r)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    bad = [n for n, c in RES if not c]
    print('NO-CI-GATE BUILD PROOF %s %d/%d' % ('FAIL' if bad else 'PASS', len(RES) - len(bad), len(RES)))
    sys.exit(1 if bad else 0)
