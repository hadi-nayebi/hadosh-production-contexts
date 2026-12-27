"""SYS-ARCHIVE-GAP-SOURCE-DEC26: gap baselines in review-method/archive_report.py.

Hermetic: every case runs main() in a temp cwd with its own archive/jobs/baselines.
The signal a baseline changes: rows AFTER a recorded source fix, not the all-time
count (which only rises and re-orders the same fix job every window). Total and
disposition split stay printed; 3 rows after the fix re-fire the gap; a malformed
or census-mismatched baseline is named and --check fails.
"""
import copy, importlib.util, io, json, os, sys, tempfile
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    'archive_report', os.path.join(HERE, 'review-method', 'archive_report.py'))
ar = importlib.util.module_from_spec(spec); spec.loader.exec_module(ar)

fails = []
def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + (f' {extra}' if extra and not cond else ''))
    if not cond:
        fails.append(name)

T0 = '2026-12-26T06:30:12-05:00'
def row(key='named limit accepted', t='2026-12-26T05:00:00-05:00', disp='dropped'):
    r = {'t': t, 'review': 'REV-X', 'job': 'X', 'finding': 'f', 'why_archive': 'w',
         'repeat_key': key, 'disposition': disp}
    r['reason' if disp == 'dropped' else 'target'] = 'r' if disp == 'dropped' else 'OWNER'
    return r

def run(rows, baselines='ABSENT', jobs=None, argv=()):
    with tempfile.TemporaryDirectory() as td:
        os.mkdir(os.path.join(td, 'review-method'))
        with open(os.path.join(td, 'review-archive.jsonl'), 'w') as f:
            for r in rows:
                f.write(json.dumps(r) + '\n')
        open(os.path.join(td, 'review-escapes.jsonl'), 'w').close()
        jobs = jobs if jobs is not None else [
            {'id': 'SYS-FIX', 'status': 'running'}, {'id': 'OWNER', 'status': 'scheduled'}]
        json.dump({'jobs': jobs}, open(os.path.join(td, 'jobs.json'), 'w'))
        if baselines != 'ABSENT':
            with open(os.path.join(td, 'review-method', 'gap-baselines.json'), 'w') as f:
                f.write(baselines if isinstance(baselines, str) else json.dumps(baselines))
        cwd = os.getcwd(); os.chdir(td)
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = ar.main(list(argv))
            return rc, buf.getvalue()
        finally:
            os.chdir(cwd)

BASE = {'named limit accepted': {'t': T0, 'count_at_fix': 3, 'fix_job': 'SYS-FIX',
                                 'evidence': 'rule landed'}}
before = [row(), row(), row(t=None)]           # 3 at/before baseline (one no t)
after = lambda n: [row(t=f'2026-12-26T0{7+i}:00:00-05:00') for i in range(n)]

rc, out = run(before)                          # no baseline: all-time signal
check('no baseline: 3 rows is a gap', 'SKILL GAP: named limit accepted seen 3 times' in out, out)
rc, out = run(before, BASE)
check('baseline: 0 since fix, total printed, no gap',
      'GAP BASELINE: named limit accepted total 3, 0 since source fix SYS-FIX' in out
      and 'SKILL GAP: named limit' not in out, out)
rc, out = run(before + after(2), BASE)
check('baseline: 2 since fix still no gap', 'total 5, 2 since' in out
      and 'SKILL GAP: named limit' not in out, out)
rc, out = run(before + after(3), BASE)
check('baseline: 3 since fix re-fires gap with split',
      'SKILL GAP: named limit accepted seen 3 times since source fix SYS-FIX' in out
      and 'total 6, dropped 3' in out, out)
rc, out = run(before + [row(key='worker_build rule 1')] * 3, BASE)
check('unbaselined key keeps all-time gap', 'SKILL GAP: worker_build rule 1 seen 3' in out, out)

