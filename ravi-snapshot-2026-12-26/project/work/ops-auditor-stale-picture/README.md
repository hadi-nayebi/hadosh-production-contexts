# OPS-AUDITOR-STALE-PICTURE

Cause, measured: MIX already judged the live register at finding time
(SYS-MIX-STALE), but WIP/MIN3 judged the snapshot loaded when the auditor
run started, and no lane rule was re-judged at report time. On Dec 26 the
auditor picture predated Ravi's refill by under a minute and the delivered
report still carried WIP, MIN3 and MIX false alarms for lanes that were
full at delivery. A stale alert is a fault of the monitor (worker_ops
right way: actionable, verified alerting).

Fix at source, in `hidden_files/ops/drift_check.py` only; no cron or hook
body edited:

- `r_wip` judges the live register re-read at finding time (`_live_reg`),
  like `r_mix`.
- `run()` re-judges only the lane rules (`LANE_RULES` = r_wip, r_mix) at
  report time when the register on disk differs from the snapshot the run
  judged, before repeat tracking, bounded by the recheck limit printed in
  census.log. An unreadable live register at recheck is named as a
  RULE-ERROR beside the earlier lane findings, never silently clean.
  Hermetic contexts without `reg_path` judge their snapshot unchanged.

Known-bad first: probe.py scenarios A-F in before.log failed on the old
code exactly in the live shape (refill before the run still reported
WIP/MIN3; refill during the run still reported WIP/MIN3/MIX; lanes
emptied during the run reported nothing; a register corrupted during the
run was silent). After the fix probe.log passes every scenario and
rerun.log is diff-empty against it. The same table is permanent in
test_drift.py (`_lane_stale_table`); from OPS `python3 test_drift.py`
prints ALL PASS in test.log, and from OPS `python3 jobsdb.py check` is OK
with only pre-existing residue in jobsdb-check.log.

Census: from OPS `python3 ~/workspace/projects/section-zero-blender/work/ops-auditor-stale-picture/census.py`
prints source 22 judged 2 named_unjudged 20 difference 0 in census.log:
the lane rules are re-judged at report time; the remaining rules keep the
one snapshot by design.

Named limits:

- Non-lane rules still judge the run snapshot; a register change during
  the run can stale their findings until the next auditor run. Their
  subjects (voice, ledger, verdicts, holds) do not move minute to minute
  like lane counts, and no live false alarm from them is recorded today;
  dropped with reason, must-fix c absent because no consumer acts on a
  minute-stale non-lane finding the way Ravi acts on a lane order.
- A register that changes again after the last bounded recheck can still
  stale the lane picture; register writes are discrete jobsdb edits and
  the bound covers a refill burst. The next auditor run re-judges.
- known_bad_shapes catalogue not applicable: the changed check takes a
  context plus a register file, not one record; hostile register shapes
  (missing, malformed, wrong-shape) refuse by name through `_live_reg`,
  covered by the mix-stale table in test_drift.py and probe scenario E.

Proposed worker_ops skill wording for Ravi (not edited here, so no
unjudged skill line is added): lane rules judge the register at report
time, not the auditor snapshot; a refill landed before delivery never
reports, and an unreadable live register is named, never silently clean.
