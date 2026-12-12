---
id: N-521
beat: B026
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:51 EST"
branch: muse/sz-jobs
---

# N-521 W B026 primary recheck

ARC: ARC-3 size×history plane (sourced: B026.md title/concepts, glaze checkpoint comparison) — recheck only, no new ARC claim.
Primary read (text/grep only, no code run): `assets-intake/glaze/source/early.py`, `glaze/checkpoint.json`, `glaze/production-notes.md`, `glaze/README.md`; `sz-jobs/section-zero/jobs/plans/context/B026.md` (plan_ready:no, sources_read:0, CLOCK row missing). Dedup vs N-243 (summary/no-new-boat, axis coords/standing labels, glaze=plate-not-scene): 0 duplicates below.

3 load-bearing claims, 0 duplicates:
1. **At B026 only axisfix is live; name replacement has ended.** early.py main loop runs 5710 frames @30fps encoder (~190s, covers B026 src start 165.21 per B026.md), `replace_names` only `1066<i<3850` (~35.5–128.3s), `axisfix` only `i>3640`. So vessel names visible at B026 are the original cut's, not glaze re-typography; do not credit/plan glaze name styling for this beat, only axis plaques.
2. **Axis plaque overlay is per-frame colour-gated, not guaranteed continuous.** axisfix samples `im[y+4:y+7,x+5:x+9]` and `continue`s (skips plaque) if `c[0]-c[2]<12 or c.mean()>115` (early.py:40-41). PLAN/verify must check B026 frames in player for plaque flicker/dropout where background behind a label brightens — presence cannot be assumed from the >3640 start alone.
3. **B026's two axes are load-bearing later, so their legibility here is a setup obligation.** glaze checkpoint.json `comparison` + production-notes.md:5: the later pair "share size and history in this teaching map. They differ in speed" — that payoff only reads if size/history positions established/summarised at B026 stay stable and legible. Any B026 restyle must preserve axis meaning/positions, not just local contrast.

Gaps (unchanged, gaps_closed:0): CLOCK B026 row/unmeasured cut, live b026-030 STABLE unsynced, event table empty, style-sheet cite missing in B026.md, plaque-gate behaviour unverified in player. plan_ready:no, reviewer:ravi pending-review, never self-review.

STATS: `N-521,B026,W,17:50,17:51,1,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y`
