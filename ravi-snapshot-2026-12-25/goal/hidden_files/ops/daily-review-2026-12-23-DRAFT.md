# Daily review — Wed Dec 23, 2026 (DRAFT for ~21:30 EST)

Prepared 07:33 EST as prep only. **Nothing has been pushed anywhere.**
Re-run `daily.py` + `performance.py` at the review so the numbers cover the
whole day; figures below are the state at ~07:30 EST.

Views (regenerated and eye-checked 07:33 EST, both render cleanly):
- `files/dashboard/daily-2026-12-23.png`
- `files/dashboard/performance-2026-12-23.png` (+ `perf/performance-2026-12-23.csv`)
- `files/dashboard/all-dashboards.pdf` (newest first)

Minor cosmetic flags for later, not fixed here (one-writer rule; dashboard job
owns the tooling): right-edge labels clip slightly in the daily CPU/memory
panel; performance CSV has one negative duration (K6, −9.9 min, approx times
inverted) and B1 at 0.0 min, so per-type totals carry that noise.

## Agenda (proposed, ~30–45 min)

1. Day in pictures: daily view + performance view (5 min).
2. What worked / what hurt: 2× events, stalls, review catches (10 min).
3. Lessons added today — keep, merge, or drop any? (5 min)
4. Agree the sync protocol below (repo/branch names, what goes where) (10 min).
5. First sync under the agreed protocol + read-backs (10 min).
6. Scratch-folder deletion decision (table at the end) (2 min).
7. Tomorrow: locks for Units 3–5, Cut 17, Unit 6/7 next steps.

## Day summary (as of ~07:30 EST)

