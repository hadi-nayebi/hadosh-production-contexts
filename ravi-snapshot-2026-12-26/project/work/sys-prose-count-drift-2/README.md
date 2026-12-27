# SYS-PROSE-COUNT-DRIFT-2 — redo evidence

Dec 26 2026. Redo of SYS-PROSE-COUNT-DRIFT after the
REV-SYS-PROSE-COUNT-DRIFT shortcut verdict: the gate validated
record shape and token binding, never log-vs-prose identity or
record strength across edits.

## Known-bad first

Reviewer plants replayed before the fix (plants-before.log):
self-binding log accepted under both spellings, files-to-none
weakening accepted. Own probe (probe.py, probe-before.log):
PROBE PASS 5 FAIL 13 — self-log accepted under same, ./, ../,
absolute, symlink and hardlink spellings, beside a real log, and
as another declared prose file's log; files-to-none accepted
after entry, on the entering edit, while running, and entering
done skipping code-done; dropping a declared prose entry
accepted. Controls accepted as they should be.

## Fix (OPS jobsdb.py)

- Identity: a declared prose file is never a log in the same
  record — its own or another declared prose file's — judged by
  file identity (device + inode), so every spelling of the same
  file refuses by name and never counts as binding evidence.
- Strength monotonicity, in any edit, entering or not: a valid
  files record may not be replaced by claim none and may not
  lose a declared prose entry (identity-matched, so respelling
  the same file is not a removal). None-to-files strengthening
  and files-to-files adding an entry stay allowed; removal or
  invalidation of a valid record still refuses.
- The gate test's files-to-none case asserted the old accept; it
  now asserts refusal, with the new shapes beside it. The rule is
  folded into the worker_build prose paragraph.

## Proof

From PROJ `python3 work/sys-prose-count-drift-2/probe.py`:
PROBE PASS 18 FAIL 0 (probe.log; re-run diff-empty,
probe-rerun.log). Reviewer plants after (plants-after.log): both
must-fix shapes REFUSED, controls and the archived padded-claim /
duplicate-entry shapes unchanged.
From OPS `python3 test_prose_count_evidence.py`: enumeration
cells 68, catalogue mutants: 94, ALL PASS (test.log).
Consumers test_code_done_evidence and
test_review_spelling_evidence pass (test-code-done.log,
test-spelling.log). No render was running, so heavy steps ran at
nice only, no cpulock queue (process-review lesson, same day).

## Live census and named limits

census.py / census.log: jobs with prose record 4, all
files-form; records invalid under the fixed gate 0; live
self-binding logs 0. So the stricter gate breaks no live record
and no live input relied on either hole.
Named limits: (a) a log that is some other job's prose
file, not declared in this record, is not refused — identity is
judged within the record; census shows live self-binding logs 0,
no consumer reads a log as prose, must-fix c absent because the
false claim needs the declared prose itself as its evidence;
dropped. (b) Within a kept entry, swapping logs or adding an
exemption while the record stays valid is allowed — the record
still binds every token to a stored log or a named exemption,
which is the claim downstream reads; census records invalid 0.
(c) Padded claim and duplicate entries remain accepted, as
archived by the reviewer.
