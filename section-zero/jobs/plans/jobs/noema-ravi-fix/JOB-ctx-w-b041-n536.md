---
id: N-536
beat: B041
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

# N-536 W B041 primary recheck (glaze)

Primary read (text/grep only, no code run): `assets-intake/glaze/{README.md,production-notes.md,checkpoint.json,scene/README.md,scene/registration.json,scene/scene.py}`; context `sz-jobs/section-zero/jobs/plans/context/B041.md`. Dedup vs N-258 (computer/projected-pair angle, cutter_alpha, identity palette) — none repeated. ARC: not asserted from glaze (see claim 1).

3 claims, 0 duplicates:
1. **Glaze is not a B041 source — it ends at Beat 37, before the flower/cutter.** `checkpoint.json`: `"end_beat": 37`, 7298 frames @30fps, comparison line is the size/history/speed question; `production-notes.md` title "Grid-map continuity through Beat 37"; grep of glaze md/json/py: zero hits for cutter / "Which two" / "same way". Decision: glaze may only ground B041's inherited setup (pins, typography, signed-speed convention); any cutter, 13-ray, or search-pause claim citing glaze is unsourced — use flower/computer primaries (N-258) instead.
2. **2D pin continuity verified, but speedboat speed offset changed between glaze and flower — do not reuse glaze tip geometry.** `scene/registration.json`: houseboat pin [782.797,571.862], speedboat [762.255,567.234] — matches B041 context vessels.json houseboat [782.8,571.9], speedboat [762.3,567.2]. But `scene/scene.py` L158 tip z offsets: fast +0.78 / slow −1.14, while context vessels.json speed offsets are speedboat +1.08 / houseboat −1.14. Houseboat −1.14 is continuous; speedboat +0.78→+1.08 is not. Decision: B041 rebuild must take tips from flower vessels.json, not glaze scene.py, or the speedboat ray (the excluded near-miss) sits at the wrong height.
3. **Inherited label spec for B041 chips: 32px vessel tags, leaders verified "throughout later flowers".** `production-notes.md`: Noto Sans, vessel tags regular 32px at 1280×720, axis plaques bold 28px sentence case, names singular/lowercase, "Keep the current 2D label offsets as part of the composition. Verify name-to-pin leaders and legibility throughout later flowers."; `checkpoint.json` type block confirms vessel_tag_px 32 / axis_px 28. Decision: B041's 13 chips inherit the 32px floor and existing label offsets; shrinking tags to fit 13 labels breaks the primary spec — solve crowding via leader/offset layout, not type size. (Distinct from N-258 claim 3, which covered palette colours.)

Gaps: glaze gives no B041 timing/camera/search state; speedboat offset change (+0.78→+1.08) unexplained in either primary; plan_ready=no (context: C-pass/live unbuilt), json_writes=0, reviewer ravi pending-review, never self-reviewed.

STATS: `N-536,B041,W,17:53,17:55,2,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y`
