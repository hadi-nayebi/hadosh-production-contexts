# SYS-CI-CLASSIFY-LONG-JOB-SPLIT

Classify `ops/test_long_job_split.py` (born 2026-12-26 05:02 EST in
SYS-LONG-JOB-SPLIT-REASON, after SYS-CI-UNTIERED-OPS-TESTS code-done) report
tier, so film-tier ci-tiers T12 is clean again. Report-only; nothing in front
of Blender/drafts/delivery. Boundary honoured: chunk 5 delivery / chunk 6
comparison untouched, no pins/manifests/delivery files touched.

## Change (3 added lines, diff vs `pre/` copies)

- `kit/ci.py` CHECKS: `('ops', 'long-job-split', OPS, [PY, 'test_long_job_split.py'], 120)`
- `kit/ci.py` TIERS: `'long-job-split': REPORT`
- `kit/CI-TIERS.md`: one report row.

No EXCLUDED entry, no discovery skip pattern (the job's known-bad).

## Proof (heavy steps under cpulock)

- Known-bad first, from PROJ `python3 kit/test_ci_tiers.py` (`before.log`):
  rc 1, sole FAIL `T12 live discovery clean: ['test file not in CHECKS or
  EXCLUDED: ops/test_long_job_split.py']`.
- Candidate run from its CHECKS cwd first, from OPS
  `python3 test_long_job_split.py` (`candidate-run.log`): rc 0, ALL PASS.
- Own probe, from PROJ `python3 work/sys-ci-classify-long-job-split/probe.py`
  (`probe.log`): ALL PASS 13/13, including removing the entry in memory makes
  discovery name `ops/test_long_job_split.py` again (classification by entry,
  not skip pattern), file not in EXCLUDED, CHECKS names == TIERS keys, tier
  report, not a film check.
- Derived re-run right before code-done, from PROJ
  `python3 kit/test_ci_tiers.py` (`proof.log`): rc 0, ALL PASS,
  `T12 live discovery clean: []`, `T8 CI-TIERS.md table equals TIERS (77 rows)`.
- From PROJ `python3 kit/ci.py --list` (`ci-list.log`): rc 0, lists
  `ops long-job-split /usr/bin/python3 test_long_job_split.py`.
- From OPS `python3 jobsdb.py check`: OK 1235 jobs (pre-existing residue only).

## Named limits

- 120 s timeout uniform with the other ops report entries (SYS-CI-UNTIERED-OPS-TESTS pattern).
- The next new ops test file will again turn T12 red until classified in the
  job that adds it (worker_build register-code bullet); that is discovery working.
