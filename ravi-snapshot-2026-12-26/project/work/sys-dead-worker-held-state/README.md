# SYS-DEAD-WORKER-HELD-STATE

Cause: dashboard 05:09 Dec 26 found DAILY-U3-C5 and U3-GEN-C6 reading
running with finished/blocked workers (WIP inflated, dailies chain read
live while Blender idle, diagnosis named neither); U3-GEN-C6 then sat
held with no hold reason. jobsdb.validate already refused a held job
with a missing/falsy reason, but whitespace, 1-char, list, number, bool
and two disagreeing reasons were all ACCEPTED (before.log), and no
drift rule or dashboard diagnosis named a running job whose worker was
finished (dashboard jobs_diag returned [] on that shape).

Change (register/dashboard only, report-tier, pipeline freeze held, no
chunk pins/manifests/delivery touched, no Blender):

- `focus.hold_reason_problems(job)` — one predicate: held needs one
  reason naming the live blocker, text of >= 12 stripped characters
  (same floor as long_reason; live held minimum is exactly 12,
  RENDER-SPEED "Unit 1 first"), hold/held_reason not disagreeing.
  Non-held leftover hold text is history, not judged.
- `focus.dead_worker_jobs(reg, workers)` — one predicate: running job
  whose worker entry in workers.json (8-char id prefix of the full
  worker id) carries an explicit non-running status. Absent worker =
  no evidence (just launched), ravi-slot exempt (judged by its Blender
  process), a matching running entry wins, malformed entries carry no
  evidence. A finished worker cannot un-finish, so a stale workers.json
  cannot invent a death.
- `jobsdb.validate` refuses held shapes by name through the predicate.
- `drift_check.r_vocab` names pre-existing bad held shapes through the
  same predicate; new `r_dead_worker` (rule 22) names each running job
  with a finished worker, and a present-but-malformed workers.json
  container by name (never read as an empty list). `context()` loads
  workers.json; absent file is silent.
- `dashboard.jobs_diag` names both by job in the same run (sev 3),
  beside the old generic count mismatch.
- New `test_dead_worker_held_state.py`, classified report-tier in
  kit/ci.py CHECKS + TIERS + kit/CI-TIERS.md in the same job.
  test_drift.py gains the r_dead_worker known-good/known-bad case and
  its short held-reason fixtures ("turn") became real reasons.
- One worker_ops Lessons line.

Proof (heavy under cpulock):

- before.py/before.log: whitespace/short/list/number/bool/disagreeing
  held ACCEPTED pre-fix; dead worker named nowhere. After: all refused
  by name, dashboard names the job (after.log).
- From OPS `python3 test_dead_worker_held_state.py`: 84 checks ALL
  PASS — held enumeration (21 shapes) x validate refusal, dead-worker
  enumeration (16 shapes), drift/dashboard naming, malformed container,
  known-bad catalogue assert_all_fail on the combined write edge
  (allows named in the test with reasons), live register held census.
- From OPS `python3 test_drift.py`: 22 rules, 44 cases, ALL PASS.
- From OPS `python3 test_focus.py`: ALL PASS.
- From PROJ `python3 kit/test_ci_tiers.py`: ALL PASS (tiers.log).
- From OPS `python3 jobsdb.py check`: rc 0, OK 1273 jobs; only
  pre-existing residue named (timestamp-order, started/kind,
  finished_at, long-job).
- Live drift context: r_dead_worker [] and no held vocab findings —
  live held jobs all name their blocker, no running job names a
  finished worker at check time.

Named limits:

- Hold-reason content (does the prose truly name the live blocker) is
  review judgment; the gate enforces presence/shape/length only, the
  same boundary as long_reason.
- Dead-worker evidence is workers.json as of the last dashboard run; a
  worker that finished after that is named on the next run that
  rewrites it, not instantly. Absent evidence stays silent by design.
- A worker entry with no status field carries no evidence and is not
  flagged.
