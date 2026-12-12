---
id: N-532
beat: B037
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:53 EST"
branch: muse/sz-jobs
---

# N-532 W B037 primary recheck

Primary present (not SKIP): `~/workspace/section-zero/assets-intake/glaze/` (scene/scene.py, scene/README.md, production-notes.md) + `sz-jobs/section-zero/jobs/plans/context/B037.md` (plan_ready:no, passes_done:9, gaps_open:16). Read-only text/grep; no project code run. Dedup vs JOB-ctx-w-b037-n254.md (asymmetric heights, plane expansion, two-label conflict) — none repeated below. ARC: not asserted this pass (no ARC source re-read; N-254's ARC-4 tag left to Ravi review). Never self-review.

3 claims, 0 duplicates:
1. **Size/History are carried into the lifted plane, not replaced by Speed.** `glaze/scene/scene.py:143-147` comment "Carry the two original dimensions into the lifted plane": arrows from lifted center to `[hi[0],gn[1],z]` labeled 'Size' and `[gn[0],hi[1],z]` labeled 'History', gated on `fade>.01` (not lift), labels clipped to frame margins. Decision: PLAN keeps both 2D axis arrows+labels visible at plane height through B037; a Speed-only lifted plane would break dimension continuity into B038/B039.
2. **Both boat vectors share one origin, with dashed drop-lines preserving tray registration.** `glaze/scene/README.md:1` "Both arrows share its origin" + `scene.py:158-161,174`: both arrows drawn center→tip, center dot marked, and when `lift>.01` a dashed line + dot from each boat's original pin `pnt` to its tip `b`. Decision: PLAN must keep shared origin and pin-to-tip dashes; separate origins or missing dashes lose the proof that only height (speed) changed, not Size/History position.
3. **Grid effects composite behind vessels, names, teaching marks.** `glaze/production-notes.md:11` "Keep the effects behind vessels, names and teaching marks" + `scene.py:175-176`: grid/arrow layer alpha-composited before hull sprites and name labels are drawn. Decision: PLAN layer order grid < arrows/shaft < hulls < labels; glow/lattice over hulls or labels contradicts primary and hurts legibility of the signed-height reading.

Gaps (unchanged, plan_ready=no): Reference-speed label ruling, CONCEPTS C### ids, plaque-vs-handwritten, Hadi chat H2 (per B037.md); Ravi review pending.

STATS: `N-532,B037,W,17:51,17:53,2,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y`
