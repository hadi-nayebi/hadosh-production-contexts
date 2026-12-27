# OPS-CI-FILM-RUN — film-tier CI rerun, Dec 26 2026

One real film-tier CI run, Blender slot free, no Blender session of my own,
no pins/manifests/draft/delivery touched. ci.py was NOT wrapped in cpulock
(it self-serializes per check; wrapping it deadlocks — worker_ops lesson,
Dec 25 04:37). It ran `nice -n 15` directly.

## Commands (cwd ~/workspace/projects/section-zero-blender)

- `python3 kit/ci.py --list` → `list.log` (83 checks listed, rc 0)
- `timeout 1500 nice -n 15 python3 kit/ci.py --tier film` → `ci-film.log`
  - START 2026-12-26T13:12:40Z (08:12:40 EST), END 13:25:36Z, RC 1
  - elapsed 775.7 s; CI wall 726.6 s; snapshot 8894 copied (719 MB) +
    24557 linked in 19.9 s
  - **CI FAIL 32/35** — `GATE REFUSED (film tier): film check not PASS:
    builder-preflight FAIL, u2-cam-rig FAIL, arrow-logic FAIL`
- `timeout 300 nice -n 15 python3 kit/ci.py --require` → `ci-require.log`
  - 13:25:44Z–13:25:54Z (9.9 s), RC 1
  - `CI GATE REFUSED: film check not PASS: builder-preflight FAIL,
    u2-cam-rig FAIL, arrow-logic FAIL`

Per-check verdicts/times/queue extracted from `kit/ci-last.json` into
`failures.log`: serial False, queue_s 0.0, lock_budget_left 1800.0,
kit_changed_during_run [] — so cpulock queue inside CI was 0 s; the wall
time is parallel check work on 1.5 shared CPUs beside sibling jobs
(U3-COMPARE-HARDEN, SYS-FIX-TURN-LEGACY-VERDICT, REV-U3-INTENDED-DIFF-FIELDS
were running). Longest checks: builder-preflight 588.9 s, arrow-logic
583.8 s, selftest-info 232.6 s, compare-gen 175.9 s.

## The 3 film-tier failures (not fixed here; owners named)

1. **arrow-logic** FAIL 1 of 807: `K6 live skeleton arrows.json refused by
   name until fill: ['B023 EARLIER: arrow_seat record shaft_d differs from
   the spec entry (0.014 vs spec 0.018; spec is the only source)']`.
   Owner already registered: `KIT-ARROW-SEAT-RECORD-SYNC` (scheduled,
   system, est 10, depends_on SKILL-COMMANDS-RUNNER which is done — ready).
2. **builder-preflight** `PREFLIGHT SELFTEST FAIL (4 failures)` — the
   arrow/grid/leader import-graph + layer-count cases left after
   U3-PREFLIGHT-SELFTEST-FAIL (right way 07:55 EST). Owner already
   registered: `KIT-PREFLIGHT-ARROW-GRAPH` (scheduled, system, est 60,
   depends_on KIT-WIRE-ARROW-LAYER which is done; est 60 still needs
   Ravi's split/long-reason decision before launch).
3. **u2-cam-rig** `AssertionError: ('spec proof != recomputed',
   worst_px 0.007627042597732725 frame 58, recomputed
   0.007574773378394184 frame 37; points 1220, frames [1,2748],
   tol_px 0.05)`. Both values are far inside tol; the stored spec proof
   is stale against the recomputation. No owner existed — filed
   `U2-CAM-RIG-PROOF-REFRESH` (scheduled, system, est 10, depends
   LOCK-U3: check/proof change between units, pipeline freeze).

## Report tier

48 report-tier checks listed "not PASS" in both logs. They did not run in
a film-only run — that is not 48 failures (same reading as the Dec 25 run
recorded on this job). Filed one job to judge them for real between units:
`OPS-CI-REPORT-RUN` (scheduled, system, est 15, depends LOCK-U3), which
runs the report tier once and files a job per actual failure.

## Known-bad / hostile

The claim's known-bad held live: film checks FAIL → `--require` refused
by name (rc 1, naming all three), it did not pass on a stale or partial
result. No check was NOT RUN / rc125 this time (contrast Dec 25: 25
checks never ran). 32 of 35 film checks PASS, including compare-gen,
builder-dryrun, selftest-info, ci-snapshot, ci-render-detect, cpu-lock.

## Named limits

- Film gate stays REFUSED until the three owners land; nothing here
  admits a render or draft (Blender never waits on this — film checks on
  the built picture travel with drafts; this is the check-code tier).
- Report-tier state is unjudged until OPS-CI-REPORT-RUN runs between
  units; "48 not PASS" must not be read as 48 failures.
- Wall 775.7 s vs est_min 10: parallel checks beside three sibling jobs
  on 1.5 CPUs, queue_s 0.0 inside CI. Estimate for a rerun should carry
  ~13 min wall while siblings run.
