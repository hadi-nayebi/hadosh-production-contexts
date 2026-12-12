---
id: N-255
row: CTX-W-B038
beat: B038
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:08 EST"
attempts: 1
report: JOB-ctx-w-b038-n255.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:06"
end: "17:08"
branch: muse/sz-jobs
---

# N-255 W B038 primary observe

ARC: ARC-4 (third number / speed axis straight up; speed independence, tray mark unchanged). 13-arrow rule not yet in force — pair only, pre-B039 13-vessel map.

Primary read (reachable, read as text, not run): `assets-intake/glaze/spatial.py`, `glaze/scene/scene.py`, `glaze/scene/registration.json`, `glaze/scene/README.md`, `glaze/production-notes.md`; oned beat-pdfs = Beats 9–20 only, not B038 primary. final_script B038 same, 4:29.9, 9.2s cut: "Watch the speedboat rise. Its mark stays put. Speed can change on its own because its axis is perpendicular to both directions on the tray." sz-jobs `plans/context/B038.md` plan_ready:no, gaps_open:23, sources_read:12 — already dense (lift/foot/corners/pulses covered); claims below are only what B038.md does not state. json_writes=0.

3 load-bearing claims, 0 duplicates vs B038.md:
1. **Hull is not at the arrow tip, and its shadow is not the mark.** Primary `scene.py` render tail: hull anchor = tip + camera-right × (±1.09 world units, houseboat right / speedboat left), leader line tip→anchor, hull bottom 2px above anchor, name label at anchor+18px; the blurred tray shadow sits under the *anchor* (foot z=0.14, ellipse ±43×±5px), fading as 80/(1+tip_z×0.45) and blurring 3+tip_z×1.6 as the boat rises. Decision: PLAN must offset hulls sideways from tips (never centre hull on tip, which would hide the arrowhead/dot) and must not use the moving/fading hull shadow as the "mark stays put" visual — shadow tracks the hull anchor, the registered pin does not move.
2. **A permanent pin+drop-line exists under the temporary orange emphasis — and the orange ring is tiny in primary.** `scene.py`: whenever lift>0.01 both boats get a dashed line pin→tip (boat colour, alpha 168) plus r=3px dot at the tray pin, all beat; the orange foot overlay (alpha 240×foot) only adds a second dashed line and an ellipse ring of just ±9×±4px, width 3, at 1280×720. So "its mark stays put" already has a permanent visual in primary; orange is emphasis, not the mark itself. Exact-size copy would reproduce the defect Hadi flagged (barely noticeable) — PLAN must keep permanent pin/drop-line AND enlarge ring beyond primary ±9×±4, not copy it literally.
3. **The pair's tray pins are near-coincident by registration — do not separate them for readability.** `registration.json`: origin (688,489), speedboat pin (762.26,567.23), houseboat pin (782.80,571.86) in the flat 1280×720 registration — pins only ~21px apart, both arrows from the shared origin. That near-overlap *is* the teaching point (same size, same history); all separation in B038 is signed height above/below the reference plane. Spreading pins apart on the tray to declutter would falsify size/history equality and break "mark stays put."

Gaps: placed Ravi onsets not re-measured this pass, live b036-040 fragment not re-opened, chip [6,2,3] source still not in glaze (known B038 gap), Hadi chat wording still unverified in transcript, plan_ready=no. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-255,B038,W,17:06,17:08,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
