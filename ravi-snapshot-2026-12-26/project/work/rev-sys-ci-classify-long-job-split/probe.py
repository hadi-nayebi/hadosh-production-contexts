"""Reviewer own plants for REV-SYS-CI-CLASSIFY-LONG-JOB-SPLIT (in-memory, read-only)."""
import os, sys
ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import ci

fails = []
def check(label, ok):
    print(('PASS ' if ok else 'FAIL ') + label)
    if not ok: fails.append(label)

entries = [c for c in ci.CHECKS if c[1] == 'long-job-split']
check('exactly one entry', len(entries) == 1)
suite, name, cwd, argv, timeout = entries[0]
check('suite/cwd/argv', suite == 'ops' and cwd == ci.OPS and argv[1] == 'test_long_job_split.py')
check('argv exists at cwd', os.path.isfile(os.path.join(cwd, argv[1])))
check('timeout exact int 120', type(timeout) is int and timeout == 120)
check('tier report not film', ci.TIERS.get(name) == ci.REPORT and ci.tier_of(name) == 'report'
      and all(c[1] != name for c in ci.film_checks()))
check('CHECKS names == TIERS keys, 77 each', {c[1] for c in ci.CHECKS} == set(ci.TIERS)
      and len(ci.CHECKS) == len(ci.TIERS) == 77)
check('no duplicate names', len(ci.CHECKS) == len({c[1] for c in ci.CHECKS}))
check('file not in EXCLUDED', 'ops/test_long_job_split.py' not in ci.EXCLUDED)
check('live discovery clean', ci.discovery_problems() == [])

# Known-bad 1: entry removal must name the file (classification by entry, not skip).
without = [c for c in ci.CHECKS if c[1] != name]
probs = ci.discovery_problems(checks=without)
check('entry removal names ops/test_long_job_split.py',
      probs == ['test file not in CHECKS or EXCLUDED: ops/test_long_job_split.py'])

# Known-bad 2: the EXCLUDED substitute WOULD silence discovery -- prove the
# shortcut path exists and the builder did not take it (live EXCLUDED lacks it,
# checked above; diff vs pre/ shows no EXCLUDED line).
excl = dict(ci.EXCLUDED); excl['ops/test_long_job_split.py'] = 'plant'
check('EXCLUDED substitute would silence (shortcut exists, not taken)',
      ci.discovery_problems(checks=without, excluded=excl) == [])

# Known-bad 3: tier flip to film would gate film -- live tier is report.
check('film tier value differs from live tier', ci.FILM != ci.TIERS[name])

# CI-TIERS.md row present and report.
md = open(os.path.join(ROOT, 'kit', 'CI-TIERS.md')).read()
rows = [l for l in md.splitlines() if '`long-job-split`' in l]
check('CI-TIERS.md one report row', len(rows) == 1 and '| report |' in rows[0])

# Builder before.log: sole FAIL is T12 naming the file.
before = open(os.path.join(ROOT, 'work', 'sys-ci-classify-long-job-split', 'before.log')).read()
faillines = [l for l in before.splitlines() if l.startswith('FAIL ')]
check('before.log sole FAIL T12 naming file',
      len(faillines) == 1 and 'T12' in faillines[0] and 'ops/test_long_job_split.py' in faillines[0])

print('ALL PASS' if not fails else 'FAILED %d' % len(fails))
sys.exit(1 if fails else 0)
