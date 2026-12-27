# SYS-MIX-STALE — code-done evidence

Cause (register): MIX recurs because the system lane empties between a
code-done hand-off and the next launch, and snapshots keep the finding
after the lane refills (Dec 25 15:29 repeat x2 "0 system jobs running"
while two ran; 15:50 repeat 3 "1 system running" after a hand-off).

Fix (OPS `drift_check.py` only + `test_drift.py` table + one `worker_ops`
lesson; report-tier, pipeline freeze held, nothing in front of
Blender/drafts/delivery; chunk pins/manifests/delivery untouched):
- `_live_reg(ctx)`: with `ctx["reg_path"]` the register file is re-read at
  MIX finding time; unreadable/malformed/wrong-shape (top-level not dict,
  `jobs` missing or not a list, a job entry not a dict) refuses by name
  ("live register unreadable/wrong shape at ..."), never defaults to
  empty lanes. Without `reg_path` (hermetic fixtures) `ctx["reg"]` is the
  register, unchanged.
- `r_mix` judges `_live_reg(ctx)`; `_traced_problem(ctx, reg)` reads the
  same live register. Lane counts, orders, review gate unchanged.
- `context()` wires `reg_path` to OPS `jobs.json` (auditor + dashboard
  recompute path). Other rules keep the one snapshot.

Proof:
- Known-bad first, from PROJ `python3 work/sys-mix-stale/probe.py`
  (`before.log`, rc 1): snapshot 1 system / live 2 still fired MIX;
  snapshot 2 / live 1 silent; hostile live registers not refused;
  `context()` carried no `reg_path`.
- After, same command (`proof.log`, rc 0, re-run right before code-done):
  stale-short/live-full silent; stale-full/live-short fires naming the
  ready job; fresh short fires, fresh full silent; no-`reg_path`
  unchanged; 6 hostile shapes refuse by name; `context()` carries
  `reg_path`; known-bad catalogue on `_live_reg` 51 mutants, 43
  equivalent allowed with per-shape reasons (container shape only; field
  values judged downstream), not-applicable shapes named in probe.
- Enumeration in `test_drift.py` `_mix_stale_table`: live system count
  {0,1,2,3} x snapshot {fresh, stale} x ready {0,1} — fires iff live
  count < 2; ready order names the job; no launch order with none ready;
  6 hostile shapes refuse by name.
- Consumers, from OPS `python3 test_drift.py` ALL PASS (21 rules, 42
  cases, live run no RULE-ERROR) and `python3 roles/test_lanes.py`
  ALL PASS (`consumer.log`, under cpulock).
- From OPS `python3 jobsdb.py check` OK (pre-existing residue named).

Named limits: MIX re-reads at finding time inside the auditor/dashboard
run; a finding already written to drift.json can still age up to the
dashboard's 10-minute freshness window before the next auditor run —
that consumer window is unchanged (boundary: MIX rule vs snapshot, not
cron bodies or the dashboard freshness rule). A live register that is
valid JSON with a jobs list of dicts but nonsense field values is judged
by MIX counts and the other rules, not refused here.
