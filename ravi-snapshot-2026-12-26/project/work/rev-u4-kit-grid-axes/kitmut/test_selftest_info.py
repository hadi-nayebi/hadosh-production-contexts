#!/usr/bin/env python3
"""KIT-SELFTEST-CHECKS-OFF-BLENDER proof (Hadi's yes 21:19 Dec 25, "Blender never waits on code tests").

kit/build_unit.py main() runs kit/selftest_checks as INFORMATION: a FAIL or a crash is written beside the build
(<out>.selftest.json) and into scene['build']['selftest'], and the build carries on to the factory reset and every
layer. Plain Python, no Blender: fake bpy/mathutils in sys.modules, every bpy layer and verify stubbed. Nothing live is
written: OUT goes to a temp dir, and the C1 chunk scope (real kit/chunk_scope on the live unit3-build/spec, real dump)
writes its scoped copy into the temp dir too.

Cases
  1. stub selftest FAIL           -> build proceeds; side file + scene record verdict FAIL with the failures
  2. stub selftest raises         -> build proceeds; verdict CRASH with the error
  3. stub selftest PASS           -> build proceeds; verdict PASS (harness sound)
  4. REAL path, Unit 3 C1         -> real chunk_scope --range 1-842, real E.refuse_placeholder, real ci.check_fresh,
                                     REAL selftest_checks.run on the scoped spec; build proceeds whatever it says, and
                                     the side file carries its verdict and every failing check
  5. preflight is not on the path -> build_unit source never imports/calls preflight_build or dryrun_build, so a red
                                     preflight cannot stop the launch (case 4 ran with preflight red; see job evidence)
  6. KNOWN-BAD                    -> a copy of build_unit with the old `assert st['verdict'] == 'PASS'` refusal
                                     restored refuses on case 1 before the factory reset (the harness catches the
                                     original behaviour)
  7. source                       -> no `assert` on the selftest verdict and no skip flag remain in build_unit.py
  8. layers derived, not listed   -> the stubbed layer set is derived from main()'s own calls (layer_names);
                                     a layer wired into main() is covered automatically, and deleting a layer
                                     call from main() refuses by name instead of shrinking the expected set
                                     (KIT-SELFTEST-INFO-STANDIN: the old hand list missed L6d_camera_children)

usage: python3 kit/test_selftest_info.py        (case 4 ~10-60 s: run under render-slot/cpulock while a render runs)
"""
import ast, importlib.util, json, os, re, shutil, sys, tempfile, types

KIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KIT)
RES = []


def ok(name, cond, detail=''):
    RES.append((name, bool(cond)))
    print('%-4s %s%s' % ('PASS' if cond else 'FAIL', name, '' if cond else '  ' + str(detail)[:600]), flush=True)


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


def layer_names(kitdir):
    """The layers main() must run, derived from build_unit.py itself (KIT-SELFTEST-INFO-STANDIN): the L*
    functions main() calls, in call order. A hand-listed tuple drifted when L6d_camera_children was wired
    into main() (U3-GEN-BUILD/U3-BEAD-ON-ARROW) but not into this test, so the real L6d ran against the fake
    bpy and 7/13 cases failed. Derivation removes that bad state instead of extending the fake scene key by
    key: a new layer wired into main() is stubbed and asserted automatically. Refuses by name when main()'s
    calls are not exactly the module's L* definitions minus helpers (L* functions another layer calls, e.g.
    L2c_link_arrow_materials inside L2c_arrows), so deleting a layer call from main() cannot shrink the
    expected set silently. This judges plain-code sequencing only (does a red selftest stop main()?); the
    layers themselves are stubbed, so nothing here imitates Blender or duplicates a Blender-evaluated check."""
    src = open(os.path.join(kitdir, 'build_unit.py')).read()
    tree = ast.parse(src)
    defs = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
    layer_defs = [n.name for n in defs if re.match(r'L\d', n.name)]
    helpers = {c.func.id for n in defs if n.name in layer_defs for c in ast.walk(n)
               if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id in layer_defs
               and c.func.id != n.name}
    mains = [n for n in defs if n.name == 'main']
    assert mains, 'build_unit.py has no main() to derive layers from'
    calls = []

    class Calls(ast.NodeVisitor):
        def visit_Call(self, node):
            if isinstance(node.func, ast.Name) and node.func.id in layer_defs:
                calls.append(node.func.id)
            self.generic_visit(node)

    Calls().visit(mains[0])
    expected = [n for n in layer_defs if n not in helpers]
    assert sorted(calls) == sorted(expected) and len(calls) == len(set(calls)), (
        'main() layer calls differ from L* definitions minus helpers',
        'missing from main', [n for n in expected if n not in calls],
        'extra in main', [n for n in calls if n not in expected],
        'duplicated', sorted({n for n in calls if calls.count(n) > 1}))
    return calls


