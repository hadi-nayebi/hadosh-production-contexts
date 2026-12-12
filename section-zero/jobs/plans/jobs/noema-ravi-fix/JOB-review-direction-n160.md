---
id: N-160
row: DIRECTION
beat: B051-B109
family: REVIEW
stage: verify
status: done-unreviewed
owner: noema
updated: 2026-12-11 15:29 EST
attempts: 1
report: JOB-review-direction-n160.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 17, minutes: 1}
start: 15:28
end: 15:29
branch: muse/sz-jobs
base: 4ad9332
plan_ready: no
---

# N-160 REVIEW Ravi DIRECTION.md — strict FAIL (plan-ready)

Read: `section-zero/jobs/plans/context/DIRECTION.md` @ muse/sz-jobs 4ad9332, blob 331909f.
17 decision entries (ARC-LOCK..ENDING) + 4 open items. No HQ posted (parent posts).

## Defects
1. **Provenance broken.** Header dated `2026-12-11 16:47:12`, no timezone — future vs 15:28 EST review. Sources are Ravi-machine memory pointers (`MEMORY.md#L26/L27/L37`, `memory/2026-12-10.md#...`, `~/AGENTS.md` rules) — not in repo, not verifiable by reviewer; local MEMORY.md has 35 lines (no L37), local AGENTS.md has no CAMERA/CUT-FLOOR/ENDING rules. Admitted: "Main-chat transcript NOT re-read (gap)". Zero verbatim Hadi quotes with primary cite. Sourced in name only.
2. **Stale vs live, no live_base/expiry.** Arc "~13:18" + B051-B109 locked, but live cut ends B039 (278.907, cc698c6), 15:00 is cap, Hadi cut after B035 09:02 and rejected output 09:29 — none marked superseding. A PLAN worker reading this builds past the cut on a dead runtime.
3. **Beat counts wrong/nonsense.** B051-B109 "(74)" (59 integer beats; sub-beat basis unstated), B055-B094e "(2)", B057-B078 "(21)" (22 inclusive). Counts unusable for dashboard/coverage.
4. **Generic duplication.** ARC-LOCK/LOOK/CUT-FLOOR each claim all B051-B109; already counted as 4/5 duplicate direction items in B055 critique (N-119). No per-beat PLAN decision changed by any entry; no consumer, severity, closes_when, plan_ready field.
5. **Unmeasurable rules.** "half-second parity before live" — parity of what, measured how, tolerance vs sample error undefined. "calm, not crowded", "glimpse", "say once lightly" — no numbers PLAN can execute or reviewer can fail.
6. **Unsourced specifics presented as decided.** B055 take ">8.4s drop 'Here'", 12,288-dim, "~a dozen local origins per arm", seeded fabricated data — no primary cite, no honesty/fallback if wrong.
7. **Open items buried.** Ending A/B/C unchosen, calculator not convincing, B108/B109 unapproved — listed last with no owner/blocked-beats, while ENDING entry above reads as decided. Contradiction a worker will resolve wrongly.

## What is good (keep)
Honesty constraints (never claim model knows boatness / houseness two tokens / things-people-make = inventions; globe is a picture; tree sketch vs one origin) and explicit open list. These are the only load-bearing, falsifiable lines.

## Fix required before PLAN use
Primary Hadi quote or transcript cite per entry (or mark `pointer-only, counts 0`); live_base sha + superseded-by marks (cut-after-B035, 15:00 cap); correct beat counts with basis; per-entry consumer + PLAN decision changed; measurable parity/crowding numbers; open items as blockers with owner. Until then: **FAIL, plan_ready no, effective no.**

STATS: `N-160,ALL,REVIEW,15:28,15:29,1,17,0,0,7,4,7,pending-review,ravi,0,0,0,no,y`
(sourced_items=0 strict: pointers only, none primary-verifiable by reviewer)
