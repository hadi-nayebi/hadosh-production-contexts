# SYS-VERDICT-PRECEDENCE-FUTURE-GATE — evidence

Job: decide precedence vs refuse-garbage at source for the two failing
precedence cases in test_verdict_per_job.py, test green. Report-tier
only, ops files only (one test file; no jobsdb change), pipeline
freeze held: nothing in front of Blender, drafts or delivery.

## Decision: refuse garbage at source; precedence governs reading only

The two failing cases expected acceptance by first-truthy precedence:
valid finished_at + garbage finished='soon', and False finished_at +
valid finished. That expectation predates three deliberate write-edge
gates, each of which refuses the write by name:

- future_stamp_problems: setting garbage/bool in ANY TIME_FIELDS
  field refuses ("finished='soon' is not a timestamp ... refusing to
  set it"; "finished_at=False is not a timestamp (boolean ...)").
- timestamp_order_problems: garbage in either start/finish spelling
  is named whenever the concept is touched.
- finished_at_problems (SYS-FINISHED-AT-ON-DONE, landed 06:27 EST
  Dec 26, reviewed right way): entering done with garbage in either
  finished spelling refuses; its reviewer named "valid finished_at
  beside garbage closed_at passes (consumer precedence)" as a limit
  of the done gate — but the future-stamp gate still refuses SETTING
  that garbage, so the pair can only ever be pre-existing history.

Reading precedence is unchanged and stays identical to
throughput.t_finish (first truthy wins; guard/consumer matrix in the
test, now including both False shapes). Tolerating shadowed garbage
on write would let a record carry a value a later spelling migration
or precedence change could promote into the read position, for no
consumer benefit. Absent placeholders (0/''/None) are not garbage:
consumers fall through them, normalize() canonicalises the legacy
spelling, and those cases stay accepted. False is a wrong-type value,
not an absent placeholder (rule: refuse bools), so it refuses like
'soon' wherever it is set.

Live census (census.log, re-derived Dec 26 ~06:4x EST): 1,282 jobs;
0 garbage values in any of the 10 TIME_FIELDS fields; 0 valid+garbage
finish pairs. Refusing at source breaks nothing recorded.
Pre-existing pairs (none live) stay history: unrelated edits pass,
timestamp_order_issues/check name them, correcting passes,
re-garbaging refuses (probe.py).

## Known-bad first (before.log)

Pre-change test: 114 PASS, 2 FAIL (the two cases above, refused by
the future-stamp gate), rc 1.

## Change (OPS test_verdict_per_job.py only; pre/ copy beside)

- The two stale accepted expectations flipped to refused-by-name,
  with the decision and census recorded in the section comment.
- Symmetric shadowed-garbage cases added: valid finished_at + False
  finished, valid finished_at + garbage closed_at.
- Precedence refusals now assert the refusal names the job (R:).
- Guard/consumer read matrix gains False+valid and valid+False,
  proving reading precedence did not move.

## Proof (probe.log, consumers.log; heavy steps under cpulock)

From OPS `python3 test_verdict_per_job.py`: ALL PASS, rc 0
(120 checks: 116 before + 2 new write cases + 2 new read-matrix
rows; re-run probe-rerun.log identical, 120 PASS 0 FAIL). From OPS
`python3 ~/workspace/projects/section-zero-blender/work/sys-verdict-precedence-future-gate/probe.py`:
ALL PASS (14 probes: shadowed garbage/bool set on an existing done
job in finished/closed_at/queued_at/started_at refused by name with
nothing persisted; pre-existing pair history-safe + named +
correctable + re-garbage refused; placeholders accepted; read
precedence unmoved).

Consumers rc 0: test_finished_at_on_done, test_future_timestamp_gate,
test_timestamp_order_gate (all ALL PASS); from OPS
`python3 jobsdb.py check` rc 0 (8 pre-existing order/spelling
problems named, none of them garbage). Mutant proof the new cases
bite: jobsdb copy with the future-stamp garbage refusal disabled
(`if False:`) fails the new test rc 1 on exactly the shadowed
closed_at case (the finished-spelling cases still refuse via the
order/finished gates — defence in depth).

## Named limits

- No jobsdb code changed: the refuse-at-source behaviour already
  existed in three gates; this job records the decision where the
  contradicting expectation lived and closes the test class. A future
  gate weakening is caught by the mutant-proven case above.
- Valid finished_at beside PRE-EXISTING garbage closed_at still
  passes unrelated edits and the done transition (history, named by
  check when touched) — the SYS-FINISHED-AT-ON-DONE limit stands;
  consumer grep: throughput reads finished_at first, so no wrong
  instant is read (must-fix a/b/c absent: nothing viewer-visible, no
  Hadi rule broken, no wrong data downstream); disposition dropped
  with this reason, no owner job.
