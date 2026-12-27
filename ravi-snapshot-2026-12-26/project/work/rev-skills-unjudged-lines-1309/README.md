# REV-SKILLS-UNJUDGED-LINES-1309 — verdict: right way

No must-fix. Evidence: `census.py`/`census.log` beside this file.

## Critical list covered

- Real product judged live: from OPS `python3 skills-audit/table.py`
  exits 0, pre 816, live-new 342, no PROBLEMS line — identical to the
  builder's `table-after.log`.
- Own census (`census.log`): judgments 9 (worker_build 1,
  worker_research 8), classes right way 9, class_count_outside 0,
  sha_unique 9, reason_reuse_max 1. Every judgment's cited job exists in
  the live register with the status and verdict its reason claims
  (register_match True ×9, cited_mismatch 0). source_count 9
  judged_count 9 named_unjudged_count 0 difference 0.
- Builder counts re-run from the evidence folder: problems before 8,
  problems after 0, judgments total 9, diff-empty vs `counts.log`.
- Unseen plant (mine, temp copy): class `right-way` (hyphenated) —
  table rc 1, refused by name. Builder plants (default reason, reused
  reason, ghost citation) were PASS at run time (`probe.log`).

## Archive

1 row appended, `archive_report.py --check` rc 0, dropped with reason:
the builder's `probe.py` no longer reruns green — it plants on
`census.json`, which the job's second census overwrote to 1 row, so the
reused-reason plant is vacuous and the probe prints KNOWN-BAD FAIL.
Live judgments and table are unaffected, and the permanent
`skills-audit/round2/test_table_r2.py` covers the reused-reason refusal,
so no consumer reads the stale probe. Pre-existing SKILL GAP lines
still print (printed-dimension ×24 etc.), owned elsewhere.

Method cited: Google eng-practices review looking-for (tests would fail
if the work were broken, proven with known-bad inputs); reproducible
builds (re-derive from source, compare).
