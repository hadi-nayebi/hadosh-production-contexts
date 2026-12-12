---
id: N-139
row: "?"
beat: B055
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 15:28 EST"
attempts: 1
report:
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: pending-review
  sourced_items: 8
  minutes: 2
start: "15:26"
end: "15:28"
branch: muse/sz-noema-ctx
---
# B055 CODE observe (staged p072-exec b051-055.new.json vs live cc698c6: B055 not live, film ends B039)
CLAIMS:
1. Beat 357.010-366.444 U05/M07/M12, narration exact changed line, voice-b055 357.110-364.344 ravi-b055, 2.10s tail. src beats/audio_runs. purpose/on_screen_text still "draft: needs Hadi".
2. avg-b055 group box[150,470] angle-11.056, shaft stretchX8.865 white7px, head at864.5 => tip ~(1020,300) mean-of-tips value hard-coded, formula/count (12 vs13) NOT in code - recompute risk if tips move.
3. DEFECT timing: avg draw/opacity 354.417-354.867, head in by354.867 - grows in B054, ~4.0s before "average" onset358.91 and 2.14s before B055 starts; plan was grow356.55-357.00 in gap. Viewer sees answer before question ends.
4. Pulses correct shape: pulse-average/share-b055 amount0.1 attack0.15 release0.2, cues358.74/362.09=onset-0.17 peak onset-0.02, both scale avg-b055; spacing3.35s ok. No pulse/cue for "boatness" itself.
5. label-boatness image asset label-boatness-plate-b051 box[538.5,112,330,84] time360.317-371.352 opacity/y14->0 360.317-360.567, leader-boatness-b055 M700,198 L689,365 1.5px #f2eef6 same keys. Entry ~2.7s before spoken "boatness" (~363, no cue in code to verify) - label spoils word; plate asset vs ink-no-plaque scope unproven.
6. Hold good: avg/label/leader held to371.352 into B056, no fade at366.444 (D9 avoided in code).
7. on_screen_text=[] despite boatness label on screen - caption/inventory code lies.
8. Repo shell nodes empty, staged build never integrated; shaft dim-to-60% key not in avg node (elsewhere/unverified).
GAPS: live re-fetch, boatness onset cue, ray count/formula in code, label cap/contrast measure, player frames 354/357/360/363.
HADI: none found.
STATS: N-139,B055,CODE,15:26,15:28,2,8,8,0,0,0,3,pending-review,ravi,0,0,2,no,y
