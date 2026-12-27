# REV-SYS-CODEDONE-COPIED-RECORD-BIND-2

Verdict: right way, no must-fix.

## Critical list covered
- Whole after-record floor: code read in OPS jobsdb.py
  (`code_done_problems` entering branch, `_own_evidence` before+after
  pools). The floor runs whenever the after-record carries any entry,
  bound or unbound history, zero or more new entries; new derived
  entries still bind in the entering edit; recorded entries are
  history. Diff vs builder `pre/` is that floor + `_own_evidence`
  pool + comments + four test cases (sibling unseen-spellings gate
  hunks landed in jobsdb.py after `pre/` was taken, not this job).
- Three reviewer plants refused: builder probe re-run diff-empty
  (PASS 16 FAIL 0), round-1 reviewer plants re-run diff-empty
  (PASS 8 FAIL 0, identical-record groups 1
  [U3-COMPARE-HARDEN, U3-COMPARE-HARDEN-2]). Counts re-run:
  probe-before PASS 8 FAIL 8, plants-before FAIL 3, test-evidence
  PASS 145 FAIL 0.
- Own unseen plants (plants.py/plants.log, re-run diff-empty):
  new job created code-done with bound copy, first record bound
  copy + held->done, bound copy running->done, retype build->ops
  in the entering edit, key-order-reversed copy, wrong-type entries
  (hostile list, derived string, derived dict container) refuse by
  name without crashing, duplicate-id source, type as list
  ['build'] and status spelling code_done refuse at the vocabulary,
  own entry also in an after-only job, source record deleted same
  edit, silent-PASS own hostile, own derived with missing log --
  all refuse. Live U3-COMPARE-HARDEN-2 on a copy of the live
  register: append duplicate hostile + code-done refuses; append
  own hostile + code-done accepts. So U3 must append its own
  entries to enter, and can.
- Census (census.py/census.log): live type/status/record shapes,
  count_outside 0 against jobsdb TYPES/STATUSES and dict-or-legacy-
  str records with list-of-dict entries. Builder census re-run:
  register growth only (1352 -> 1354 jobs, dict records 109 -> 111,
  floor met 102 -> 104); identical-record groups 1, open build
  with record 1 (U3-COMPARE-HARDEN-2), entries-but-none-own 7,
  reasons-only 0, all unchanged.
- Gate suite re-run under cpulock: test_code_done_evidence
  PASS 145, FAILURES none, diff-empty vs builder log. jobsdb check
  OK, only pre-existing residue named. Derived entries re-run via
  counts.py/census.py above; hostile entries match the three
  plants plus source-deleted.
- Named limits accepted on builder rule-12 evidence (floor not
  sufficiency, reasons-only copied reasons census 0, source deleted
  in an earlier edit, generic identical entry stricten-only,
  own derived that no longer binds).

## Archive
2 rows dropped (review-archive.jsonl): padded-result / extra-field
duplicate of a copied hostile accepts (exact-equality identity is
the floor's definition; one unique entry beside a copy is the named
floor-not-sufficiency limit and a false hostile entry is a review
must-fix on that job, so no wrong data passes review); builder
census counts drift by register growth (consumer lines unchanged).
Skill-gap lines unchanged by this review: prose count drift,
census near-miss unnamed, unseen spellings -- owned elsewhere.
