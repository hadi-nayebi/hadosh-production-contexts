#!/usr/bin/env python3
"""Section Zero CI: one command runs every plain-Python self-test in parallel (SYS-CI-RUNNER, Dec 25 2026).

Practice: continuous integration - every change is verified by one automated, self-testing build that runs fast
and gates what comes next; a red build stops the line (Fowler, "Continuous Integration", martinfowler.com;
Humble & Farley, "Continuous Delivery": commit stage < ~10 min, fail fast, keep the build green).

Usage
  python3 kit/ci.py                 run suites kit + ops, write kit/ci-last.json, exit 1 on any FAIL
  python3 kit/ci.py --suite kit     only the kit suite (the one that gates Blender sessions)
  python3 kit/ci.py --list          list checks
  python3 kit/ci.py --require       exit 0 only if ci-last.json kit suite is PASS and newer than every kit/*.py
                                    (SHA-256 of every kit/*.py must equal those recorded by that run;
                                    the project is not a git repo. Blender launchers call this; build_unit.py calls
                                    require_fresh())
Blender-only self-tests (import bpy: selftest.py, selftest_arrows/asset_place/eval_state/labels/origin_grid,
test_unit1_regression) are NOT here: they run inside the admitted Blender session, not in CI.
"""
import hashlib, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

KIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KIT)
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
AUDIO_PY = os.path.expanduser('~/workspace/tools/audioenv/bin/python3')
SCRATCH = os.path.join(ROOT, 'work', 'ci-scratch')          # never /tmp (shared 512 MB tmpfs)
LAST = os.path.join(KIT, 'ci-last.json')
PY = sys.executable if not sys.executable.endswith('blender') else 'python3'

# (suite, name, cwd, argv, timeout_s)
CHECKS = [
    ('kit', 'build-checks',      ROOT, [PY, 'kit/selftest_checks.py'], 120),
    ('kit', 'encode-splice',     ROOT, [PY, 'kit/selftest_encode_splice.py'], 240),
    ('kit', 'eval-state-plain',  ROOT, [PY, 'kit/selftest_eval_state_plain.py'], 60),
    ('kit', 'grid-asset-pure',   ROOT, [PY, 'kit/selftest_grid_asset.py'], 60),
    ('kit', 'overlap-stable',    ROOT, [PY, 'kit/selftest_overlap_stable.py'], 180),
    ('kit', 'sparse-keys',       ROOT, [PY, 'kit/selftest_sparse_keys.py'], 60),
    ('kit', 'loudness',          ROOT, [AUDIO_PY, 'kit/selftest_loudness.py'], 120),
    ('kit', 'audio',             ROOT, [AUDIO_PY, 'kit/audio.py'], 120),
    ('kit', 'fades',             ROOT, [PY, 'kit/selftest_fades.py'], 180),
    ('kit', 'u2-check-fades',    ROOT, [PY, 'unit2-build/check_fades.py', '--selftest'], 180),
    ('kit', 'presence',          ROOT, [PY, 'kit/selftest_presence.py', '--old-dir', 'kit/selftest_fixtures/pre-presence'], 120),
    ('kit', 'compare-gen',       ROOT, [PY, 'unit1-build/selftest_compare_gen.py', os.path.join(SCRATCH, 'compare')], 600),
    ('kit', 'set-expose-compare', ROOT, [PY, 'unit1-build/test_set_expose_compare.py'], 60),
    ('kit', 'gate-motion-audit', os.path.join(ROOT, 'origin-grid', 'stability'), [PY, 'tests/test_motion_audit.py'], 300),
    ('kit', 'u2-check-dump',     ROOT, [PY, 'unit2-build/check_dump.py', '--selftest'], 60),
    ('kit', 'u2-look-auto',      ROOT, [PY, 'unit2-build/test_look_auto.py'], 60),
    ('ops', 'drift',             OPS, [PY, 'test_drift.py'], 120),
    ('ops', 'constraint',        OPS, [PY, 'test_constraint.py'], 60),
    ('ops', 'rules-0155',        OPS, [PY, 'test_rules_0155.py'], 60),
    ('ops', 'method-panel',      OPS, [PY, 'test_method_panel.py'], 60),
    ('ops', 'focus',             OPS, [PY, 'test_focus.py'], 60),
]


def kit_newest():
    """Newest mtime over kit/*.py (the code CI vouches for)."""
    fs = [os.path.join(KIT, f) for f in os.listdir(KIT) if f.endswith('.py')]
    newest = max(fs, key=os.path.getmtime)
    return os.path.getmtime(newest), os.path.basename(newest)


def kit_hashes(kit_dir=KIT):
    """SHA-256 of every kit/*.py. The project is not a git repo, so freshness is content, not mtime or git."""
    out = {}
    for f in sorted(os.listdir(kit_dir)):
        if f.endswith('.py'):
            with open(os.path.join(kit_dir, f), 'rb') as fh:
                out[f] = hashlib.sha256(fh.read()).hexdigest()
    return out


