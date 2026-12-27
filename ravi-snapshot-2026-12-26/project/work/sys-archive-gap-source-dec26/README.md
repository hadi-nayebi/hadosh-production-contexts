# SYS-ARCHIVE-GAP-SOURCE-DEC26

Cause, measured (before.log): the two keys are outcome/principle buckets, not one
builder mistake, and the gap signal was the all-time count, which only rises.
At 06:27 Dec 26 the archive held 154 rows: `named limit accepted` 27, every one
dispositioned dropped with evidence; `worker_build: fail closed by name` 20
(13 dropped, 6 to live owner jobs, 1 lesson), each a different code path. Both
kept rising after their source fixes landed (22 named-limit and 9 fail-closed
rows after the 02:31 code_done hostile gate), so each process-review window
re-ordered the same fix job and reviews spent minutes archiving limits the
builder had already named. The one dead target from the brief
(U3-CHECK-SKELETON-LIVE, row 121) was already resolved at 05:47 with evidence;
dead targets 0 before and after, no re-disposition needed.

Fix at source, report-tier only, nothing in front of Blender/drafts/delivery,
no chunk pins/manifests/delivery touched:
- `ops/review-method/archive_report.py` + new `ops/review-method/gap-baselines.json`:
  a key with a recorded source fix signals on rows AFTER that fix (3+ re-fires the
  gap; total and disposition split still printed; below 3 prints one GAP BASELINE
  line, never silence). Keys with no baseline keep the all-time >= 3 signal
  (worker_build rule 1 x7, checked-copy x3, boundary-value x3 still print).
  A baseline is validated, not trusted: count_at_fix must equal the archive census
  of that key at t (rows with no t count as before), fix_job must exist in the
  register, evidence non-empty, t an unpadded ISO time with offset, key canonical;
  malformed/mismatched baselines are named BASELINE PROBLEM and `--check` exits 1
  (default report still exits 0). Baselines recorded for the two brief keys at
  their live census (named limit 27, fail closed 20, 2026-12-26T06:30:12-05:00). Live proof it counts new rows without re-ordering: one fail-closed row appended 06:30:44 (REV-U3-REBIND-C02-BEAD, missing-dump traceback -- the CLI shape above) reads total 21, 1 since source fix, no gap (live-check.log, 155 items).
- `worker_build` rule 12: a named limit carries consumer grep/live census, which
  of must-fix a/b/c is absent and why, and its disposition, in the evidence README;
  brief checklist item 8 points at the same form. Self-probe list gains the exact
  fail-closed shapes reviewers keep planting: falsy wrong-shape container
  (`[]`/`0`/`''`/`False`, the `x or {}` default truthy probes miss), unhashable
  key/id, padded/duplicate entries, CLI missing/empty/malformed-JSON input.
- `worker_review` step 6: repeat_key names the specific rule/shape, never an
  outcome bucket; a builder-named limit accepted on rule-12 evidence is not
  archived again; landing a key's source fix records its gap baseline same job.
- `ops/review-method/README.md`: baseline file format and the repeat_key rule.
- New `ops/test_archive_report.py`, classified report-tier same job
  (`kit/ci.py` CHECKS + TIERS, `kit/CI-TIERS.md` row): hermetic temp-cwd cases
  (no-baseline gap, 0/2/3 rows since fix, unbaselined key unchanged, census
  mismatch, 10 malformed-baseline shapes, dead target still fails, unknown argv)
  plus known-bad catalogue over the baseline validator/binding (65 mutants;
  survivors named: evidence-prose mutations and one free-field invention;
  not-applicable shapes named in the test).

Derived commands (re-run right before code-done, logs beside this file):
- from OPS `python3 test_archive_report.py`
- from OPS `python3 review-method/archive_report.py --check`
- from PROJ `python3 kit/test_ci_tiers.py`

Named limits (rule 12 form): (1) A baseline cannot prove the fix worked; it only
stops the all-time count re-ordering it — 3 new rows after the fix re-fire the
gap, which is the proof either way. Consumer: process reviewer reads the gap
lines; no code parses them (grep: no SKILL GAP reader in ops/kit). (2) Rows with
missing/garbage t count as before any baseline, so a reviewer appending a row
without t would not count toward re-firing; live census 8 such rows, all early,
and the disposition check still requires repeat_key/disposition on every row.
Disposition: dropped-with-reason for both; owner is this job's baseline mechanism
if either shape recurs 3 times since the fix.
