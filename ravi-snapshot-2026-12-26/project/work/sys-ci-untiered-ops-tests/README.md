# SYS-CI-UNTIERED-OPS-TESTS

## What was wrong (measured, before.log)
The job brief named 3 untiered ops tests (dash-panels-agree, future-timestamp-gate,
timestamp-order-gate) from a Dec 26 00:2x measurement. At run time the claim_proof
enumeration ("every test file discovery_problems() names at run time") named **12**
files, and `photo-apply` was in CHECKS with no TIERS entry, so T1 failed and T8
crashed with `KeyError: 'photo-apply'`. Classifying only the named 3 could not make
T8/T12 pass, so all 12 + photo-apply were classified. No discovery skip pattern added.

Before: from PROJ `python3 kit/test_ci_tiers.py` -> rc 1, FAIL T1 (x2), FAIL T12
(12 files), KeyError photo-apply (before.log; pre-edit copies ci.py.pre, CI-TIERS.md.pre).

## Change (kit/ci.py CHECKS/TIERS + kit/CI-TIERS.md rows only)
12 ops checks added, all **report** tier (ops/dashboard/register/skills suites; a FAIL
prints and files a job, never refuses Blender/draft), timeout 120 s each:
dash-panels-agree, future-timestamp-gate, timestamp-order-gate, auditor-dailies-rule,
blender-detect, chat-scan, code-done-evidence, daily-feeds-constraint,
skills-panel-match, started-kind-gate, wrangler-draft (roles/), skills-table-r2
(cwd ops/skills-audit, argv round2/test_table_r2.py per its header).
`photo-apply` tiered **film** (wrong-frame/other-blend/changed photograph = wrong
picture on screen) with its CI-TIERS.md row.
Note: skills-table-r2 was also the subject of scheduled KIT-CI-TIERS-DISCOVERY-R2;
classifying it here makes that job redundant (Ravi to supersede).

## Proof
- Each of the 12 tests run from its CHECKS cwd before classifying: all rc 0
  (candidate-runs.log; whole batch seconds).
- Own probe: from PROJ `python3 work/sys-ci-untiered-ops-tests/probe.py` -> ALL PASS.
  Removing any one new CHECKS entry makes discovery name its file again (classification
  by entry, not skip pattern); photo-apply film; TIERS keys == CHECKS names (76).
- Derived: from PROJ `python3 kit/test_ci_tiers.py` -> ALL PASS (T1/T8/T12 included),
  re-run right before code-done under cpulock (proof.log, derived-rerun.log).
- from PROJ `python3 kit/ci.py --list` -> rc 0, all 13 names listed (ci-list.log).

## Limits
Report-tier only; no film gate added or changed. Timeouts are 120 s uniform (each test
measured at seconds uncontended; serial CI under render contention is the margin).
New ops test files will again fail T12 until classified -- that is discovery working.