LAYERS = layer_names(KIT)


def load(kitdir, modname='build_unit_t'):
    for m in [m for m in list(sys.modules) if m in ('build_unit', modname, 'ci', 'chunk_scope', 'selftest_checks')]:
        del sys.modules[m]
    sys.path.insert(0, kitdir)
    try:
        spec = importlib.util.spec_from_file_location(modname, os.path.join(kitdir, 'build_unit.py'))
        B = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(B)
    finally:
        sys.path.remove(kitdir)
    return B


def run_main(kitdir, selftest=None, real=False):
    """selftest: 'fail' | 'crash' | 'pass' stub; real=True uses the live Unit 3 spec with --range 1-842 and the
    real selftest_checks / chunk_scope / refuse_placeholder / ci."""
    bpy, mu, sc, calls = fake_bpy()
    sys.modules['bpy'], sys.modules['mathutils'] = bpy, mu
    B = load(kitdir)
    tmp = tempfile.mkdtemp(prefix='selftest-info-')
    layers = layer_names(kitdir)
    layer_calls = []
    for n in layers:
        def stub(*a, _n=n, **k):
            layer_calls.append(_n)
            return 'cam' if _n == 'L6_camera' else {}
        setattr(B, n, stub)
    B.verify = lambda *a: {'stub': True}
    B.AL.verify_layer = lambda *a, **k: {'stub': True}
    real_spec = B.spec
    B.spec = lambda d, n: (real_spec(d, n) if real else {'inputs': {'stub': 'x'}})
    out = os.path.join(tmp, 'Picture-0X-GEN-test.blend')
    if real:
        import chunk_scope as CS
        orig_scope = CS.scope_spec
        CS.scope_spec = lambda d, a, b, dump, **k: orig_scope(d, a, b, dump, out_dir=os.path.join(tmp, 'spec-chunk'))
        argv = [os.path.join(ROOT, 'unit3-build', 'spec'), out, '--no-save', '--range', '1-842']
    else:
        B.E.refuse_placeholder = lambda *a, **k: None
        st = types.ModuleType('selftest_checks')
        if selftest == 'fail':
            st.run = lambda d: {'verdict': 'FAIL', 'passed': 1, 'total': 3,
                                'failed': ['camera rig vs reference', 'owner resolution'],
                                'results': [dict(kind='reference must PASS', check='camera rig vs reference', ok=False,
                                                 evidence={'worst_px': 9.9}),
                                            dict(kind='reference must PASS', check='owner resolution', ok=False,
                                                 evidence={'unknown': ['Vector | galleon']}),
                                            dict(kind='known-bad must FAIL', check='kb', ok=True, evidence={})]}
        elif selftest == 'crash':
            def boom(d):
                raise KeyError('Grid • size and history')
            st.run = boom
        else:
            st.run = lambda d: {'verdict': 'PASS', 'passed': 2, 'total': 2, 'failed': [], 'results': []}
        sys.modules['selftest_checks'] = st
        argv = [os.path.join(tmp, 'spec'), out, '--no-save']
    sys.argv = ['blender', '--'] + argv
    r = {'exc': None}
    try:
        B.main()
    except SystemExit as e:
        r['exc'] = 'SystemExit: %s' % e
    except BaseException as e:
        r['exc'] = '%s: %s' % (e.__class__.__name__, str(e)[:400])
    r['build'] = json.loads(sc['build']) if 'build' in sc else None
    r['calls'], r['layers'], r['log'] = calls, layer_calls, list(B.LOG)
    side = out + '.selftest.json'
    r['side'] = json.load(open(side)) if os.path.exists(side) else None
    shutil.rmtree(tmp, ignore_errors=True)
    return r


def proceeded(r, layers=LAYERS):
    return r['exc'] is None and 'factory' in r['calls'] and list(r['layers']) == list(layers) and r['build'] is not None


