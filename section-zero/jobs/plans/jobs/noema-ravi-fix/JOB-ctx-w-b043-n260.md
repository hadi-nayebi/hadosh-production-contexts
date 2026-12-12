---
id: N-260
row: CTX-W-B043
beat: B043
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:07 EST"
attempts: 1
report: JOB-ctx-w-b043-n260.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 1}
start: "17:06"
end: "17:07"
branch: muse/sz-jobs
---

# N-260 W B043 primary observe

ARC: ARC-4 (3D above tabletop, B036–B048; src: hadi-chat 2026-12-11 16:35 ARC-4 via JOB-arc-tag-b036-048-n235.md: B043 "argue similarity, 3 axes named", pair in 13). 13-arrow local space in force.

Primary read: `assets-intake/computer/world.json`, `computer/workshop_geometry.py`, `computer/fleet.py`, `computer/notes.py` L20-23; sz-jobs `plans/context/B043.md` (plan_ready:no, gaps_open:13, sources_read:8); `jobs/P062-full-video/final_script.json` B043 kind:same src:cut start 294.02 dur 6.87 speech 5.7: "This cutter patrols the coast. On our map, it comes close to the houseboat in size, history, and speed." Preflight: `workshop/ending.py` (strip recipe authority cited in B043.md) is NOT in local assets-intake (only computer/glaze/oned) — strip timings below are not re-verified primary this pass; no fake claim on them.

3 load-bearing claims, 0 duplicates vs B043.md:
1. **"Close" is quantifiably near-identical in 3D — delta 0.056 world units.** Primary `computer/world.json` points: houseboat [0.9637,-1.7069,-1.14], cutter [1.0069,-1.6869,-1.11]; per-axis deltas size 0.043, history 0.020, speed 0.030 (computed this pass). B043.md asserts closeness only qualitatively. PLAN decision: pair rays must render near-overlapping/adjacent tips at this separation — if placed tips look clearly separated, geometry is wrong, not a style choice; conversely labels/tags need deliberate offset or they collide at true positions.
2. **Cutter has no flat-map pin — its ray is a 3D emergence, never a 2D tray position.** Primary `computer/workshop_geometry.py` offsets(): `assert set(pins)==set(names)-{'cutter'}`; comment: "The cutter has no flat exposure. During the turn it emerges at its neighboring houseboat, but is never drawn or counted in the saved 2D map"; plane fallback substitutes houseboat pin for cutter. B043.md visual[0] assumes held green cutter ray/tag in 13-ray flower without this constraint. PLAN must not back-project cutter onto flat size×history tray or invent a flat pin; any flat-phase frame showing cutter at distinct 2D coordinates contradicts primary.
3. **Hulls must NOT look similar — similarity is coordinates only, purpose is in silhouette.** Primary `computer/fleet.py` specs L6: houseboat (3.5, beam 1.0, 'home'), cutter (4.4, beam 0.83, 'patrol'); patrol gets second raised box + mast wire to z=1.8, home gets longer cabin box (x to +0.25·length vs patrol +0.09). So cutter is ~26% longer, narrower, masted. PLAN: do not scale/match hulls to sell "close"; keep distinct patrol vs home silhouettes so B044 purpose split is already legible in B043 picture. Supporting: `computer/notes.py` '52' — "Identify houseboat and cutter at their neighboring tips. Reveal size, age and speed in sequence on the recorded words. End before purpose regrouping" (sequence + no purpose regrouping yet; note primary says "age", narration "history" — conflict already open in B043.md, not recounted).

Gaps: workshop/ending.py unreachable locally (strip fade/highlight recipe unverified primary this pass); clock unreconciled — final_script start 294.02/dur 6.87 vs B043.md cut 274.07–280.93 and CLOCK 274.06–280.26, placed Ravi onsets unmeasured; live B043 unbuilt; plan_ready=no. json_writes=0.

STATS: `N-260,B043,W,17:06,17:07,1,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
