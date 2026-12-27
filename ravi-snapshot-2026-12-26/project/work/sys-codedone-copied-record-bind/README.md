# SYS-CODEDONE-COPIED-RECORD-BIND evidence

Job: fix the code-done gate deadlock for redo jobs carrying a copied
code_done record (U3-COMPARE-HARDEN-2 held on this). Boundary: jobsdb
code-done gate transition binding; out of scope film, pins, delivery,
Blender. No Blender, no film/pins/delivery touched.

## Cause

U3-COMPARE-HARDEN-2 was registered deep-copied from U3-COMPARE-HARDEN
including its code_done record (census.py: record identical to round
1, derived 4 hostile 7, bind problems 4 under the current grammar --
every copied derived entry carries a number token not printed in its
round-1 log: 13, 352/chunk and the slash list, unit+c01-c06 and 7,
the sign-count slash list). Transition binding re-judged every entry
while monotonicity forbade editing/removing the copied ones, so
code-done was unreachable even with the redo's own bound entries
appended. The write edge had also accepted the copied record at
registration, creating the deadlock: a new scheduled/held job
carrying an unbound record, or a first record added unbound to a
running job, was accepted and only refused at code-done, when it
could no longer be edited.

Census (census.log, live register at run time): the held compare
redo is the only open build job carrying a dict code_done record
(U3-HUB-HEIGHT superseded carries a legacy string); open non-build
jobs with a record: none. Command from OPS
`python3 ~/workspace/projects/section-zero-blender/work/sys-codedone-copied-record-bind/census.py`
log census.log.

## Known-bad first

probe.py, 22 cases through jobsdb.update on temp registers plus the
live U3 shape at code_done_problems. Before (probe-before.py runs it
against pre/jobsdb.py): PASS 11 FAIL 11 (counts.log) -- deadlock
cases A/B2/N/S/U refused, creation holes C/D/J/K/L/M accepted.
After: PASS 22 FAIL 0, rerun diff-empty. Commands from OPS
`python3 ~/workspace/projects/section-zero-blender/work/sys-codedone-copied-record-bind/probe-before.py`
log probe-before.log; from OPS
`python3 ~/workspace/projects/section-zero-blender/work/sys-codedone-copied-record-bind/probe.py`
log probe-after.log; counts from OPS
`python3 ~/workspace/projects/section-zero-blender/work/sys-codedone-copied-record-bind/counts.py`
log counts.log.

Cases: A copied record + own bound entries + code-done same edit;
B append own while held, then code-done unchanged; C new scheduled
job with copied unbound record; D first record unbound while
running; E/F bound record paths; G/H unbound at transition; I/T
pure copy zero new entries (synthetic and live); J/K/L first record
string / silent hostile / empty-no-reason; M new held silent
hostile; N own hostile only; O copied entry removal; P research
job (build-only gate); Q legacy close; R bound recorded record;
S live held job + own entries; U live copied record + own hostile
recorded earlier.

## Fix (OPS jobsdb.py; test_code_done_evidence.py; worker_build gate sentence)

1. Entries bind when first recorded: a new job carrying a code_done
   record, or the first record added to an existing job, validates
   and binds in that edit whatever its status. An unbound copied
   record refuses at creation by name instead of deadlocking later.
2. The transition (entering code-done, or done from a non-exempt
   status) checks structural validity of the whole record and binds
   only entries new in that edit; recorded entries are history,
   never re-judged.
3. Entering with zero new entries over a record whose entries do
   not bind refuses unless the record already carries this job's
   own evidence -- a bound derived or valid hostile entry present
   in no other job's record, appended in an earlier edit (the
   held-job flow). A copied record alone never enters code-done.
4. Strengthening validation runs on non-entering edits only (the
   transition gate judges new entries on entering edits; no double
   report). Monotonicity unchanged: copied entries still may not
   be removed or edited (probe O).

Existing bind tests that seeded an unbound record in the before
state and transitioned unchanged now introduce the record in the
transition edit (attempt_record), the realistic flow; seeded-before
is history and is covered by the copied-record section. Sibling
SYS-RULE1-GAP-REFIRE-3/-4 grammar hunks landed in jobsdb.py and the
test file during this job; diff vs pre/ also carries those.

## Proof

- Probe after PASS 22 FAIL 0 (counts.log), rerun diff-empty.
- Gate suite from OPS `python3 test_code_done_evidence.py` log
  test-evidence.log: PASS 141 FAIL 0 at last run (sibling cases
  included; count moves as siblings land).
- Consumers: test_code_done_review_entry ALL PASS,
  test_timestamp_order_gate ALL PASS, test_estimate_rebase ALL PASS,
  test_redo_chain ALL PASS, test_auditor_dailies_rule and
  test_dailies_trigger PASS (logs beside this file).
  test_started_kind_gate, test_long_job_split, test_rules_0155 and
  test_known_bad_shapes fail on other gates' live-register findings
  (held-reason text, long-job est, verdict spellings), no code-done
  evidence message among them; named, not this job's.
- jobsdb check OK on the live register (pre-existing residue named
  by the checker, unchanged in kind).

## Named limits (rule 12)

- Own-evidence floor is a floor, not sufficiency: one own bound
  derived or valid hostile entry lets a record with unbound history
  enter; whether the evidence covers the work is the reviewer's
  judgment, same as the derived_none floor. No must-fix class: the
  copied claims stay visible in the record and review evidence.
- An own entry that also appears in another job's record (shared
  evidence quoted twice) counts as not own; appending an entry in
  the transition edit is the named fix in the refusal. Census: the
  only open copied record is the held compare redo.
- If the source job were deleted from the register, copied entries
  would read as own. Deleting a done job is register surgery other
  gates judge; no live case.
- Non-build jobs recording unbound evidence, then re-typed to build
  in a separate edit, reach the history path (own-evidence floor
  still applies). Census: open non-build with record none; done
  research/ops records exist. Gate stays build-only, as before.
- A legacy string code_done replaced by a dict goes through
  strengthening (new entries validate); a derived-empty-no-reason
  shape there refuses at the transition structural check, fixable
  by adding the reason. Census: string shapes exist on done/
  superseded rows only.
- Log contents changed after binding are history, never re-judged
  (existing policy, unchanged).
