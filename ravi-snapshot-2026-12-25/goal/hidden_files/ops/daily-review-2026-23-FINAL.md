# Daily review — Wed Dec 23, 2026 (FINAL, merged)

Merged from `daily-review-2026-12-23.md` (21:34 EST, backup/sync/questions)
and `daily-review-2026-12-23-ops-summary.md` (21:35 EST, summary/timeline/2×
events). Views, eye-checked 21:31–21:32 EST:
`files/dashboard/daily-2026-12-23.png` (1080×33465),
`files/dashboard/performance-2026-12-23.png` +
`perf/performance-2026-12-23.csv`, `files/dashboard/all-dashboards.pdf`
(144 MB, newest first). Cosmetic flag, dashboard job owns the tooling: the
daily image's last lesson overlaps the "Job performance" heading; numbers
are readable in the performance image and CSV. **Nothing was pushed
anywhere.** Token reads verified tonight on all three private repos; branch
lists match the Dec 23 record, no `ravi2/*` branch exists yet, and the
previous Ravi's `ravi/*` branches were not touched.

## 10-line summary

1. 167 blocks in the plan: 163 done, 1 running (grid bake), 1 waiting
   (grid builds, approved 21:29), 2 blocked (Drive tidy, parked).
2. 168 workers ran today. At least three ran at once whenever parallel
   jobs existed.
3. 70 asks in the ledger at 21:14 EST: 52 done, 16 running, 2 scheduled.
   **Zero work debt** on every dashboard, all day.
4. Film: Units 1–2 locked; Cut 16 published. Units 3–6 got the full
   rollout: arrow standard, labels B, missing animations, pauses, clean
   music.
5. Tonight: Unit 6 flicker found and fixed at the source; same fix in
   Unit 5; the local-origin grid became a standard, built, faded, proofed.
6. Narration: fal billing explained ($29.07 spent before Ravi + $10.93
   left = $40); batch plan brings all 118 Unit 7–14 lines to about $3.10.
   Nothing generated, no spend today.
7. Time: 39.6 h actual vs 55.6 h planned. Research, build and ops finish
   well under estimates; publish is exact.
8. Six 2× events since 07:30, each handled; the grid bake was
   re-estimated four times instead of split.
9. 25 lessons added since 07:30 (57 in total). Repeated theme: measure
   the right thing, at the size Hadi judges it.
10. Tomorrow: clear gates before asking Hadi; split slow blocks; measure
    isolated, at phone size, in every unit.

## Film timeline (job-queue.md through 21:30)

- Morning: Units 3, 4, 5 and 6 delivered as Ravi versions, each
  independently reviewed. Units 3 and 4 passed review; Units 5 and 6
  scenes fixed (flicker, labels, clean music, missing animations).
- 14:26: Hadi's arrow, label and missing-animation asks. Arrow standard
  into the kit: heads doubled, true 3D cones in depth scenes, tips fixed.
- 15:23: lock package, 43 decisions. **16:30: "all yes".**
- Rollout builds: Unit 3 v5, Unit 4 v3, Unit 5 v4 scene, Unit 6 v3b scene.
  Labels B: axis 16 px capitals, boat names 20 px lowercase. Clean music
  for Units 4–6, shutter as its own sound.
- 19:14: Unit 6 arrowhead flicker — equal heads swapped the "smaller one
  shrinks" rule frame by frame. Fixed with a time-stable shrink, 0 jumps.
  Same fix in Unit 5 (271 jumps → 0) plus the f1962 one-frame star glitch.
  Kit rule fixed too.
- 19:20: local-origin grid standard. 19:39: grid as an event; Unit 7 gets
  the house grid. 19:50: lines fade, never stop sharply. Kit built; fade
  proven (worst step 1.75/255, end 0.03/255); in-place proofs for Units
  4, 5 and 6. **21:29: "Build as recommended"** — grid build → final
  Unit 5/6 renders → reviews → Hadi's locks → Cut 17 → Unit 7.
- Fal: key works, $10.93 left; no reusable Unit 7–14 takes. Billing check
  explained the missing credit. Batch narration plan ready. No money spent.
- Resources: renders in 48 of 91 samples, averaging 32% of the 1.5-core
  budget (all work 68%). Peak renders 7. The 127% peak-memory figure and
  7 over-memory samples are the early false metric from before the fix.

## Estimates vs actuals (performance.py, whole day)

158 blocks in the day window, **39.6 h actual vs 55.6 h planned**
(two-type blocks count under each type; the still-running grid bake is
measured to draw time).

| Type | Blocks | Actual | Planned | Median actual | Median wait |
|---|---:|---:|---:|---:|---:|
| research | 25 | 220 min | 490 | 5 min | 5 min |
| review | 39 | 479 min | 565 | 8 min | 0 min |
| build | 75 | 1,460 min | 1,991 | 13 min | 1 min |
| publish | 4 | 86 min | 85 | 22 min | 0 min |
| ops | 15 | 131 min | 205 | 3 min | 16 min |