def old_refusal_kit():
    """temp kit: every live kit .py symlinked read-only; build_unit.py = live copy with the pre-change refusal
    (assert on the selftest verdict) put back right after selftest_info()."""
    d = tempfile.mkdtemp(prefix='selftest-info-kit-')
    for f in os.listdir(KIT):
        if f.endswith('.py') and f != 'build_unit.py':
            os.symlink(os.path.join(KIT, f), os.path.join(d, f))
    src = open(os.path.join(KIT, 'build_unit.py')).read()
    anchor = '    st_info = selftest_info(d, out)\n'
    assert anchor in src, 'anchor line missing in live build_unit.py'
    src = src.replace(anchor, anchor + "    assert st_info['verdict'] == 'PASS', ('build refused: check selftest failed', "
                                       "st_info['failed'])\n")
    open(os.path.join(d, 'build_unit.py'), 'w').write(src)
    return d


if __name__ == '__main__':
    r = run_main(KIT, 'fail')
    ok('1 selftest FAIL: build proceeds through factory reset and all %d layers' % len(LAYERS), proceeded(r), r)
    s = r['side'] or {}
    ok('1 side file <out>.selftest.json records verdict FAIL, both failing checks, blocks_build False',
       s.get('verdict') == 'FAIL' and s.get('blocks_build') is False
       and [f['check'] for f in s.get('failures', [])] == ['camera rig vs reference', 'owner resolution']
       and 'Vector | galleon' in s['failures'][1]['evidence'], s)
    b = ((r['build'] or {}).get('selftest') or {})
    ok("1 scene['build'].selftest records the same FAIL", b.get('verdict') == 'FAIL' and b.get('failed') == s.get('failed'), b)
    ok('1 log says information only', any('information only, does not block' in x for x in r['log']), r['log'][:6])

    r = run_main(KIT, 'crash')
    ok('2 selftest raises: build proceeds', proceeded(r), r)
    s = r['side'] or {}
    ok('2 side file records verdict CRASH with the error', s.get('verdict') == 'CRASH'
       and 'Grid • size and history' in s.get('error', ''), s)

    r = run_main(KIT, 'pass')
    ok('3 selftest PASS: build proceeds, verdict PASS recorded', proceeded(r) and (r['side'] or {}).get('verdict') == 'PASS', r)

    r = run_main(KIT, real=True)
    s = r['side'] or {}
    ok('4 REAL Unit 3 C1 (--range 1-842, real chunk_scope/refuse_placeholder/ci/selftest_checks): build proceeds',
       proceeded(r), {k: r[k] for k in ('exc', 'calls', 'layers')})
    ok('4 REAL C1: side file carries the real selftest verdict and every failing check',
       s.get('verdict') in ('PASS', 'FAIL', 'CRASH') and len(s.get('failures', [])) == len(s.get('failed', []))
       and (r['build'] or {}).get('chunk', {}).get('range') is not None, s)
    print('     real C1 selftest verdict:', s.get('verdict'), '%s/%s' % (s.get('passed'), s.get('total')),
          json.dumps(s.get('failed') or s.get('error'), ensure_ascii=False)[:900])

    src = open(os.path.join(KIT, 'build_unit.py')).read()
    tree = ast.parse(src)
    imported = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names} | \
               {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
    ok('5 build_unit never imports preflight_build or dryrun_build (a red preflight cannot stop the launch)',
       not ({'preflight_build', 'dryrun_build'} & imported), imported)

    d = old_refusal_kit()
    try:
        r = run_main(d, 'fail')
        ok('6 KNOWN-BAD reproduced: build_unit with the old verdict assert refuses before the factory reset',
           r['exc'] and 'build refused' in r['exc'] and 'factory' not in r['calls'], r)
    finally:
        shutil.rmtree(d, ignore_errors=True)

    asserts = [n for n in ast.walk(tree) if isinstance(n, ast.Assert)
               and ('selftest' in ast.unparse(n).lower() or 'verdict' in ast.unparse(n.test))]
    ok('7 no assert on the selftest verdict left in build_unit.py', not asserts, [ast.unparse(a) for a in asserts])
    ok('7 no skip flag: argv never consulted for a selftest/check switch',
       not re.search(r"'--(no|skip)[-_](selftest|check)", src), 'skip flag found')

    ok('8 layers derived from main(): %d layers, each once, incl. every L* main() calls' % len(LAYERS),
       len(LAYERS) == len(set(LAYERS)) and LAYERS == layer_names(KIT), LAYERS)
    print('     derived layers:', LAYERS)

    bad = [n for n, c in RES if not c]
    print('SELFTEST-INFO PROOF %s %d/%d' % ('FAIL' if bad else 'PASS', len(RES) - len(bad), len(RES)))
    sys.exit(1 if bad else 0)
