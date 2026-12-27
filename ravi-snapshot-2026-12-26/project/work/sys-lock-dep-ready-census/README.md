# SYS-LOCK-DEP-READY-CENSUS

Census of scheduled jobs depending on LOCK-U3, classified real-input vs
freeze-only from each register task text. Deliverable:
hidden_files/ops/lock-dep-census-20261226.md (per-job class and evidence).

- Snapshot: scheduled 30, direct-dependents 21, transitive 6 (preflight chain).
- count real-input keep: 1 (U4-GEN-INPUTS — Hadi's Unit 3 verdict can change
  standards carried into Unit 4; dependency untouched).
- count freeze-only keep-gates: 15 (film/kit/register gates; pipeline freeze
  keeps them behind the lock even though the verdict changes no work).
- count freeze-only keep-hadi-timing: 1 (SYS-DAILY-PICTURES-FROM-REGISTER —
  Hadi said fix the pictures between units).
- count freeze-only remove: 4 — OPS-CI-REPORT-RUN, SYS-ARCHIVE-BASELINE-FUTURE-T,
  SYS-DASH-CNT-TXT-STATUSES, SYS-HOLD-FIXTURE-TESTS. Each gates nothing in
  front of Blender/delivery; LOCK-U3 dependency removed through jobsdb with
  lock_dep_removed reason recorded on the job.
- Ready scheduled live after removal: OPS-CI-REPORT-RUN, REV-U2-FINAL,
  SYS-ARCHIVE-BASELINE-FUTURE-T, SYS-DASH-CNT-TXT-STATUSES,
  SYS-HOLD-FIXTURE-TESTS, SYS-VERDICT-TEST-FIXTURE. REV-U2-FINAL reads ready
  by dependencies but stays unlaunched while the Unit 2 final is parked by
  render policy; the system ready pool is restored without audit inventory.
- Video lane stays declared short (OPS-LANE-NO-BUSYWORK-1330) until LOCK-U3;
  no audit job registered to fill it. That is the named declared-short state
  in the aim.
- Known-bad first (known-bad.log): missing dependent, real-input removal and
  ghost dependent plants each FAIL named; KNOWN-BAD PASS.
- CENSUS PASS source 21 judged 21 named_unjudged 0 difference 0; rerun
  diff-empty; jobsdb check OK (one pre-existing long-job residue named,
  SYS-DAILY-PICTURES-FROM-REGISTER est over the atomic bound, not this job).

Named limits: classification reads task text and consumer tier, not the
future verdict; a freeze-only gating job stays behind the lock by design, so
the ready pool grows only by non-gating work. Transitive preflight dependents
are named in the census and kept; they were not direct dependents.