Research estimates run about double the actual, ops about 1.6×; build and
review land under plan in aggregate; publish is exact. Wait time is near
zero except ops (dashboard cadence). Tomorrow: halve default research
estimates, trim ops, keep the rest. Overruns come from blocks that gained
scope (grid bake) or waited on another block (proof sheet, mask check),
not from typical work. Two review blocks (M59 50 min, M61 30 min) show
7-minute placeholder estimates — copy the estimate from the brief at launch.

## Every 2× event

Since 07:30 (six):

| Block | Estimate → actual | What happened | Handling |
|---|---|---|---|
| Grid bake + fade proofs | 35 → 60 → 75 → 90 → 105 min; 108 at 21:32, still running | Scope added twice (fade standard, event C scale-up); VM restart killed one bake | Re-estimated each dashboard; interrupted for a report 21:20. **Should have been split at the second re-estimate:** Unit 6 proofs sat ready from 20:56. |
| Proof-sheet review | 25 → 50 min (2.0×) | Waited in bounded checks on re-baked event C | Finished 21:25; rightly refused the invisible first C. The waiting counted as "working". |
| Kit final selftest + mask check | 15 → 30.5 min (2.0×) | Queued behind the bake for the render slot | Stopped at its bound and reported. Unit 6 mask check still to run; now a render gate. |
| Unit 3 v5 pulse shift (M38) | 5 → 12 min (2.4×) | Range render + splice cost more than the edit | Delivered, reviewed PASS. Estimate counted only the edit. |
| Unit 3 v3 full render | 16 → 34 min | VM restart (SIGTERM) at about f3600 | Resumed from cache; re-estimated to 55. Every Blender entry takes the absolute lock, resumes included. |
| Unit 4 v2 render | stopped at 27 min | Join review found wrong label measure and drifted cards | Stopped at once; rebuilt as v3; delivered 19:13, PASS. |

Before 07:30, the worst overruns of the day, all waiting not working:
C1 Save lessons 84 vs 20, A6 Cut 14 final QA 53 vs 10, D6 Unit 2 Doc
43 vs 10 — all predate or straddle the 01:21 two-times rule and the
memory-gate deadlock it came from. No deadlocks since that fix; no
unbounded wait loop.

## Lessons since 07:30 (25; 57 logged today in `lessons.md`)

- **Measure the right thing:** label size as ascender height; re-measure
  every unit when a method fails; isolate an element before measuring;
  check proofs at the size Hadi judges them; plot arrowhead size over
  time; READY TO RENDER means axis words measured in pixels.
- **Act on time:** added scope means a new estimate in the same message;
  a wait-loop worker counts as waiting; split at the second re-estimate;
  clear render gates before a decision sheet.
- **Coordination:** one absolute render lock for every Blender run; briefs
  name which worker owns which files; dashboard orders go into the next
  brief; settle film-wide colours before parallel builds; one decode pass
  per film; at a gate, stop and leave a restart script.
- **Show the real thing:** proofs show the real element in place, before
  and after, never a marker; draft packages alongside the work.

Many are already folded into the worker skills. SOUL.md gained typed
workers, full-context questions, deciding like Hadi, "check the screen
before proposing", "fix the structure, not the symptom". AGENTS.md gained
dashboard orders/cadence/minimum-three-workers and Drive/backup
conventions. IDENTITY.md carries the production-partner character.
Standards, unit-upgrade and the five worker skills updated through the day
(worker_ops and worker_review as late as 21:03–21:21).

## Top 3 process changes for tomorrow

1. **Clear every gate before asking Hadi.** Selftests, mask checks and
   photo plans done before a decision sheet goes out, so a "yes" starts
   renders in the same minute. (Tonight the yes waited on the mask check.)
2. **Split, don't stretch.** At the second re-estimate, deliver what has
   landed and give the rest its own block and deadline.
3. **Measure isolated, at Hadi's size, across all units.** Every proof
   checked at phone size; every number from the isolated element; a
   method that fails once is re-run in every unit before lock.

## Backup inventory — what would sync (first sync = everything)

- **Ops:** local git repo, 88 commits today, 209 tracked files, 191 MiB of
  git objects — almost all dashboard snapshots (93 files, 197 MB on disk).
  The data itself is small: plan/workers/history/asks/lessons/job-queue,
  dashboard code, 84 run records (7.5 MB), perf CSVs. Voice notes in
  `ops/voice` (108 MB) excluded, always.
- **Self:** SOUL.md, IDENTITY.md, AGENTS.md, MEMORY.md, `memory/topics/`
  (18 KB), custom skills (8 folders, 84 KB).
