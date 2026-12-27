"""Hostile probe for SYS-CI-CLASSIFY-LONG-JOB-SPLIT (in-memory only, live files untouched).

Classification must be by a real CHECKS entry, never a discovery skip pattern or
EXCLUDED entry (the job's known-bad).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'kit'))
import ci

fails = []


def check(label, ok):
    print(('PASS ' if ok else 'FAIL ') + label)
    if not ok:
        fails.append(label)


entries = [c for c in ci.CHECKS if c[1] == 'long-job-split']
check('exactly one CHECKS entry named long-job-split', len(entries) == 1)
suite, name, cwd, argv, timeout = entries[0]
check('suite is ops', suite == 'ops')
check('cwd is OPS', cwd == ci.OPS)
check('argv script exists at cwd', os.path.isfile(os.path.join(cwd, argv[1])))
check('argv is test_long_job_split.py', argv[1] == 'test_long_job_split.py')
check('timeout positive int', isinstance(timeout, int) and timeout > 0)
check('tier is report', ci.TIERS.get('long-job-split') == ci.REPORT)
check('tier_of says report', ci.tier_of('long-job-split') == 'report')
check('not a film check', all(c[1] != 'long-job-split' for c in ci.film_checks()))
check('CHECKS names == TIERS keys', {c[1] for c in ci.CHECKS} == set(ci.TIERS))
check('no duplicate CHECKS names', len(ci.CHECKS) == len({c[1] for c in ci.CHECKS}))
check('file not in EXCLUDED', 'ops/test_long_job_split.py' not in ci.EXCLUDED)
check('live discovery clean', ci.discovery_problems() == [])

# Known-bad: classification by entry, not by skip pattern. Removing the entry
# in memory must make discovery name the file again.
without = [c for c in ci.CHECKS if c[1] != 'long-job-split']
problems = ci.discovery_problems(checks=without)
check('removing entry makes discovery name ops/test_long_job_split.py',
      any('ops/test_long_job_split.py' in p for p in problems))

print('ALL PASS' if not fails else 'FAILED %d' % len(fails))
sys.exit(1 if fails else 0)
