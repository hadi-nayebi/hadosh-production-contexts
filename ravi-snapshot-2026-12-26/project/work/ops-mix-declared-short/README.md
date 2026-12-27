# OPS-MIX-DECLARED-SHORT

Problem: auditor MIX ordered "split the next unit into code-only video
jobs" every run even after Ravi recorded, per Hadi's rule (no three real
video jobs -> say so, never invent busywork), that no real video job
exists while Unit 3 waits on Hadi. The lane filled with marginal audits.

Fix at source, mirroring the admit-order precedent
(`focus.blender_admit_state`):

- `focus.lane_short_declared_state(reg, now)` is the one predicate. A
  declaration is a done job carrying `lane_short_declared`
  {lane: "video", since: ISO with offset, until: {waiting_on_job: id},
  reason: text} where the until job is held with a well-formed
  structured `waiting_on` blocker (`waiting_on_hadi`). Prose, malformed,
  future-since, ghost-until, short-reason, extra-key, not-done and
  hostile-register shapes all return None; the order fires.
- `drift_check.r_mix`: the video none-ready branch reads a severity
  note naming the declaration and the held LOCK-U3 only when the
  declaration is well-formed, no ready in-focus video job exists (that
  branch), and no video chain is blocked on the Blender slot.
  Otherwise the split order is unchanged. The system lane never reads
  the declaration; lanes are never traded.
- Declaration written onto OPS-LANE-NO-BUSYWORK-1330 through jobsdb,
  until LOCK-U3, since its recorded decision time.
- Dashboard MIX has no own emitter: `drift_diag` renders drift
  findings, and dashboard launch orders name only ready jobs, so the
  note flows to the dashboard unchanged. Emitter census beside this
  file: source 46 judged 13 named_unjudged 33 difference 0. Judged
  live lines are the r_mix findings, dashboard drift_diag/launch_plan
  call sites, and the throughput split order, which is a different
  trigger (measured flat video throughput, not a lane shortfall) and
  is named here as a limit, not changed: the declaration claims no
  real video job exists, it does not claim throughput is fine.

Evidence, from PROJ `python3 work/ops-mix-declared-short/probe.py`:
before.log on old code orders the split in the declared scenario;
probe.log on new code reads a note there and keeps every other
scenario's order; rerun.log diff-empty against probe.log.
From PROJ `python3 work/ops-mix-declared-short/census.py` prints
census.log. From OPS `python3 test_drift.py` prints test.log:
22 rules, 44 cases, ALL PASS, including the permanent
_mix_declared_table. live.log shows the live register reading the
declared note with no ready video job.

Named limits: the predicate proves the declaration is well-formed and
the until job really waits on Hadi; it does not prove no real video
job could be decomposed, which is Ravi's recorded judgment, the same
trust shape as the admit note. A declaration stays live until its
until job leaves waiting-on-Hadi; a stale declaration beside a ready
video job never silences the launch order.
