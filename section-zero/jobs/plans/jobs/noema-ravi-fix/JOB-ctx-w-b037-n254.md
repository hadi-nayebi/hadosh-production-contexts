---
id: N-254
row: CTX-W-B037
beat: B037
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:07 EST"
attempts: 1
report: JOB-ctx-w-b037-n254.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 1}
start: "17:06"
end: "17:07"
branch: muse/sz-jobs
---

# N-254 W B037 primary observe

ARC: ARC-4 (3D camera above tabletop, background blur, focus centre above table; B037 = reference-speed grid lift, zero plane for 3rd dimension) per JOB-arc-tag-b036-048-n235.md. 13-arrow rule n/a — pre-local-space tray pair only.

Primary read (preflight reachable): `assets-intake/glaze/scene/scene.py:113-167`, `glaze/production-notes.md`, `glaze/scene/README.md`; final_script B037: "Let this grid mark a reference speed. The speedboat points above it. The slower houseboat points below." Ravi B037.md plan_ready:no, passes_done:9, gaps_open:16 — this pass adds decisions only, no restatement. json_writes=0.

3 load-bearing claims, 0 duplicates vs B037.md:
1. **Signed heights are deliberately asymmetric — do not equalize in PLAN.** `scene.py:159`: speedboat tip `z+0.78*split`, houseboat `z-1.14*split` (houseboat 1.46× farther below than speedboat above), and houseboat's second split phase runs later (`12.05–13.95` vs speedboat `9.9–12.55` in glaze clock). Narration order (speedboat above, then houseboat below) is pictured by staggered arrival, not simultaneous symmetric split. Equal ± heights or synced arrival would falsify both the reference-speed reading (houseboat much slower than reference, speedboat moderately faster) and the word order.
2. **The plane grows while it lifts — reference speed is not tray-bound.** `scene.py:113,123-124`: lift `ease(t,6.88,10.48)`, height `2.07977*lift`, z fixed across sheet (comment L120), but lattice span expands `0.98→2.43` (`ease(t,8.2,11.8)`) over xs −14..14 / dy steps, revealed by traveling light wave. Decision: PLAN must show expansion beyond tray footprint during/after lift (production-notes: "level, expanding cyan lattice… Signed height above or below the reference plane encodes speed"), so B039 full-vessel map inherits a plane already larger than the tray. Lift-only (fixed footprint) contradicts primary and makes B039 expansion unmotivated.
3. **Two labels, two anchors, one missing in cut — unresolved, blocks plan_ready.** `scene.py:148-153`: neutral dashed Speed shaft pierces the plane (`z-1.25*lift` to `z+0.85+0.25*lift`, comment: distinguish vertical axis from two data vectors), 'Speed' chart at shaft top, 'Reference speed' chart at grid corner `p([hi,hi,z])` offset — different objects. B037.md frames: SPEED label present, 'Reference speed' absent all beat. Narration's first sentence names the grid itself as reference, so dropping its label leaves the zero plane unlabeled while the axis is labeled. Ravi/Hadi ruling needed: restore corner label (primary) or accept narration-only; worker does not guess. Shaft must extend below plane either way — above-only shaft cannot picture "below".

Gaps: Reference-speed label ruling, CONCEPTS C### ids, plaque-vs-handwritten, Hadi chat H2 (all per B037.md), placed Ravi onsets vs glaze clock unmeasured, ARC-4 blur/focus unverified in player, plan_ready=no.

STATS: `N-254,B037,W,17:06,17:07,1,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