- **Harness:** production kit (55 files, 8 MB — 21 Python, 3 Markdown,
  1 JSON, plus 23 .pyc, 6 PNG, 1 .blend), custom-connector docs and
  helper scripts only (72 KB total; never credentials, never
  `.write-lock` files).
- **Never pushed:** credentials/tokens/keys, voice notes, movies, blends,
  FLAC/WAV. The all-dashboards PDF is 144 MB, over the 100 MB per-file
  limit of the commit helper, so it cannot go to GitHub this way at all.
- **Scratch (delete decision, nothing deleted):** about 3.2 GB of Cut 17
  dry-run folders (`dryrun-mech` 905 MB, `dryrun-full` 886 MB,
  `overlay-test` 795 MB, `dryrun` 663 MB; sizes from 07:33).
  Recommendation: delete after Cut 17 publishes, keep the reports.

## Sync protocol — PROPOSAL for Hadi to agree (not yet saved, nothing pushed)

No `sync-protocol.md` exists yet; per the agreed plan this first session
proposes the protocol. Private Muse repos only;
`hadosh-production-contexts` stays project-only. New branches; never touch
the previous Ravi's `ravi/*` branches; never force.

| Repo (private) | Proposed branch | Contents |
|---|---|---|
| `hadi-nayebi/muse-goals` | `ravi2/section-zero-ops` | ops data + code (plan, workers, history, asks, lessons, job-queue, dashboard code, runs, perf), daily + performance PNGs, goal/job docs. **Not** snapshots, voice, or the PDF |
| `hadi-nayebi/muse-backup` | `ravi2/self` | SOUL.md, IDENTITY.md, AGENTS.md, MEMORY.md + memory topics, custom skills |
| `hadi-nayebi/muse-harness` | `ravi2/harness` | kit code + docs (no .pyc/.blend/PNG), protocols, connector docs/scripts (no credentials) |

Procedure once agreed (final text saved to `sync-protocol.md`):
1. One commit per repo/branch per day via the token helper, dated message.
2. Read back each branch head and file list; record commit SHAs in the
   protocol log.
3. Local ops git history stays the during-day record; the daily push is a
   snapshot, not a replacement.
4. On failure or read-back mismatch: stop, report, never force or
   blind-retry.

Recommendation on snapshots: data-only. Snapshots can be redrawn from run
records and history; pushing ~200 MB of PNGs a day would bloat the repo
within a week. The daily and performance images (about 7 MB together)
carry the day's picture.

## The three questions already sent to Hadi (21:32 EST)

1. **Branch names and sync shape.** Three new branches —
   `ravi2/section-zero-ops` (dashboards/ops data), `ravi2/self` (soul,
   identity, memory, skills), `ravi2/harness` (kit/protocols) — agreed as
   proposed, with the first sync right after and read-backs, or different
   names/split? Recommendation: agree as proposed.
2. **Snapshots: data-only or include them?** Proposal keeps dashboard
   snapshots and the 144 MB PDF out of GitHub, pushing data plus the
   daily/performance images (snapshots redraw from data). Alternative:
   include snapshots, accepting roughly 200 MB/day of repo growth.
   Recommendation: data-only.
3. **Memory in the backup.** Proposal puts MEMORY.md and memory topics in
   private muse-backup, which Hadi plans to share with ChatGPT later —
   same project memory, but also personal memory. Option A: include.
   Option B: soul/identity/instructions/skills only, memory stays local.
   Recommendation: A for continuity, genuinely Hadi's call.

Also on the table, no rush: deleting the ~3.2 GB Cut 17 dry-run scratch
after Cut 17 publishes (reports kept).

## Disagreements between the two source files, resolved

- **Block counts:** 158 blocks/155 done (first file) vs 167/163 (ops
  summary). Different scopes, both kept: 158 is the performance.py day
  window; 167 is the whole plan (163 done, 1 running, 1 waiting,
  2 blocked). The status breakdown agrees in both.
- **Asks:** 70 asks, 52 done (first file, ledger at 21:14) vs "about 70,
  51–52 done" (ops summary). Used the ledger figures; the summary was
  hedging from memory.
- **Build actual:** 1,460 min (first) vs 1,461 (summary). Used 1,460:
  the type actuals then sum to exactly 2,376 min = the stated 39.6 h
  (planned sums to 3,336 = 55.6 h). The 1,461 is rounding.
- **Lessons:** 57 (first) vs 25 (summary). Both kept: 57 all day,
  25 since 07:30.
- **2× events:** the first file names only the early worst three plus
  M38 as "the only later block past 2×"; the summary lists six since
  07:30, including the grid bake, proof-sheet review and kit check at
  2.0× and two stopped/resumed renders. The first file's claim does not
  survive the summary's evidence, so all six are listed, with the early
  three kept as pre-07:30 context.
- **Questions:** the first file bundles branch names and snapshots into
  one question (two questions total); three were sent to Hadi. Split
  back into the three as sent, matching the morning draft's list.
