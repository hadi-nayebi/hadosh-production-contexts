# SYS-CODEDONE-COPIED-RECORD-BIND-2 evidence

Redo of SYS-CODEDONE-COPIED-RECORD-BIND (REV shortcut 09:23 Dec 26):
a copied record still entered code-done with zero own entries.
Boundary: jobsdb code-done gate entering floor; out of scope film,
pins, delivery, Blender. None touched.

## Cause

The own-evidence check ran only in the zero-new-entries branch and
only when recorded entries did not bind (`hist` non-empty). So a
bound pure copy entered unchanged, and an unbound copy entered by
appending a duplicate of a copied hostile entry or a hostile entry
copied from a third job: any new entry skipped the check, and
new-to-this-record was treated as own.

## Known-bad first

Reviewer plants unchanged, from OPS
`python3 ~/workspace/projects/section-zero-blender/work/rev-sys-codedone-copied-record-bind/plants.py`
log plants-before.log: the three plants FAIL (accepted), controls
PASS. Own probe (probe.py, temp registers through jobsdb.update)
log probe-before.log: PASS 8 FAIL 8 -- the three plants plus bound
copy + duplicate copied derived, bound copy + third-job bound
derived, bound pure copy with source deleted in the entering edit,
two jobs appending the identical new hostile in one edit, and
derived_none + copied hostile only. Counts from OPS
`python3 ~/workspace/projects/section-zero-blender/work/sys-codedone-copied-record-bind-2/counts.py`
log counts.log.

## Fix (OPS jobsdb.py; test_code_done_evidence.py)

At entering (code-done, or done from a non-exempt status), the
own-evidence floor is judged on the whole after-record, bound or
unbound history alike: a record carrying any entry must carry at
least one bound derived / valid hostile entry present in no other
job's record, before or after this edit (deleting the source in the
entering edit does not help; two jobs appending the identical new
entry in one edit meet the floor for neither). New derived entries
still bind in the entering edit; recorded entries are history,
never re-judged; zero-new over unbound history still names the
unbound recorded entries. An own entry recorded in an earlier edit
meets the floor (held-job flow); a duplicate of an own recorded
entry is judged by its original. Reasons-only records
(derived_none/hostile_na, no entries) carry no entry to copy and
are judged on their reasons by review -- register-only closures
stay accepted, as the existing suite requires. The worker_build
gate paragraph already states this floor (reviewer lesson, same
hour); no skill edit needed.

## Proof

- Probe after, from OPS
  `python3 ~/workspace/projects/section-zero-blender/work/sys-codedone-copied-record-bind-2/probe.py`
  log probe-after.log: PASS 16 FAIL 0; rerun probe-rerun.log
  diff-empty. Reviewer plants after: PASS 8 FAIL 0,
  log plants-after.log, census identical-record groups 1
  [U3-COMPARE-HARDEN, U3-COMPARE-HARDEN-2].
- Gate suite under cpulock, from OPS
  `python3 test_code_done_evidence.py` log test-evidence.log:
  PASS 145 FAIL 0 (four redo cases added: bound pure copy,
  duplicate copied hostile, third-job hostile, bound copy + own
  hostile).
- Consumer from OPS `python3 test_code_done_review_entry.py`
  log test-review-entry.log: ALL PASS.
- Census from OPS
  `python3 ~/workspace/projects/section-zero-blender/work/sys-codedone-copied-record-bind-2/census.py`
  log census.log: jobs 1352, dict records 109, identical-record
  groups 1, open build with record 1 (U3-COMPARE-HARDEN-2, which
  must append its own entries to enter), floor met 102, entries
  but none own 7 (history, never re-judged), reasons-only 0.
- jobsdb check OK 1352 jobs, only pre-existing residue named.
- Diff vs pre/ confined to jobsdb.py (header comment,
  _own_evidence pool, entering floor) and test_code_done_evidence.py
  (copied-section comment + four cases).

## Named limits (rule-12 form)

- Floor, not sufficiency: one own entry beside a copied record
  enters; coverage is review's judgment. Census: identical-record
  groups 1, open build with record 1. Absent must-fix: no viewer
  effect, no Hadi rule broken (the floor is the redo scope), wrong
  data downstream is caught by the method review of that job.
  Disposition: dropped-with-reason, as round 1.
- Reasons-only record copied whole enters on its reasons: census
  reasons-only 0 live; register-only closures are a deliberate
  record form (existing suite cases). False reasons are a review
  must-fix on that job, not a gate shape. Dropped-with-reason.
- Source job deleted in an earlier edit (or never in this
  register): copied entries read as own. Census: the one identical
  group still has its source present. Same-edit deletion is
  refused (probe). Dropped-with-reason, as round 1.
- A generic entry identical to another job's (same hostile
  shape/result) does not count as own; the job appends one unique
  entry. Census entries-but-none-own 7, all history; the only open
  build record is the compare redo. Stricten-only direction.
  Dropped-with-reason.
- An own derived entry that no longer binds under the current
  grammar does not meet the floor; a bound derived or valid hostile
  entry does. History is not re-judged for binding, only the floor
  is judged at entering. Dropped-with-reason.
