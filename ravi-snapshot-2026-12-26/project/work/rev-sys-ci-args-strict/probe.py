import importlib.util, sys
spec = importlib.util.spec_from_file_location('ci', 'kit/ci.py')
ci = importlib.util.module_from_spec(spec); spec.loader.exec_module(ci)
ran = []
ci.run = lambda *a, **k: ran.append(a) or {'snapshot': None, 'results': [], 'suites': {}, 'kit_changed_during_run': [], 'discovery_problems': [], 'verdict': 'PASS', 'passed': 0, 'total': 0, 'wall_s': 0.0}
ci.check_fresh = lambda *a, **k: (True, 'fresh')
ci.write_last = lambda *a, **k: None
cases = [
    # (argv, expected rc or 'run')
    (['--help'], 0), (['-h'], 0), (['--help', '--bogus'], 0), (['--bogus', '--help'], 2),
    (['--teir', 'film'], 2), (['--require-x'], 2), (['-x'], 2), (['--'], 2), (['film'], 2),
    (['--suite'], 2), (['--tier'], 2), (['--suite='], 2), (['--suite', '--tier', 'film'], 2),
    (['--suite', 'bogus'], 2), (['--suite', 'kit,bogus'], 2), (['--suite', 'kit,'], 2),
    (['--suite', ',kit'], 2), (['--tier', 'bogus'], 2), (['--tier='], 2),
    (['--serial', '--parallel'], 2), (['--serial', '--serial'], 2),
    (['--suite', 'kit', '--suite', 'ops'], 2), (['--list', '--list'], 2),
    (['--list', '--require'], 2), (['--require', '--serial'], 2), (['--list', '--tier', 'film'], 2),
    (['--list=x'], 2), (['--help=x'], 2), (['-h=x'], 2), (['--suite', '-kit'], 2),
    (['--tier', 'film', '--tier', 'report'], 2),
    (['--list'], 0), (['--require'], 0),
    (['--suite=kit'], 'run'), (['--suite', 'kit,ops', '--tier=report', '--parallel'], 'run'),
    ([], 'run'), (['--serial'], 'run'),
]
fails = 0
for argv, want in cases:
    before = len(ran)
    rc = ci.main(argv)
    got = 'run' if len(ran) > before else rc
    ok = got == want
    if not ok: fails += 1
    print(('PASS' if ok else 'FAIL'), argv, 'want', want, 'got', got)
print('FAILURES', fails if fails else 'none', f'{len(cases)-fails}/{len(cases)}')
sys.exit(1 if fails else 0)