bad = copy.deepcopy(BASE); bad['named limit accepted']['count_at_fix'] = 2
rc, out = run(before, bad)
check('census mismatch named, default rc0', 'BASELINE PROBLEM' in out and 'census 3' in out and rc == 0, out)
rc, out = run(before, bad, argv=['--check'])
check('census mismatch --check rc1', rc == 1 and 'CHECK FAIL' in out, out)
for name, bl in [
        ('container list', []), ('entry list', {'named limit accepted': []}),
        ('bool count', {'named limit accepted': {**BASE['named limit accepted'], 'count_at_fix': True}}),
        ('garbage t', {'named limit accepted': {**BASE['named limit accepted'], 't': 'soon'}}),
        ('naive t', {'named limit accepted': {**BASE['named limit accepted'], 't': '2026-12-26T06:30:12'}}),
        ('empty evidence', {'named limit accepted': {**BASE['named limit accepted'], 'evidence': ' '}}),
        ('missing fix_job', {'named limit accepted': {'t': T0, 'count_at_fix': 3, 'evidence': 'e'}}),
        ('non-canonical key', {'Named Limit Accepted': BASE['named limit accepted']}),
        ('fix_job not in register',
         {'named limit accepted': {**BASE['named limit accepted'], 'fix_job': 'NOPE'}}),
        ('unreadable json', '{not json')]:
    rc, out = run(before, bl, argv=['--check'])
    check(f'malformed baseline refused by name: {name}',
          rc == 1 and 'BASELINE PROBLEM' in out, out)

rc, out = run([row(disp='job')], jobs=[{'id': 'OWNER', 'status': 'done'}], argv=['--check'])
check('dead target still fails check', rc == 1 and 'DEAD TARGET' in out, out)
rc, out = run(before, BASE, argv=['--bogus'])
check('unknown argv rc2', rc == 2, out)

# Known-bad catalogue over the baseline validator + census/register binding.
sys.path.insert(0, HERE)
import known_bad_shapes as kbs
ARCH = [(i + 1, r) for i, r in enumerate(before)]
STATUSES = {'SYS-FIX': {'running'}}
def baselines_ok(d):
    # the recorded baselines stay present and bound: deleting one reverts that
    # key to the all-time gap signal in the report, and is a failure here
    out, problems = ar.validate_baselines(d)
    return (set(out) == set(BASE) and not problems
            and not ar.baseline_problems(ARCH, out, STATUSES))
try:
    rep = kbs.assert_all_fail(
        baselines_ok, copy.deepcopy(BASE),
        allow_surviving={
            ("proof_not_content_bound", "'named limit accepted'.evidence data mutated, proof untouched"):
                'evidence is a prose record of what landed; census+register binding is the proof',
            ("enum_and_spelling", "'named limit accepted'.evidence string -> 'FOO'"):
                'evidence prose is not a vocabulary; non-empty is the judged shape',
            ("enum_and_spelling", "'named limit accepted'.evidence string -> 'RULE LANDED'"):
                'evidence prose case changes nothing it records',
            ("enum_and_spelling", "'named limit accepted'.evidence string -> ' rule landed '"):
                'evidence prose padding changes nothing it records',
            ("set_equality_both_ways", "'named limit accepted' extra entry invented"):
                'baseline entries carry free fields by design; the four judged fields still bind',
            ("enum_and_spelling", "'named limit accepted'.evidence string -> 'rule landed+x'"):
                'evidence prose suffix changes nothing it records',
        },
        # not applicable: matrix_improper (no matrix), extent_vs_origin (no
        # geometry), wrong_container (one file), duplicate_keep_last (JSON object
        # keys unique by parse), one_side_only (no paired inputs),
        # identity_swap_count_preserving (one entry, nothing to swap),
        # boundary_and_span (no span; count census exact, probed above),
        # malformed_mixed_entries (no list entries in a baseline record)
        allow_not_applicable=['matrix_improper', 'extent_vs_origin', 'wrong_container',
                              'duplicate_keep_last', 'one_side_only',
                              'identity_swap_count_preserving', 'boundary_and_span',
                              'malformed_mixed_entries'])
    check('known-bad catalogue', True)
    print('catalogue mutants:', sum(r['mutants'] for r in rep.values()))
except AssertionError as e:
    check('known-bad catalogue', False, str(e)[:2000])

print('FAILURES:', fails if fails else 'none')
sys.exit(1 if fails else 0)
