---
id: N-523
beat: B028
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:50 EST"
branch: muse/sz-jobs
---

# N-523 — W B028 primary recheck

Primary read (text/grep only, no project code run): `~/workspace/section-zero/assets-intake/glaze/` (`source/early.py`, `source/make_map.py`, `production-notes.md`, `scene/registration.json`, `README.md`) + `sz-jobs/section-zero/jobs/plans/context/B028.md`. Dedup vs `JOB-ctx-w-b028-n245.md` (question-withheld / canoe-old-kayak-new / ceramic-registration claims not repeated). No ARC tag sourced in files read, so none asserted. Never self-review.

## Claims (3, 0 duplicates vs N-245)
1. **No registered canoe/kayak geometry in glaze primary:** grep for canoe/kayak across glaze `*.py/*.md/*.json` hits only the canoe name-tag templates (`source/early.py:19,35`) and the kayak label offset (`source/make_map.py:7`). `scene/registration.json:1` registers only origin `[688.0, 489.0]` and pins for speedboat/houseboat — no canoe/kayak pin, hull, or arrowhead. PLAN cannot reuse glaze registration for the B028 pair; pin/arrow geometry must be sourced or created and cited.
2. **Canoe tag re-typeset is frame-bounded:** `source/early.py:18` canoe templates are `(444,362,98,22)` and `(381,362,96,23)`; `replace_names` applies only for frames `1066<i<3850` and `axisfix` only `i>3640` (`early.py:50-51`). Any B028 canoe-label legibility claim outside that frame window is unsupported by this primary pass.
3. **Kayak label offset was deliberately revised, do not revert:** `source/make_map.py:7` rewrites kayak tag `(409,361)` → `(397,380)` (Δ −12,+19), alongside similar shifts for longship/trireme/coracle/runabout/speedboat; `production-notes.md:9` says keep current 2D label offsets as part of the composition. PLAN must use `(397,380)`, not the pre-revision offset.

## Gaps (unchanged from B028.md)
- CLOCK.md has no B028 row; cut times unmeasured. Live fragment b026-030 STABLE unsynced. Event table empty; style sheet uncited; Hadi direction unchecked.
- plan_ready: no. gaps_closed: 0 (recheck confirms primary limits; closes nothing).

STATS: `N-523,B028,W,17:50,17:52,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
