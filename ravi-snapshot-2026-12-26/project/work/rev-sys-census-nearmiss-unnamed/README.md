# REV-SYS-CENSUS-NEARMISS-UNNAMED

Verdict: **shortcut** — 1 must-fix group. Written through jobsdb
2026-12-26 ~10:30 EST.

## Must-fix (c — wrong data downstream; recorded attestation can weaken)

Monotonicity is judged on entry identity (source+log) only, so a
recorded censuses record can weaken or invalidate in place in a
non-entering edit (plants.log, reviewer plants not in builder probe):

- shrink source_count 224 -> 66 (judged 66, named-unjudged 0,
  reasons dropped), same source+log: ACCEPTED. The full-universe
  arithmetic the gate exists to bind is replaced by a keyword-size
  universe after code-done.
- invalidate in place (judged 66 -> 10, residue), same source+log:
  ACCEPTED, although the gate comment claims "a valid recorded
  record may not be removed or invalidated either" — the censuses
  branch never revalidates the after-record, and the valid-record
  branch is elif, unreachable for censuses records.
- unjudged_reasons dropped while named_unjudged_count > 0: ACCEPTED.
- first census_evidence record added to a history code-done job,
  invalid (residue): ACCEPTED — validation runs only on the
  entering transition, not when a record is first recorded
  (contrast code_done entries bind when first recorded).

Live shape reaches it: census.log — live census_evidence shapes
claim_none 2, censuses 4, count_outside 0 (sign/dashed/arrow/motion
audits carry censuses records a later edit could shrink).
Birthplace: strength defined as entry identity, the same
weaker-but-valid replacement shape as REV-SYS-UNSEEN-SPELLINGS-GAP-2
and invalidate-then-weaken REV-SYS-PROSE-COUNT-DRIFT-2, both in
worker_build Lessons before this job. Lesson folded into that
worker_build line same hour.

Redo scope: recorded entry strength includes its counts and
reasons — source/judged/named counts may not shrink, reasons may
not drop, a valid recorded record's after-state must stay valid,
and a first-recorded census_evidence validates in that edit
whatever the status; probe shrink/invalidate/reasons-drop/
first-record-invalid plus the live censuses shapes. History jobs
with no record still pass unrelated edits.

## Covered right way

- Probe re-run diff-empty (probe-rerun.log): keyword universe
  139+24 of 1356 refused by name, absent record refused entering
  code-done and done-skip, full universe 66+158 of 224 accepted,
  claim none accepted, three live archive jobs refused.
- Gate test re-run diff-empty (test-rerun.log): ALL PASS,
  catalogue mutants 120, survivors allowed by name 15; transition
  enumeration, hostile shapes, censuses->none and entry loss
  refused including stale-log, re-type evasion refused.
- Diff vs pre/ confined to jobsdb.py census gate + write-edge call;
  nothing in front of Blender/delivery. New test classified report
  tier in kit/ci.py same job.
- Baseline census-bound: archive-check-rerun.log rc 0, census
  near-miss total 4, 0 since source fix (gap-baselines.json
  count_at_fix 4, t 2026-12-26T10:18:22-05:00).
- Unseen plants refused by name (plants.log): claim NONE / none_,
  censuses_ key, string count, huge-int count (not printed whole).
- Skill lines landed in worker_research census lesson and
  worker_build code-done gate section.

## Archive

None. Builder named limits (attestation residue, other suites red
on earlier gates, non-object censuses) are in rule-12 form and
accepted on that evidence; archive --check rc 0.