def run_one(c, jobs_env):
    suite, name, cwd, argv, to = c
    t0 = time.time()
    try:
        p = subprocess.run(['nice', '-n', '15'] + argv, cwd=cwd, capture_output=True, text=True, timeout=to,
                           env=jobs_env)
        rc, out = p.returncode, (p.stdout + p.stderr)
    except subprocess.TimeoutExpired as e:
        rc, out = 124, 'TIMEOUT after %ds\n%s' % (to, (e.stdout or b'')[-2000:] if isinstance(e.stdout, bytes) else (e.stdout or ''))
    except FileNotFoundError as e:
        rc, out = 127, str(e)
    tail = [l for l in out.strip().splitlines() if l.strip()][-6:]
    return dict(suite=suite, name=name, verdict='PASS' if rc == 0 else 'FAIL', rc=rc,
                seconds=round(time.time() - t0, 1), tail=tail, cmd=' '.join(argv), cwd=cwd)


def run(suites=('kit', 'ops'), workers=3, checks=None):
    os.makedirs(SCRATCH, exist_ok=True)
    sel = [c for c in (checks or CHECKS) if c[0] in suites]
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', TMPDIR=SCRATCH)
    start_mtime, start_newest = kit_newest()
    start_hashes = kit_hashes()
    t0 = time.time()
    # longest first so the wall time is ~ the slowest check, not their sum
    sel.sort(key=lambda c: -c[4])
    with ThreadPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(lambda c: run_one(c, env), sel))
    res.sort(key=lambda r: (r['suite'], r['name']))
    end_hashes = kit_hashes()
    per = {s: ('PASS' if all(r['verdict'] == 'PASS' for r in res if r['suite'] == s) else 'FAIL')
           for s in suites}
    rep = dict(verdict='PASS' if all(v == 'PASS' for v in per.values()) else 'FAIL', suites=per,
               started=t0, finished=time.time(), wall_s=round(time.time() - t0, 1),
               started_local=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(t0)),
               kit_newest_mtime_at_start=start_mtime, kit_newest_file=start_newest,
               kit_sha256=start_hashes,
               kit_changed_during_run=sorted(f for f in set(start_hashes) | set(end_hashes)
                                             if start_hashes.get(f) != end_hashes.get(f)),
               passed=sum(r['verdict'] == 'PASS' for r in res), total=len(res), results=res)
    if rep['kit_changed_during_run']:      # a kit edit mid-run means CI did not test the code now on disk
        rep['verdict'] = 'FAIL'
        per['kit'] = 'FAIL'
    return rep


def write_last(rep, path=LAST):
    prev = {}
    if os.path.exists(path):
        try:
            prev = json.load(open(path))
        except Exception:
            prev = {}
    # keep the last known kit-suite result if this run did not include the kit suite
    if 'kit' not in rep['suites'] and prev.get('kit'):
        rep['kit'] = prev['kit']
    elif 'kit' in rep['suites']:
        rep['kit'] = dict(verdict=rep['suites']['kit'], finished=rep['finished'],
                          kit_newest_mtime_at_start=rep['kit_newest_mtime_at_start'], kit_sha256=rep['kit_sha256'])
    tmp = path + '.tmp'
    json.dump(rep, open(tmp, 'w'), indent=1)
    os.replace(tmp, path)


def check_fresh(path=LAST, kit_dir=KIT):
    """(ok, reason). OK only if the kit suite passed and no kit/*.py changed since that run started."""
    if not os.path.exists(path):
        return False, 'no ci-last.json - run: python3 kit/ci.py'
    try:
        rep = json.load(open(path))
    except Exception as e:
        return False, 'ci-last.json unreadable (%s)' % e
    k = rep.get('kit') or {}
    if k.get('verdict') != 'PASS':
        return False, 'last kit CI verdict is %s - fix the failing check first' % k.get('verdict')
    if not k.get('kit_sha256'):
        return False, 'ci-last.json has no kit SHA-256 list - rerun python3 kit/ci.py'
    now = kit_hashes(kit_dir)
    changed = sorted(f for f in set(now) | set(k['kit_sha256']) if now.get(f) != k['kit_sha256'].get(f))
    if changed:
        return False, 'kit changed since last CI PASS (SHA-256): %s - rerun python3 kit/ci.py' % ', '.join(changed[:8])
    return True, 'kit CI PASS, fresh'


def require_fresh(path=LAST):
    ok, why = check_fresh(path)
    if not ok:
        raise SystemExit('CI GATE REFUSED: ' + why)
    print('CI GATE OK:', why)


def main(a):
    if '--list' in a:
        for c in CHECKS:
            print(c[0], c[1], ' '.join(c[3]))
        return 0
    if '--require' in a:
        ok, why = check_fresh()
        print(('CI GATE OK: ' if ok else 'CI GATE REFUSED: ') + why)
        return 0 if ok else 1
    suites = tuple(a[a.index('--suite') + 1].split(',')) if '--suite' in a else ('kit', 'ops')
    rep = run(suites)
    for r in rep['results']:
        print('%-4s %-4s %-20s %6.1fs  %s' % (r['verdict'], r['suite'], r['name'], r['seconds'],
                                             '' if r['verdict'] == 'PASS' else (r['tail'][-1] if r['tail'] else '')))
    for s, v in rep['suites'].items():
        print('SUITE %s %s' % (s, v))
    if rep['kit_changed_during_run']:
        print('FAIL: kit/*.py changed during the run (%s) - rerun' % ', '.join(rep['kit_changed_during_run']))
    print('CI %s %d/%d wall %.1fs' % (rep['verdict'], rep['passed'], rep['total'], rep['wall_s']))
    write_last(rep)
    return 0 if rep['verdict'] == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
