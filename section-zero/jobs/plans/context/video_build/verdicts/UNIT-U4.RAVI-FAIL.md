# UNIT-U4 - FAIL (RV-C1, unit, 16:38 EST)

- handover_in: D97 V8 U3->U4 B036|B037 FAIL
- handover_out: B048|B049 2.7 (dot half-disc, beat-level)
- grade: workshop room look held U4-S1..S4

- **MAJOR** U3->U4 handover (D97 V8 cast + readout-owner continuity) jumps: between B036 last (t=271.47) and B037 first (t=272.07) the table, tray and window are identical (camera holds) but the speedboat teleports from low-left to high-left, the houseboat from centre to centre-right/up, the grid plane lifts ~60 px and the [6, 2, 0] readout jumps from lower-left (x~110,y~190 of 480) to upper-left (x~590-480=110,y~125). Objects move ~10% of frame in 0.6 s with no motion path = unplanned jump at the unit seam. Evidence: rvc1/sweep-merged3/pair-B036-B037.jpg
- **minor** B038->B039: both boats and the SPEED label vanish in one seam frame (arrows kept). Evidence: rvc1/sweep-merged3/pair-B038-B039.jpg

Pre-seal review of a DRAFT (capture pending). Frames rendered by RV-C1 from a scratch merge of VB/scene_nodes/U1..U7.json into a hardlink copy of staging (rvc1/tree, root sha256 ee401d974989a430), boundary -0.3/+0.3 s, under capture.lock. Scene/unit nodes draw under the beat layer.
