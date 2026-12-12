---
id: N-533
beat: B038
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

# N-533 W B038 primary recheck (observe only)

Primary reachable, read as text/grep only, never run: `~/workspace/section-zero/assets-intake/glaze/scene/scene.py`, `glaze/spatial.py`; context `sz-jobs/section-zero/jobs/plans/context/B038.md` (plan_ready:no, gaps_open:23). Dedup vs JOB-ctx-w-b038-n255 (hull offset/shadow, permanent pin vs orange ring, near-coincident pins) and B038.md dense passes: claims below state none of those. ARC-4 only as sourced in B038.md STORY / N-255 (speed = independent third number; pair pre-B039 13-vessel map). Never self-reviewed; reviewer ravi pending-review.

3 load-bearing claims, 0 duplicates:
1. **Speed-axis extent is calibrated to the two tips, asymmetric about the reference plane.** `scene.py` render, lift=1: axis tail z_plane−1.25, head z_plane+0.85+0.25=z_plane+1.10, dashed shaft + arrowhead only at top. Houseboat tip z_plane−1.14 sits just inside the tail; speedboat tip z_plane+0.78, +0.30 extra rise in B038 = +1.08, just inside the head. Decision: PLAN must size the axis to contain both signed tips with ~0.02–0.11 margin, not draw a symmetric axis — a symmetric/short axis would either clip the risen speedboat or imply headroom/scale the primary does not have.
2. **Teaching marks are composited behind hulls, so hull placement can occlude them.** `scene.py`: grid, Size/History/Speed axes+labels, split arrows, pin drop-lines/dots, orange foot ring, right-angle corners and origin dot (r=5) are all drawn into `layer` and `im.alpha_composite(layer)` happens before the per-boat loop composites shadow, leader, hull art and name label on top. Decision: PLAN z-order must keep foot-ring/corner marks behind hulls per primary (production-notes: effects behind vessels/names/teaching marks) and therefore position/enlarge marks so the offset hulls cannot cover them — raising marks above hulls to fix visibility would break the primary layering.
3. **Lifted grid is a fading finite lattice, not a uniform sheet.** `scene.py`: lines at xs −14..14·dx, ys −10..10·dy are skipped when ratio=|val|/(unit·reach) ≥ span (2.43 at B038, reach 4/3 by axis), and core/highlight alpha scale with strength=lift·min(1,(span−ratio)·2.9) while glow alpha is flat 115·lift, blurred 4px. Decision: PLAN must fade grid lines toward the lattice edge (hard-edged uniform grid would read as a solid plane/floor and compete with the tray); edge falloff is what keeps the reference plane readable as a reference, not a surface.

Gaps unchanged: plan_ready=no (CONCEPTS ids + Hadi chat wording still open per B038.md), chip [6,2,3] not in glaze, live fragment not re-opened this pass, gaps_closed=0.

STATS: `N-533,B038,W,17:51,17:53,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
