# Unit 1 vs Unit 2 vs Unit 3: focus to render start (SYS-U1-VS-U3-TIMELINE-2)

Round 2, written 22:13 EST Dec 25, 2026. Round 1 (21:12, verdict shortcut because its headline share had no rule
and couldn't be reproduced) is kept unchanged at `proof/timeline2/U1-VS-U3-TIMELINE.round1.md`.

**Data read.** A frozen copy of `hidden_files/ops/jobs.json`, read at **22:11:24 EST** (1,020 rows, sha256 `bb682f21…`), plus `dailies.json`.
The copies are in `proof/timeline2/`.
**Reproduce.** From `unit3-build/`, run `python3 timeline_classify.py --check`. It regenerates `proof/timeline2/classes.json` and
`CLASSES.md` from the frozen copy and prints `REPRODUCED byte-identical`. `CLASSES.md` lists every job in every class
by name. Nothing in the register was changed.

## Windows (what is counted)

| | Window counted | Minutes | Source |
|---|---|---|---|
| Unit 1 | focus 00:06 → render start 01:45 (RENDER-S1) | **99** | `focus.starts.U1`, RENDER-S1 `started` |
| Unit 2 | focus 02:04 → render start 13:27:29 (RENDER-U2) | **683.5** | `focus.starts.U2`, RENDER-U2 `started_at` (epoch float) |
| Unit 3 | focus 16:31:09 → snapshot 22:11:24 (no render or draft yet) | **340** | `focus.since` |

These are focus→render-start windows, not focus→first-watchable. First watchable, from `dailies.json` (first item that names the unit
after its focus start):
- **Unit 1:** letter proof sheet at 01:35, 89 min after focus. The first moving preview came at 02:06, 120 min.
- **Unit 2:** preview at 16:22, 858 min after focus.
- **Unit 3:** nothing yet, 340 min after focus. The 17:10 draft-size contact sheet is a Unit 2 frame, so it doesn't count.

## How jobs were classified (three rules, side by side)

A job is counted in a unit's window if its start stamp falls inside the window. Start and finish stamps are read in both
shapes the register holds, ISO strings and epoch floats, using the pipeline's own `drift_check.parse_t`.

- **A, pipeline label (narrowest).** The job counts if `focus.job_kind(job) == "system"`. This is the same video/system label the dashboard and
  throughput use. If a row has an explicit `kind`, that decides. Unlabelled rows, which is all of Unit 1, fall back to id
  prefixes, type ops, reviews of system jobs, or no unit.
- **B, process.** Everything in A, plus every type-ops job, plus any review whose every reviewed job is B. This adds the reviews of
  system work that carry `kind=video`.
- **C, broad gate/check.** Everything in B, plus any job whose id names a gate or check (GATE, CHECK, CI, COMPARE, AUDIT, SCANNER,
  STAGING, PREFLIGHT, SELFTEST, FLOORS, OVERLAP, INFRAME, RECHECK, PROOF, VERIFY, DRYRUN, KNOWN-BAD, MUTANT, RETIRE),
  plus reviews of those. **C includes film checks** such as compare, letter proof and screen floors. It is an upper bound on
  "work that doesn't make film", not a waste count.

**Worker-minutes** are finish − start for each job in the window.
- They **include queue and wait time** (CPU-lock queue, Blender admission), not only work.
- A job with no finish counts 0, so totals are lower bounds.
- A finish at or before its start, or a stamp after the snapshot, is a **bad stamp**. It counts 0 and is listed by name in `CLASSES.md`.

## Side by side

| | Unit 1 GEN | Unit 2 GEN | Unit 3 GEN (to 22:11) |
|---|---|---|---|
| GEN scene built | 01:06 (60 min) | 10:34 (510 min) | **not yet** |
| Render / draft start | 01:45 (**99 min**) | 13:27 (**683.5 min**) | **none** (340 min so far) |
| Jobs started in window | 46 | 284 | 190 |
| Worker-min, all jobs | 271 | 1,499 | 1,587 |
| **A** jobs / worker-min | 4 (9%) / 26 (10%) | 114 (40%) / 555 (37%) | **82 (43%) / 608 (38%)** |
| **B** jobs / worker-min | 4 (9%) / 26 (10%) | 119 (42%) / 576 (38%) | **87 (46%) / 618 (39%)** |
| **C** jobs / worker-min | 12 (26%) / 138 (51%) | 181 (64%) / 886 (59%) | **128 (67%) / 966 (61%)** |
| Bad stamps in window / no finish yet | 3 / 8 | 1 / 7 | 11 / 11 |
| Build verdicts shortcut : right (round 1, to 21:12) | 0 : 33 | 64 : 74 | 33 : 33 |
| Blender busy in window | most of it (ESTIMATE) | — | **about 15% (ESTIMATE)**: see below |

**Reading it honestly.**
- **On the like-for-like rules (A or B), Unit 3 spends about 4–5 times Unit 1's share on process.** That's 43–46% of jobs and
  38–39% of worker-minutes, against 9% and 10%.
- **On the broad rule (C), the gap is much smaller.** Unit 1 already spent 26% of its jobs and 51% of its worker-minutes on checks
  (letter proof, compare, rechecks), all of which caught or proved real film faults. Unit 3 is at 67% / 61%.
  So "checks grew from almost nothing" is true only for process work (A/B), not for checking as a whole.
- **The round-1 headline of 59% jobs / 48% worker-minutes is withdrawn.** It matches none of these rules.
- **The conclusion holds under every rule.** Unit 3 spends a much larger share on non-film work than Unit 1, while its focus→render time
  is already 340 min and climbing, against Unit 1's 99.

**Reconciliation with the round-1 review.** Run at `--now 2026-12-25T21:09:00-05:00` on this snapshot, the script gives Unit 3:
- A: 164 jobs, 73 (45%) / 553 worker-min (41%)
- B: 78 (48%) / 563 (42%)
- C: 110 (67%) / 840 (63%)

The reviewer's hand counts were 74 / 564 for A, 79 / 574 for B, and 67% / 65% for the broad rule. The job totals agree (164 and 1,334 at 21:09).
The small differences come from rows the register gained or edited between 21:09 and 22:11: stamps re-written, reviews registered later.
The reviewer's broad rule wasn't published, so C here is its own stated rule, not a reproduction of it.

**Known limits of the rules.**
- Rule A marks Unit 1's KIT-ARC-KEYS and KIT-FILTER as system, because unlabelled `KIT-` ids fall back to the system prefix list.
  They are film kit code. Without them, Unit 1 A/B is 2 jobs (4%), so the 9% is an upper bound.
- Rule C matches on id words. A film job whose id contains "PROOF" or "CHECK" counts as a check. Every row is listed, so any
  row can be disputed by name.

**Bad stamps.**
- Three Unit 3 reviews carry start stamps on Dec 26 at 02:40–02:54 "−05:00". The VM wrote UTC time labelled −05:00 (02:40 UTC is 21:40 EST):
  REV-SYS-CPULOCK-MIGRATE-CALLERS, REV-U3-SPEC-MERGE, REV-KIT-CHUNK-SCOPED-BUILD-2.
  They fall after the snapshot, so they are outside every window and Unit 3's counts are slightly low.
- The 11 in-window bad stamps are mostly the same clock fault on finish times. They are listed in `CLASSES.md`.
- The fault was reported by the KIT-BUILD-NO-CI-GATE-2 builder at 21:55 and is not fixed in this job.

**Blender busy is an estimate, not measured from the register.**
- Sessions known to 21:12, from round 1: the Unit 3 dump (14 min failed run before the 18:46 VM replacement, then 31 min) and
  the props-library smoke run (about 6 min), about 51 min in total.
- Since then: at least one grid-library Blender session around 21:47, which the dashboard saw while it ran. Its length isn't recorded.
- About 51 of 340 min is roughly 15%. The register has no per-session Blender log, so this can't be derived from it.
- Blender was **blocked by gate 16:31–18:33 (122 min)**. That figure was verified by the round-1 review.

## Did each Unit 3 step exist in Unit 1, and did it catch anything Hadi would see?

Not re-measured in round 2. The table below is round 1's, measured at 21:12 and verified by REV-SYS-U1-VS-U3-TIMELINE.
Later findings are noted in brackets.

| Unit 3 step (jobs, worker-min) | In Unit 1? | Caught a viewer-visible defect? |
|---|---|---|
| Dump, assets, boats map, cam rig | yes (in build) | inputs; cam rig makes tray drift 0.0 px (screenshot #25) |
| Hub height (4, 42) | no | **yes**: round-1 fill would float history axis 0.034 above grid for 174 frames |
| Spec fill (3, 87) | yes (extract_spec) | **yes**: fade error up to 0.091 opacity f126–146; galleon leader anchored wrong |
| Arrow/grid/leader builder (4, 69) | no (Unit 1 has none) | **yes**: galleon leader missing, arrows had no colour route |
| Screen floors (1, 92) | no | [21:53 review: all 9 "failures" were measurement artefacts mid-grow; none a real defect; redo running] |
| Screenshot trace (6, 30), label-in-frame (4, 53) | no | mapping/check only; nothing rendered yet |
| Whole-repo CI green + CI reruns (9, 159) | no | **no**: 18:17 run 48/51, "none film-facing"; film run 19:36–20:11: 1 pass, 1 fail, 26 never ran, 0 film defects |
| Film-only gate / CI snapshot / draft gate (10, 101) | no | no; this was the cure for the CI block above |
| Kit staging scanner ×5 + merge staging ×3 (15, 74) | no | no; the staging code was then made non-importable |
| Text-overlap check, rejected twice (4, 44) | no | no; nothing wired; redesigned |
| CPU-lock priority/starvation/migrate + render-detect (9, 54) | no | no; these repaired the queue that the shared lock plus CI created |
| Claim-proof quality/claim gate (7, 40) | no | no; dropped 19:09 as checks-on-checks |
| Register claim-proof at entry (2, 41) | no | no (register hygiene) |
| Dashboard debt union/duplicate (9, 39) | no | no; superseded; false debt still shown |
| First-round-causes research, ops cause notes, draft policy (14, 59) | no | no |

## Ranked cut list: steps Unit 3 paid for that never changed a frame (to 21:12, round 1, verified)

| # | Step | Worker-min | Wall cost to film |
|---|---|---|---|
| 1 | Whole-repo CI green chain + reruns before Blender | 159 | **Blender blocked 122 min** (16:31→18:33) on non-film failures |
| 2 | Film-only gate / snapshot / draft-gate rebuild | 101 | needed only because of #1 |
| 3 | Kit staging scanner (5 rounds) + merge staging (3) | 74 | 0; code retired after |
| 4 | CPU-lock priority + render-detect (9 jobs) | 54 | queue still on: spec fill ~35 queue / 45 work min |
| 5 | Text-overlap check (2 rejected rounds) | 44 | 0 |
| 6 | Register claim-proof at entry | 41 | 0 |
| 7 | Claim-proof quality / claim gate | 40 | 0 |
| 8 | Dashboard debt chain | 39 | 0 |
| 9 | Process research / cause notes / draft policy | 59 | 0 |
| | **Total** | **≈611** | plus 122 wall-min of idle Blender |

These worker-minutes include queue time, the same as above. The list was not extended to 22:11. Jobs after 21:12 (skills audits, timeline
redo, delivery-check rounds) are in the class lists in `CLASSES.md` but not cut-judged.

## The three biggest root causes (unchanged from round 1; numbers corrected)

1. **Unit 3's content was new to the builder, and the gap was found working forward, one link at a time.** `build_unit.py` read no
   arrows, leaders, grid or boats map. That needed nine new links, found at 19:30, 19:35, 19:52, 20:28 and 20:34 instead of in
   one backward walk at 16:31. The build was also all-or-nothing, so chunk C1 (frames 1–842) waited on the whole unit.
2. **The gate stack grew between units and sat in front of the film.** Unit 1 passed about 4 checks. Unit 3 had 31 film-tier CI checks
   (58 in total), and `build_unit.py` refused to run on stale CI. That cost 122 min of blocked Blender. Process share
   (rule A/B) went from **9–10% to 38–46%**. (Hadi's 21:19 yes removed CI from in front of Blender.)
3. **Rework plus one shared CPU.**
   - Shortcut-to-right builds went from 0:33 (Unit 1) to 33:33 (Unit 3).
   - Every heavy step queues on one lock on 1.5 CPUs.
   - Three VM replacements (16:40, 18:46, 20:46) killed CI run 2, the first dump run and the spec-fill check chain.

**Not covered.**
- Unit 1 had prep before its focus (GATE-U1 Dec 24 22:33, INV-U1 23:48), so its 99 min isn't all its work.
- Unit 2's window overlaps Unit 1's render and lock (to 05:16).
- Unit 1's verdicts were recorded in short form.
- Worker-minutes miss jobs with no finish stamp, and the clock-fault stamps above.