- **Blocks:** 67 in plan.json — 63 done, 3 running (Unit 6 v1 build,
  Units 3–5 join review, Cut 17 morning runbook), 1 blocked (E1 Drive tidy,
  parked by Hadi's no-moves call). Daily view shows 59 blocks in its day
  window, 55 done at draw time.
- **Workers:** 67 worker entries across the day (64 done, 3 running at
  07:29). Minimum-three-workers rule held while parallel jobs existed.
- **Asks / work debt:** 46 asks — 41 done, 4 running, 1 scheduled (this
  review), **0 DEBT**. Debt stayed at zero in every dashboard run.
- **Film:** Units 1–2 locked; Cut 16 published (PR #81). Units 3 v2, 4 v1,
  5 v1 delivered for Hadi's review, each after an independent review that
  caught real faults (contrast washout, leader-line pop-on, join step,
  flash timing). Clean music found; shutter/chimes separated. Cut 17
  scripted end to end + morning runbook (~59 min after locks). Unit 6
  inventory done, v1 building. Kit label builders + linked workshop set
  done. Unit 7 prep done — narration takes for locked lines do not exist
  (critical path).
- **Resources:** renders in 21 of 34 samples; renders ~40% of the 1.5-core
  budget on average, all work ~82%. Peak memory 127% early (false metric —
  see 2× events); 7 over-memory samples, all from that early metric.

## Estimates vs actuals (performance.py, day window)

Totals: **19.1 h actual vs 22.3 h planned** across typed blocks
(two-type blocks count under each type; running blocks measured to now).

| Type | Blocks | Actual | Planned | Median actual | Median wait |
|---|---:|---:|---:|---:|---:|
| research | 6 | 74 min | 140 | 14 min | 2 min |
| review | 11 | 178 min | 185 | 14 min | 0 min |
| build | 29 | 687 min | 770 | 20 min | 1 min |
| publish | 4 | 86 min | 85 | 22 min | 0 min |
| ops | 9 | 121 min | 160 | 8 min | 19 min |

Reading: research and ops estimates run generous (~half); build/review
land close in aggregate; publish is exact in aggregate but lumpy per block.
Wait time is near zero except ops (dashboard cadence). Suggest tomorrow:
halve default research/ops estimates, keep build/review as-is.

## 2× events and stalls

All three ≥2× blocks predate or straddle the 01:21 rule, and all were
waiting, not working:

- **A6 Cut 14 final QA: 53 vs 10 min (×5.3).** Re-flagged twice with no
  action; root cause was the unreachable memory gate (below).
- **C1 Save lessons: 84 vs 20 (×4.2)** and **D6 Unit 2 Doc: 43 vs 10
  (×4.3)** — approx/backfilled times, started before midnight; treat ratios
  as soft.
- **Memory-gate deadlock (~01:21):** gate wanted 1500 MB free; VM shows
  ~450 MB free because memory is held outside our processes. Workers slept
  30+ min. Fixed: gate on pressure + our process memory, max wait 60 s;
  2× rule written into SOUL/AGENTS/dashboard job. This is the open repair:
  it closes when a job next hits its limit and Ravi stops/re-estimates/
  restarts unprompted, or Hadi says the handling satisfies him.
- **R3 Unit 3 review ~35 vs 15 min** (queue log; plan block K11 shows
  22 vs 20 — reconcile tonight): OOM redo, finished before intervention;
  slightly over 2×, noted, no restart needed.
- Near-misses 1.5–1.8×: D7 Unit 2 merged pass (54/30), K7 consolidation
  prep (47/30), A4 Assemble Cut 14 (10/6). Unit 4 build 92/65 (×1.42),
  render-dominated.
- No stalls, deadlocks or 2× overruns in any dashboard run since ~02:00.

## Lessons added today (28 in lessons.md)

Grouped; full text in `lessons.md`, many already in worker skills:

- **Act, don't report:** 2× rule; split work vs wait time; quiet parent +
  finished children = bottleneck; check deliverable evidence before calling
  a worker stuck; one writer for ops folder; test renders write no snapshot.
- **Measure the right thing:** memory by pressure/our processes; render
  load by pipelines+threads; parallel work by output cadence; render cost
  by moving frames, held frames ~free; splice QA by brightness shift vs
  ±10 frames (~2 levels = codec noise).
- **Review what the viewer sees:** accent contrast on real background +
  eye-check at phone size; check both joins; visible peak frame from
  pixels, not the key; curve scans miss one-way pop-ons.
- **Structure over patch:** clean music + separate SFX; scene re-timed in
  the same job as the movie; retiming covers renderer code/backdrop
  lookups; seam-check before splicing; audit permanent elements across
  later units up front; prep proves inputs exist (Unit 7 narration).
- **Coordination:** shared material contract + broadcast invalid methods;
  build+QA coordinator typed build+review; one block per merged job;
  block `units` = units rendered only; checkpoint log before moving on;
  kill whole process tree on render timeout.
- **SOUL.md changes today:** "Fix the structure, not the symptom" and
  "Check the screen before proposing" (05:07, told to Hadi 05:15).

## Sync protocol — PROPOSAL, not agreed

Private Muse repos only; `hadosh-production-contexts` stays project-only.
New Ravi branches; never touch the previous Ravi's `ravi/*` branches,
never force-push.

| Repo (private) | Proposed branch | Contents |
|---|---|---|
| `hadi-nayebi/muse-goals` | `ravi2/section-zero-ops` | ops folder (plan/workers/history/asks/lessons/job-queue, dashboard code, runs, snapshots), goal docs, job docs |
| `hadi-nayebi/muse-backup` | `ravi2/self` | SOUL.md, IDENTITY.md, AGENTS.md, MEMORY.md + memory topics, custom skills |
| `hadi-nayebi/muse-harness` | `ravi2/harness` | kit/ (code + docs), protocols, connector docs (no credentials) |

**Never pushed:** credentials/tokens/keys of any kind, voice notes,
large media (movies, blends, FLAC/WAV, dashboard PDF/snapshots if Hadi
prefers data-only — decide tonight), Drive IDs are fine as text.
Custom-connector folders: docs/scripts only, credential values never.

**Procedure once agreed** (save final text to `sync-protocol.md`):
1. One commit per repo/branch per day, via the token helper
   (`custom.github-pat`, reread its CONNECTOR.md first); message dated.
2. Read back each branch head + file list; record SHAs in
   `sync-protocol.md` log.
3. Local ops git history stays the during-day record; the daily push is a
   snapshot, not a replacement.
4. If a push fails or read-back mismatches: stop, report, do not retry
   blind or force.

Questions for Hadi: branch names OK? Snapshots/PDF in muse-goals or
data-only? MEMORY.md in muse-backup, or keep memory local only?

## Scratch folders — Hadi's delete decision (nothing deleted)

Disk: 150 GB total, 14 GB used (9%) — no pressure; this is tidiness.

| Folder | Size | Note |
|---|---:|---|
| `cut17-prep/dryrun-mech/` | 905 MB | Cut 16 mechanics test; delete after Cut 17 built |
| `cut17-prep/dryrun-full/` | 886 MB | full-chain test; delete after Cut 17 built |
| `cut17-prep/overlay-test/` | 795 MB | overlay proof; keep REPORT.md/compare.json, rest deletable |
| `cut17-prep/dryrun/` | 663 MB | first dry run; delete after Cut 17 built |
| `cut17-prep/retime/` | 207 MB | proof clips/reports; keep reports |
| `cut15-build/seg/` | 203 MB | old segments |
| ops folder total | 105 MB | incl. 37 snapshots, 28 run records |

Recommendation: delete the four dry-run/overlay bulk folders after Cut 17
publishes (~3.2 GB), keep all reports/JSON. Awaiting Hadi's word.
