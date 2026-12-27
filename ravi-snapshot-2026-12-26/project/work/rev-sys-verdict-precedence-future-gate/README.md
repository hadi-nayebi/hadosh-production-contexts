# REV-SYS-VERDICT-PRECEDENCE-FUTURE-GATE — verdict: right way

No must-fix. Report-tier only; nothing in front of Blender, drafts or
delivery; pins/manifests/delivery untouched; heavy steps under cpulock.

## Critical list covered

- Derived re-runs under cpulock identical in substance to builder:
  from OPS `python3 test_verdict_per_job.py` ALL PASS, 120 PASS
  (rerun-test.log; diff vs builder probe-rerun.log is only the two
  time-derived future-epoch values). From OPS
  `python3 ~/workspace/projects/section-zero-blender/work/sys-verdict-precedence-future-gate/probe.py`
  ALL PASS, 14 probes (rerun-probe.log). Consumers
  test_finished_at_on_done / test_future_timestamp_gate /
  test_timestamp_order_gate rc 0 ALL PASS (rerun-*.log).
  From OPS `python3 jobsdb.py check` rc 0, OK 1283 jobs, only
  pre-existing residue named (8 order/spelling, 568 started/kind,
  253 finished_at, 2 long jobs).
- Diff vs builder `pre/` confined to OPS test_verdict_per_job.py
  precedence section: two stale accepted expectations flipped to
  refused-by-name with decision + census in the comment, symmetric
  False-finished and garbage-closed_at cases added, refusals assert
  the job is named, read matrix gains both False shapes.
  `pre/jobsdb.py` is byte-identical to live jobsdb.py — no jobsdb
  change, as claimed. Known-bad first stands: before.log 114 PASS,
  FAILED 2.
- Decision sound: refuse garbage at source, precedence governs
  reading only. Three write-edge gates already refused the writes;
  flipping the test to tolerance would have weakened them for no
  consumer. Reading precedence unchanged and identical to
  throughput.t_finish (own agreement plants below). Absent
  placeholders 0/''/None stay accepted; False is wrong-type garbage.
- Own plants (plants.py/plants.log, scratch registers, inode
  asserted): list/dict/NaN/True shadowed garbage in
  closed_at/finished and garbage in created/registered_at/
  slot_acquired/created_at beside valid finished_at all refused by
  name, nothing persisted; two-job batch with one shadowed garbage
  refuses atomically; read precedence throughput.t_finish ==
  jobsdb._finish_time on 7 shapes incl. both False forms.
- Independent live census: 1283 jobs, 0 garbage values in any of
  the 10 TIME_FIELDS fields, 0 valid+garbage finish pairs —
  refusing at source breaks nothing recorded.

## Archive

None. Builder's named limits are in worker_build rule 12 form and
accepted on that evidence, not re-archived: no jobsdb code changed
(behaviour pre-existed in three gates; mutant proof in builder
consumers.log — future-stamp refusal disabled fails the new test
rc 1 on exactly the shadowed closed_at case); pre-existing garbage
closed_at beside valid finished_at still passes unrelated edits and
the done transition (verified by own plant: msg=None), throughput
reads finished_at first so no wrong instant is read, disposition
dropped with reason, no owner job.
