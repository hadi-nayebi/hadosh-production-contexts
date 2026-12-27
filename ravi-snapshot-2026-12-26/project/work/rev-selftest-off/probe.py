"""REV-KIT-SELFTEST-CHECKS-OFF-BLENDER independent probes (reviewer, Dec 25 2026). Temp kit copies only.
Uses the builder's harness functions (run_main/proceeded/load) but my own mutants and selftest shapes."""
import os, sys, time, types, shutil, tempfile, json
KIT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'kit'))
ROOT = os.path.dirname(KIT)
sys.path.insert(0, KIT)
import test_selftest_info as T

src = open(os.path.join(KIT, 'build_unit.py')).read()
OUT = []
def rep(name, ok, detail=''):
    OUT.append((name, ok)); print('%-5s %s %s' % ('OK' if ok else 'HOLE', name, ('' if ok else str(detail)[:500])), flush=True)

def kit_with(new_src=None, extra=None):
    d = tempfile.mkdtemp(prefix='rev-stoff-kit-')
    for f in os.listdir(KIT):
        if f.endswith('.py') and f != 'build_unit.py' and not (extra and f in extra):
            os.symlink(os.path.join(KIT, f), os.path.join(d, f))
    open(os.path.join(d, 'build_unit.py'), 'w').write(new_src or src)
    for f, s in (extra or {}).items():
        open(os.path.join(d, f), 'w').write(s)
    return d

def stub_run(d, shape):
    """run build main with a custom selftest_checks module shape."""
    orig = T.run_main
    st = types.ModuleType('selftest_checks')
    if shape == 'sysexit':
        def r(dd): raise SystemExit(1)
    elif shape == 'kbint':
        def r(dd): raise KeyboardInterrupt()
    elif shape == 'garbled':
        r = lambda dd: {'verdict': 'FAIL'}      # missing keys -> KeyError inside selftest_info try
    elif shape == 'none':
        r = lambda dd: None
    st.run = r
    # reuse harness with 'pass' then swap module after load: emulate by monkeypatching sys.modules hook
    real_load = T.load
    def load(kitdir, modname='build_unit_t'):
        B = real_load(kitdir, modname); sys.modules['selftest_checks'] = st; return B
    T.load = load
    try:
        rr = T.run_main(d, 'pass')
    finally:
        T.load = real_load
    return rr

# P2 garbled / None result shapes must still proceed and record CRASH
for shape in ('garbled', 'none'):
    r = stub_run(KIT, shape)
    rep('P2 selftest returns %s: build proceeds, verdict CRASH recorded' % shape,
        T.proceeded(r) and (r['side'] or {}).get('verdict') == 'CRASH', {k: r[k] for k in ('exc', 'side')})
# P3 BaseException shapes (not Exception): does the build stop?
for shape in ('sysexit',):
    r = stub_run(KIT, shape)
    rep('P3 selftest raises SystemExit: build proceeds', T.proceeded(r), {k: r[k] for k in ('exc',)})

# P4 my own mutants of the refusal: each must be caught by the harness (build does not proceed or side wrong)
anchor = '    st_info = selftest_info(d, out)\n'
assert src.count(anchor) == 1
M = {
 'raise on FAIL': anchor + "    if st_info['verdict'] != 'PASS':\n        raise RuntimeError('selftest refused')\n",
 'sys.exit on not PASS': anchor + "    if st_info['verdict'] != 'PASS':\n        sys.exit(3)\n",
 'silent return before Blender on CRASH': anchor + "    if st_info['verdict'] == 'CRASH':\n        return\n",
 'preflight import refusing': anchor + "    import preflight_build\n",
}
for name, rep_line in M.items():
    d = kit_with(src.replace(anchor, rep_line),
                 extra={'preflight_build.py': "raise SystemExit('preflight FAIL (planted red preflight)')\n"} if 'preflight' in name else None)
    caught = []
    for mode in ('fail', 'crash', 'pass'):
        r = T.run_main(d, mode)
        caught.append(not T.proceeded(r))
    shutil.rmtree(d, ignore_errors=True)
    rep('P4 mutant "%s" detected by harness (some mode stops)' % name, any(caught), caught)

# P5 red preflight on LIVE kit path: plant a preflight_build that exits non-zero at import, real build path proceeds
d = kit_with(extra={'preflight_build.py': "raise SystemExit('preflight FAIL (planted red preflight)')\n",
                    'dryrun_build.py': "raise SystemExit('dry run FAIL (planted)')\n"})
r = T.run_main(d, 'fail')
rep('P5 planted red preflight + red dryrun modules in kit: build proceeds', T.proceeded(r), r.get('exc'))
shutil.rmtree(d, ignore_errors=True)

# P6 ci.check_fresh raising SystemExit (BaseException) -- outside this job's claim but on the same path
d = kit_with(extra={'ci.py': "def check_fresh(*a, **k):\n    raise SystemExit('ci red')\n"})
r = T.run_main(d, 'pass')
rep('P6 ci.check_fresh raising SystemExit: build proceeds', T.proceeded(r), r.get('exc'))
shutil.rmtree(d, ignore_errors=True)

# P1 timing of the real selftest on scoped C1 spec (cost inside the Blender session)
import chunk_scope as CS
tmp = tempfile.mkdtemp(prefix='rev-stoff-c1-')
dd, scope = CS.scope_spec(os.path.join(ROOT, 'unit3-build', 'spec'), 1, 842, CS.default_dump(os.path.join(ROOT, 'unit3-build', 'spec')), out_dir=os.path.join(tmp, 'spec-chunk'))
import selftest_checks
t0 = time.time(); st = selftest_checks.run(dd); dt = time.time() - t0
print('P1 real C1 selftest_checks.run: %s %s/%s in %.1f s (runs inside the Blender session before the factory reset)' % (st['verdict'], st['passed'], st['total'], dt))
shutil.rmtree(tmp, ignore_errors=True)
print('PROBES', sum(o for _, o in OUT), '/', len(OUT))
