# SYS-OVERRUN-CAUSE-ON-DONE

Gate: `jobsdb.overrun_cause_problems` in OPS `jobsdb.py`, wired into
`jobsdb.update` after the finished-at gate, so an auto-stamped finish
is judged at the stamped instant. Entering done with
finished-started over est_min refuses by name (job, actual, estimate,
excess minutes) unless `overrun_cause` is a string of at least 12
stripped chars naming the measured cause. The estimate judged is the
smaller of the previous record's and the entering job's est_min when
both are readable, so raising est_min in the closing edit cannot
erase the overrun; a rebase recorded while the job was open stands in
the previous record and is honoured. An unmeasurable done transition
(est_min missing, non-numeric, bool, non-finite or non-positive;
start or finish missing or unparseable; finish before start) refuses
by name, never reads in-estimate. In-estimate done and overrun done
with a cause pass. Legacy done overruns without a cause pass
unrelated edits, are counted by `jobsdb check`
(`overrun_cause_issues`, report only), and are never rewritten;
editing a done job's est/start/finish/cause into
overrun-without-cause or unmeasurable refuses. Superseded and every
non-done status stay open without a cause. Register write edge only;
nothing sits in front of Blender, a draft or delivery.

Consumers read before building: drift `r_overrun` (running jobs past
twice estimate, truthy cause), dashboard `_overrun_recorded` (cause
and fix text), throughput start/finish precedence
(started_at|started, finished_at|finished|closed_at, first truthy
wins) -- the gate reads start/finish through the same
`_start_time`/`_finish_time` helpers. Task scope is the cause only;
`overrun_fix` is not required by this gate.

## Evidence

- Census, from PROJ `python3 work/sys-overrun-cause-on-done/census.py`
  (log `census.log`; first run `census-before.log`): source_jobs 1474
  = judged_done_measurable 818 + named_unjudged 656, every other job
  named by status or unreadable field. The task window reproduces:
  window_overrun 16, window_overrun_excess_min 89.8,
  window_overrun_with_cause 0. Live legacy residue:
  done_overrun_without_cause 135, counted not rewritten.
- Known-bad first, from PROJ
  `python3 work/sys-overrun-cause-on-done/probe.py` with JOBDB_DIR
  pointing at `pre/` (the pre-gate jobsdb copy): probe_failures 28
  in `probe-before.log` -- overrun done without cause, short and
  non-string causes, unreadable est_min, legacy spellings, epoch
  shapes, the auto-stamp path and weakening edits all wrote clean.
- After, same command against OPS jobsdb: probe_failures 0 in
  `probe.log`, re-run diff-empty (`probe-rerun.log`).
- Permanent test, from OPS `python3 test_overrun_cause_on_done.py`
  (log `test.log`): FAILURES 0. Enumeration of previous
  status by done shape, consumer shapes, auto-stamp, history and
  weakening, live census recount, known-bad catalogue over the
  predicate with named equivalent/not-applicable triage. Classified
  in kit CI as report tier `overrun-cause-on-done` (CHECKS, TIERS
  and CI-TIERS.md row in the same change).
- Consumers in `consumers.log`: code-done-evidence, corrective-wait,
  finished-at, prose-count, review-spelling and census-evidence
  suites each rc=0 with overrun_gate_fails=0; their base fixtures
  (and started-kind, code-done-review-entry, redo-chain fixtures)
  now record a cause or measurable stamps, semantics unchanged.
  From OPS `python3 jobsdb.py check` (log `check.log`) prints the
  legacy count 135 and the OK line.
  Other jobsdb-touching suites still fail on pre-existing gates
  with no overrun-cause refusal among their failures; not this
  job's scope.

## Named limits

- Cause text is free-form: the gate proves a measured-cause field
  rides the close, review judges whether it names the real cause.
  A cause of exactly 12 stripped chars passes by design (the
  long_reason floor).
- Recorded start/finish stamps are trusted apart from the existing
  future/order/auto-stamp guards: moving started_at later in the
  closing edit is stamp falsification no register gate can see; the
  estimate raise in the same edit is bound because the previous
  estimate is in the register.
- Finish equal to start is a zero actual and passes in-estimate;
  finish before start refuses as unmeasurable.
- `overrun_fix` remains drift/dashboard territory for running
  jobs; this gate does not require it at close.
