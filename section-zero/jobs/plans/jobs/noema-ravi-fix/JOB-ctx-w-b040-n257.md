---
id: N-257
row: CTX-W-B040
beat: B040
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:08 EST"
attempts: 1
report: JOB-ctx-w-b040-n257.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:06"
end: "17:08"
branch: muse/sz-jobs
---

# N-257 W B040 primary observe

ARC: ARC-4→5 bridge — ARC-4 third-number (speed) map is complete at B039; B040 photographs it, and that registered photo is the object ARC-5 (houseboat/cutter purpose pair, then computer entry) keeps re-entering. Not a decorative keepsake.

Primary read: `assets-intake/computer/Radial-3D-snapshot.png` (viewed full-size), `computer/README.md`, `computer/world.json`, `computer/pins.json`, `computer/notes.py`; sz-jobs `plans/context/B040.md` (plan_ready:no, sources_read:0) + `B036-040.md`; final_script B040 kind:same start 284.05 dur 3.0 speech 2.2: "Let's keep a picture of this pattern, too."

13-in-photo check: PASS on labels, FAIL on distinct shafts — image shows exactly 13 nameplates (speedboat, runabout, hovercraft, longship, trireme, yacht, kayak, canoe, coracle, galleon, carrack, houseboat, cutter) but houseboat+cutter share one green arrowhead/shaft. See claim 2.

3 load-bearing claims, 0 duplicates vs B040.md/CTX-W-B040:
1. **The B040 capture is a registered source asset, not a free redraw.** Primary `computer/README.md`: the grounded archive "provides the 13 lifted world points, camera, projection, and two original snapshots. Keep pins.json and world.json byte-identical to those sources… No screen-space replacement endpoint tables are permitted for the workshop poses" and "The approved 3D source renderer reproduced the entire saved speed photograph pixel-for-pixel"; later, "Start the depth reveal in the registered speed photograph's pose and keep all thirteen shafts." Decision: whatever B040 captures (print2-b040) must reproduce `Radial-3D-snapshot.png` pose/geometry, or every later recall/re-entry inherits a registration jump. A prettier re-composed 13-arrow fan at B040 is a defect, not an improvement.
2. **13 labels ≠ 13 separable arrows at B040: cutter is the added 13th and is near-coincident with houseboat.** `pins.json` has only 12 vessels (no cutter — the flat 2D set); `world.json` points has 13, cutter added. README: "The cutter enters with the speed photograph." World coords houseboat [0.964,-1.707,-1.14] vs cutter [1.007,-1.687,-1.11] differ by only ~0.04/0.02/0.03 — an order smaller than inter-vessel spacing — which is why the snapshot shows one green shaft carrying both labels. Decision: PLAN must not force 13 visually separated shafts in the B040 photo (that would falsify the closeness B041–B043 then interrogates: "still point together"); the pair's near-identity IS the picture's content.
3. **Identity colour lives in the arrows at B040, not the nameplates — do not colour chips yet.** Snapshot: speedboat shaft brown/orange, houseboat/cutter green, other ten blue; all 13 nameplates plain cream. README: "Boat identity colors stay with their arrows through the speed view. Color each photographed nameplate during a stationary hold" (a later computer-section event, notes.py beat 45: "The photographed names take their identity colors"). Decision: B040 print must preserve exact arrow colours with uncoloured plates; colouring nameplates at capture time steals the later identity beat and breaks photo-to-photo matching.

Gaps: placed Ravi take onsets unmeasured (flash-before-"picture" vs on-"picture" conflict in B036-040 §0.5 vs §11 unresolved), live b036-040 fragment not re-opened this pass, CLOCK t0 conflict (OPEN-1 in B040.md) still open, plan_ready=no. json_writes=0.

STATS: `N-257,B040,W,17:06,17:08,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
