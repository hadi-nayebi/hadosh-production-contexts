# REV-OPS-CI-FILM-RUN — verdict: right way

Reviewed OPS-CI-FILM-RUN against its task, claim_proof and evidence
`work/ops-ci-film-run/` (README, ci-film.log, ci-require.log, failures.log,
list.log). CI was NOT re-run (13 min); verified from `kit/ci-last.json`,
the logs and the live register. Probe: `probe.py` / `probe.log` (PROBE PASS),
live `--require` re-run: `require-rerun.log`.

## Critical list covered

- One real film-tier run + `--require`: ci-film.log START 08:12:40 EST,
  END 08:25:36 EST, RC 1, elapsed 775.7 s, CI wall 726.6 s, snapshot
  8894 copied + 24557 linked; ci-require.log 9.9 s RC 1. ci.py not wrapped
  in cpulock (self-serializes; worker_ops Dec 25 deadlock lesson), run
  `nice -n 15` directly. Blender slot free, no Blender session.
- Derived re-derivation from `kit/ci-last.json` (probe): verdict FAIL
  32/35, wall 726.6, queue_s 0.0, serial False, kit_changed_during_run [],
  snapshot counts match; failures.log rows equal my extraction line for
  line; fail times builder-preflight 588.9 / arrow-logic 583.8 /
  u2-cam-rig 6.0 s; failure tails carry the claimed causes verbatim
  (shaft_d 0.014 vs spec 0.018; PREFLIGHT SELFTEST FAIL 4 failures;
  spec proof != recomputed 0.007627 frame 58 vs 0.007575 frame 37).
- Known-bad held live: 3 film FAILs → `--require` refused by name
  (builder-preflight, u2-cam-rig, arrow-logic), rc 1, in the builder's log
  and again in my live re-run at review time (require-rerun.log, identical
  refusal). No check NOT RUN / rc125 (verdicts only PASS rc0 / FAIL rc1),
  unlike Dec 25's 25 unrun checks.
- Exactly one owner per failure (live register census): arrow-logic →
  KIT-ARROW-SEAT-RECORD-SYNC (scheduled, dep SKILL-COMMANDS-RUNNER done,
  ready); builder-preflight → KIT-PREFLIGHT-ARROW-GRAPH (scheduled, est 60,
  dep KIT-WIRE-ARROW-LAYER done; split/long-reason decision named for Ravi,
  not silently launched); u2-cam-rig → U2-CAM-RIG-PROOF-REFRESH filed
  08:29:01 EST, depends LOCK-U3 (pipeline freeze). The only other open job
  mentioning arrow_seat is KIT-PREFLIGHT-ARROW-GRAPH naming it as a builder
  module in its classification scope — not a duplicate owner of the shaft_d
  failure.
- Report tier not filed as 48 failures: list.log 83 checks = 35 film +
  48 report, disjoint (probe set equality); the 48 "not PASS" names are the
  not-run report tier; exactly one job filed, OPS-CI-REPORT-RUN
  (scheduled, est 15, depends LOCK-U3), and the register census of jobs
  registered 08:10–08:29 EST shows no per-report-check duplicate filings.
- Boundary held: failures not fixed here; no pins/manifests/draft/delivery
  in the evidence or commands; kit unchanged during the run
  (kit_changed_during_run []). Named limit: no-touch cannot be proven from
  mtimes amid sibling jobs editing pins in the same window; the run's own
  commands and snapshot record are the evidence.
- Estimate: est 10, wall 775.7 s elapsed beside three sibling jobs on
  1.5 CPUs, queue_s 0.0 inside CI; README names the rerun estimate
  (~13 min while siblings run). Not a 2x overrun.

## Archive (2 rows, dispositioned)

1. code_done derived commands (`python3 kit/ci.py --tier film`) are
   narrower than the logs they claim (actual: `timeout 1500 nice -n 15 …`
   plus START/END/RC wrapper lines). README carries the exact commands, so
   no consumer is misled; disposition job SYS-RULE1-GAP-REFIRE (the rule 1
   structural owner already registered).
2. Stale carried fields: claim_proof live_shape still reads "55 rows,
   28 film" (live: 83 checks, 35 film) and overrun_cause still carries the
   Dec 25 contention text, not this run's measured cause (README has it).
   Nothing gates on those texts; dropped with reason.

Builder named limits accepted on their evidence, not re-archived: film
gate stays REFUSED until the three owners land (nothing here admits a
render; Blender never waits on this tier); report-tier state unjudged
until OPS-CI-REPORT-RUN between units.
