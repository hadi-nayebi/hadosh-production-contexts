#!/usr/bin/env python3
"""SYS-CI-ARGS-STRICT probe: ci.main must refuse unknown args by name (exit 2),
print usage for --help/-h, and never start a run on a bad invocation.
run/check_fresh/write_last are stubbed: no CI run, no ci-last.json write."""
import contextlib, io, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'kit'))
import ci

calls = []
def fake_run(suites=('kit', 'ops'), checks=None, serial=None, **kw):
    calls.append(('run', suites, serial, None if checks is None else len(checks)))
    return {'snapshot': None, 'results': [], 'suites': {}, 'kit_changed_during_run': [],
            'discovery_problems': [], 'verdict': 'PASS', 'passed': 0, 'total': 0, 'wall_s': 0.0}
ci.run = fake_run
ci.check_fresh = lambda *a, **k: (True, 'stub')
ci.write_last = lambda rep: calls.append(('write_last',))

fails = []
def case(argv, want_rc, want_run, want_text=None):
    calls.clear()
    out, err = io.StringIO(), io.StringIO()
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = ci.main(list(argv))
    except Exception as e:  # crash is a failure, named
        rc, err = 'CRASH %s: %s' % (type(e).__name__, e), io.StringIO()
    ran = any(c[0] == 'run' for c in calls)
    text = out.getvalue() + err.getvalue()
    ok = rc == want_rc and ran == want_run and (want_text is None or want_text in text)
    print('%-38s rc=%r run=%s %s' % (' '.join(argv) or '(none)', rc, ran, 'ok' if ok else 'FAIL'))
    if not ok:
        fails.append(argv)
        print('   want rc=%r run=%s text~%r; got text: %s' % (want_rc, want_run, want_text, text[:300]))

# known-bads from the job brief: must not start a run
case(['--help'], 0, False, 'Usage')
case(['-h'], 0, False, 'Usage')
case(['--teir', 'film'], 2, False, '--teir')
case(['--require-x'], 2, False, '--require-x')
# hostile shapes
case(['--bogus'], 2, False, '--bogus')
case(['positional'], 2, False, 'positional')
case(['-x'], 2, False, '-x')
case(['--'], 2, False, '--')
case(['--suite'], 2, False, '--suite')
case(['--tier'], 2, False, '--tier')
case(['--suite', '--tier', 'film'], 2, False, '--suite')
case(['--suite='], 2, False, '--suite')
case(['--suite', 'bogus'], 2, False, 'bogus')
case(['--suite', 'kit,bogus'], 2, False, 'bogus')
case(['--tier', 'bogus'], 2, False, 'bogus')
case(['--serial', '--parallel'], 2, False, '--parallel')
case(['--suite', 'kit', '--suite', 'ops'], 2, False, '--suite')
case(['--list', '--require'], 2, False, '--require')
case(['--require', '--serial'], 2, False, '--serial')
case(['--list', '--bogus'], 2, False, '--bogus')
case(['--help', '--bogus'], 0, False, 'Usage')   # argparse order: help fires first
case(['--bogus', '--help'], 2, False, '--bogus')
# honest invocations still work
case([], 0, True)
case(['--suite', 'kit'], 0, True)
case(['--suite=kit,ops'], 0, True)
case(['--tier', 'film'], 0, True)
case(['--tier=report', '--serial'], 0, True)
case(['--parallel'], 0, True)
case(['--list'], 0, False)
case(['--require'], 0, False, 'CI GATE OK')

print('FAILURES:', fails if fails else 'none')
sys.exit(1 if fails else 0)
