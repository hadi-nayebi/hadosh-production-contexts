# Daily review: Wed Dec 23, 2026 (ops summary, 21:35 EST)

Companion to `daily-review-2026-12-23.md`. Another worker wrote that file at 21:34 EST, while this one was being prepared. It holds the backup inventory, the sync proposal and the questions. This file adds the 10-line summary, the film timeline, every 2× event since 07:30, and the top 3 changes for tomorrow. **Nothing has been pushed anywhere.**

Views (re-run 21:32 EST, eye-checked):
- `files/dashboard/daily-2026-12-23.png` (day view)
- `files/dashboard/performance-2026-12-23.png` (+ `perf/performance-2026-12-23.csv`)

## 10-line summary

1. 167 blocks in the plan: 163 done, 1 running (grid bake), 1 waiting (grid builds, approved 21:29), 2 blocked (Drive tidy, parked).
2. 168 workers ran today. At least three ran at once whenever parallel jobs existed.
3. You asked for about 70 things today: 51–52 done, 16 running, 2 scheduled. **Zero work debt** on every dashboard.
4. Film: Units 1–2 locked; Cut 16 published. Units 3–6 got the full rollout: arrow standard, labels B, missing animations, pauses, clean music.
5. Tonight: Unit 6 flicker found and fixed at the source; same fix in Unit 5; the local-origin grid became a standard, built, faded and proofed.
6. Narration: fal billing explained ($29.07 spent before me + $10.93 left = $40); batch plan brings all 118 lines to about $3.10.
7. Time: 39.6 h actual vs 55.6 h planned. Research, build and ops finish well under their estimates; publish is exact.
8. Six 2× events since 07:30, each handled; the grid bake was re-estimated four times instead of split.
9. 25 lessons added since 07:30 (57 in total). The repeated theme: measure the right thing, at the size you judge it.
10. Tomorrow: clear gates before asking you; split slow blocks; measure isolated, at phone size, in every unit.

## Film progress (job-queue.md through 21:30)

- Morning: Units 3, 4, 5 and 6 delivered as Ravi versions, each independently reviewed.
- 14:26: your arrow, label and missing-animation asks. Arrow standard went into the kit: heads doubled, true 3D cones in depth scenes, tips fixed.
- 15:23: lock package, 43 decisions. **16:30: "all yes".**
- Rollout builds: Unit 3 v5, Unit 4 v3, Unit 5 v4 scene, Unit 6 v3b scene. Labels B: axis 16 px capitals, boat names 20 px lowercase. Clean music for Units 4–6, with the shutter as its own sound.
- 19:14: Unit 6 arrowhead flicker. Cause: equal heads swapped the "smaller one shrinks" rule frame by frame. Fixed with a time-stable shrink, 0 jumps. Same fix in Unit 5 (271 jumps to 0) plus the f1962 one-frame star glitch. The kit rule is fixed too.
- 19:20: local-origin grid standard. 19:39: grid as an event; Unit 7 gets the house grid. 19:50: lines fade, never stop sharply. Kit built; fade proven (worst step 1.75/255, end 0.03/255); in-place proofs for Units 4, 5 and 6. **21:29: "Build as recommended".**
- Fal: key works, $10.93 left; no reusable Unit 7–14 takes. The billing check explained the missing credit. The batch narration plan is ready. No money spent.

## Estimates vs actuals (whole day, by type)

| Type | Blocks | Actual | Planned | Median actual |
|---|---:|---:|---:|---:|
| research | 25 | 220 min | 490 | 5 min |
| review | 39 | 479 min | 565 | 8 min |
| build | 75 | 1,461 min | 1,991 | 13 min |
| publish | 4 | 86 min | 85 | 22 min |
| ops | 15 | 131 min | 205 | 3 min |

The overruns are not in typical work. They come from blocks that gained scope (grid bake) or waited on another block (proof sheet, mask check).

## 2× events since 07:30, and how each was handled

| Block | Estimate → actual | What happened | Handling |
|---|---|---|---|
| Grid bake + fade proofs | 35 → 60 → 75 → 90 → 105 min; 108 at 21:32, still running | Scope was added twice (fade standard, event C scale-up), and a VM restart killed one bake | Re-estimated at each dashboard. Interrupted for a report at 21:20. **Should have been split at the second re-estimate:** Unit 6 proofs sat ready from 20:56. |
| Proof-sheet review | 25 → 50 min (2.0×) | Waited in bounded checks on the re-baked event C | Finished 21:25. It rightly refused to send the invisible first C. The waiting counted as "working". |
| Kit final selftest + mask check | 15 → 30.5 min (2.0×) | Queued behind the bake for the render slot | Stopped at its bound and reported. Unit 6 mask check still to run; it is now a render gate. |
| Unit 3 v5 pulse shift | 5 → 12 min (2.4×) | Range render + splice cost more than the edit | Delivered, reviewed PASS. The estimate counted only the edit. |
| Unit 3 v3 full render | 16 → 34 min | VM restart (SIGTERM) at about f3600 | Resumed from cache; re-estimated to 55. Lesson: every Blender entry takes the absolute lock, resumes included. |
| Unit 4 v2 render | stopped at 27 min | Join review found the wrong label measure and drifted cards | Stopped at once; rebuilt as v3; delivered 19:13, PASS. |

No deadlocks since the 01:21 memory-gate fix. No unbounded wait loop.

Estimate hygiene: two review blocks were logged with placeholder estimates. Copy the estimate from the brief at launch.

## Lessons added since 07:30 (25; full text in `lessons.md`)

- **Measure the right thing:** label size as ascender height; re-measure every unit when a method fails; isolate an element before measuring; check proofs at the size you judge them; plot arrowhead size over time; READY TO RENDER means axis words measured in pixels.
- **Act on time:** added scope means a new estimate in the same message; a wait-loop worker counts as waiting; split at the second re-estimate; clear render gates before a decision sheet.
- **Coordination:** one absolute render lock for every Blender run; briefs name which worker owns which files; dashboard orders go into the next brief; settle film-wide colours before parallel builds; one decode pass per film; at a gate, stop and leave a restart script.
- **Show the real thing:** proofs show the real element in place, before and after, never a marker; draft packages alongside the work.

## Top 3 process changes for tomorrow

1. **Clear every gate before asking you.** Selftests, mask checks and photo plans are done before a decision sheet goes out, so a "yes" starts renders in the same minute. (Tonight the yes waited on the mask check.)
2. **Split, don't stretch.** At the second re-estimate, deliver what has landed and give the rest its own block and deadline.
3. **Measure isolated, at your size, across all units.** Every proof is checked at phone size; every number comes from the isolated element; a method that fails once is re-run in every unit before lock.

## Tooling flags (dashboard job owns the code; not fixed here)

- The day view is 33,465 px tall, nowhere near one page, and its last lesson overlaps the "Job performance" footer.
- The performance chart's worst-overrun list still leads with backfilled overnight blocks (C1, A6, D6).

## Sync protocol and scratch folders

Kept in `daily-review-2026-12-23.md` (the fuller version written at 21:34), plus the morning draft's scratch table. Scratch: about 3.2 GB of Cut 17 dry-run folders (`dryrun-mech` 905 MB, `dryrun-full` 886 MB, `overlay-test` 795 MB, `dryrun` 663 MB; sizes from 07:33). Recommendation: delete after Cut 17 publishes and keep the reports. Nothing deleted.
