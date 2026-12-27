# REV-METHOD — method review of every finished fix (Hadi H115, Dec 24, 2026 23:23)

Code/data only. Verdict = is this how a professional Blender artist would do it (cited), not just does the output pass. Grids and dashes excluded (GRID-METHOD owns them). Counts: right 24, shortcut 11, unsure 2. Not judged: FA-J13 (grid), FA-J32 (dashes), FA-J18 (no fix yet).

Common shortcut pattern: values computed in Python and baked as a key on every frame (tether, leader rod, card lift, camera aim/orbit, shaft tails, min width, B040). Professional pattern: relationships expressed live in the scene (parenting to Hub empties, Stretch To / Track To / Child Of constraints, drivers, Delta Transforms) with a few sparse keys, so later edits cannot break them.

| Job | Verdict | Method note | Source |
|---|---|---|---|
| FA-J1 | **right** | Identity film frame + Hub empties + assertion checks: standard pipeline validation. | Blender Python API Object.matrix_world / validation-script practice |
| FA-J2 | **right** | One static FILM_FRAME empty parenting all roots = standard way to transform a whole scene rigidly; no re-keying. | https://docs.blender.org/manual/en/4.3/scene_layout/object/editing/parent.html |
| FA-J3 | **right** | Direction defined from data in world frame (equal-angle d4), keys re-derived sparse. | https://docs.blender.org/manual/en/4.3/scene_layout/object/editing/parent.html |
| FA-J4 | **shortcut** | Tails computed per frame then sparse-keyed to equal the hub: equality by numbers, can drift. Pro: shafts parented to their Hub empty (tail at Hub origin by construction), length via Stretch To head. | https://docs.blender.org/manual/en/4.3/scene_layout/object/editing/parent.html |
| FA-J5 | **shortcut** | Camera aim written as per-frame keys (apply_u5.py f2972-3236 loops). Pro: Track To constraint on a target empty at the hub, influence/target switch keyed sparsely for easing. | https://docs.blender.org/manual/en/4.3/animation/constraints/tracking/track_to.html |
| FA-J6 | **shortcut** | Alpha envelopes keyed on 21,128 segment objects. Redo owned by GRID-METHOD/KIT-GRID (one grid asset, sparse keys); no separate job. | https://docs.blender.org/manual/en/4.3/editors/graph_editor/fcurves/editing.html |
| FA-J7 | **right** | One world-ratio radius value; no per-frame sizing. | https://docs.blender.org/manual/en/4.3/scene_layout/object/editing/parent.html |
| FA-J8 | **right** | Measurement only; no change needed. | https://docs.blender.org/manual/en/4.3/editors/dope_sheet/editing.html (move/retime keys) |
| FA-J9 | **shortcut** | Hold orbit written per frame. Pro: camera child of a pivot empty at the hub, pivot rotation 2 keys (or Follow Path); combined with FA-J5 Track To. | https://docs.blender.org/manual/en/4.3/scene_layout/object/editing/parent.html |
| FA-J10 | **unsure** | Photo fade computed per frame f186-216; research whether a shared material alpha with 2 keys reproduces it. | https://docs.blender.org/manual/en/4.3/editors/graph_editor/fcurves/editing.html |
| FA-J11 | **shortcut** | U6 re-keyed every object location/rotation (8 min) instead of the FILM_FRAME parent empty used in U5: different method for the same job in adjacent units. Pro: one static parent empty, as FA-J2. | https://docs.blender.org/manual/en/4.3/scene_layout/object/editing/parent.html |
| FA-J12 | **shortcut** | j12_relay_fix keyframe_insert every frame 1-2346 on 27 shafts; j12c collapses per frame. Pro: shafts parented to Hub|common, Stretch To head, visibility sparse keys. | https://docs.blender.org/manual/en/4.3/animation/constraints/tracking/stretch_to.html |
| FA-J14 | **right** | One factor applied to existing scale F-curves; no new keys. | https://docs.blender.org/manual/en/4.3/editors/graph_editor/fcurves/editing.html |
| FA-J15 | **unsure** | Keys are sparse (1/1845/1862) but duplicated on 38 line objects; structure belongs to GRID-METHOD (one grid control). Re-judge after grid asset. | https://docs.blender.org/manual/en/4.3/editors/graph_editor/fcurves/editing.html |
| FA-J16 | **shortcut** | Model offset added to keys is fine (Delta Transform is cleaner), but the leader rod is baked per frame f1021-1293. Pro: rod with Stretch To to an empty on the model. | https://docs.blender.org/manual/en/4.3/animation/constraints/tracking/stretch_to.html |
| FA-J17 | **right** | Retimed existing keys; correct. | https://docs.blender.org/manual/en/4.3/editors/dope_sheet/editing.html (move/retime keys) |
| FA-J19 | **right** | Head mesh resized to standard ratio and resting on tray by geometry, not per-frame. | https://docs.blender.org/manual/en/4.3/editors/graph_editor/fcurves/editing.html |
| FA-J20 | **shortcut** | Tether loc/rot/scale baked on every frame 2560-4084 from a formula. Pro: anchor empty parented to Word|speedboat + Stretch To / Damped Track constraint (or hook-driven curve) so it stays live under any later edit. Houseboat leader (X4) only logged, not fixed. | https://docs.blender.org/manual/en/4.3/animation/constraints/tracking/stretch_to.html |
| FA-J21 | **right** | Ray Visibility Shadow off on thread meshes. | https://docs.blender.org/manual/en/4.3/scene_layout/object/properties/visibility.html (Ray Visibility > Shadow) |
| FA-J24 | **right** | One constant world offset on all location keys = equivalent of a Delta/parent offset; acceptable. Note 105 unparented drum objects: group under an empty in future. | https://docs.blender.org/manual/en/4.3/scene_layout/object/properties/transforms.html (Delta Transforms) |
| FA-J25 | **right** | Measured: no change needed. | https://docs.blender.org/manual/en/4.3/animation/constraints/tracking/track_to.html |
| FA-J26 | **shortcut** | 122,188 per-frame scale keys on 115 objects. Pro: one driver per line radius = max(base, k*Distance(camera,obj)) (driver Distance variable) or a shared GN group; no baked keys. | https://docs.blender.org/manual/en/4.3/animation/drivers/drivers_panel.html (variable type Distance) |
| FA-J22 | **right** | Exit keys moved to hold through phrase. | https://docs.blender.org/manual/en/4.3/editors/dope_sheet/editing.html (move/retime keys) |
| FA-J23 | **right** | Overlaps removed in the font file itself (fontTools/pathops), font repointed: fixes the source. | fontTools/skia-pathops removeOverlaps (fontmake practice for static fonts) |
| GATE-harden | **right** | Validation code. | Blender Python API Object.matrix_world / validation-script practice |
| FA-J27 | **right** | Border width moved from curve Offset (known concave-corner fill spill) to Bevel Depth, the standard outline method. | https://docs.blender.org/manual/en/4.3/modeling/texts/properties.html (Geometry: Offset/Extrude/Bevel) |
| FA-J28 | **shortcut** | v3 writes per-frame delta keys f1-330 from a bump formula. Pro: 3-4 sparse eased delta_location keys (or offset action layer) on the card. | https://docs.blender.org/manual/en/4.3/scene_layout/object/properties/transforms.html (Delta Transforms) |
| FA-J29 | **right** | Static heights set equal to hub; note: parenting the grid to the Hub empty is the durable form (covered by grid asset). | https://docs.blender.org/manual/en/4.3/scene_layout/object/editing/parent.html |
| FA-J1fix | **right** | Adds per-frame tail/parent-chain asserts; validation code. | Blender Python API Object.matrix_world / validation-script practice |
| FA-J30 | **shortcut** | B040 world matrix baked per frame f680-704 copied from the camera-parented pose, so it still rides camera motion. Pro: either camera apparatus (stays camera child, waived) or a world object held at one location with sparse keys; Child Of with keyed influence for the hand-off. | https://docs.blender.org/manual/en/4.3/animation/constraints/relationship/child_of.html |
| FA-J31 | **right** | Spec window from narration; config only. | Blender Python API Object.matrix_world / validation-script practice |
| GATE-fix2 | **right** | Validation code. | Blender Python API Object.matrix_world / validation-script practice |
| GATE-U1 | **right** | Gate run. | Blender Python API Object.matrix_world / validation-script practice |
| GATE-U2 | **right** | Gate run. | Blender Python API Object.matrix_world / validation-script practice |
| GATE-READER-HIDE | **right** | Evaluates keyed hide_render F-curves per frame. | https://docs.blender.org/manual/en/4.3/editors/graph_editor/fcurves/editing.html |
| FA-J33 | **right** | Builders use the one world frame; camera basis removed. | https://docs.blender.org/manual/en/4.3/scene_layout/object/editing/parent.html |
| FA-J34 | **right** | Proof by construction + inventory of drivers/shaders. | Blender Python API Object.matrix_world / validation-script practice |

## Redo jobs (scheduled, request H115)

- **RD-J20** (redo of FA-J20): U3 tether: anchor empty child of Word|speedboat + Stretch To/Damped Track to pin; remove baked keys; also houseboat leader (X4). Method: https://docs.blender.org/manual/en/4.3/animation/constraints/tracking/stretch_to.html
- **RD-J16** (redo of FA-J16): U4 cutter leader rod: Stretch To empty on model; remove per-frame rod keys; model offset as Delta Transform. Method: https://docs.blender.org/manual/en/4.3/animation/constraints/tracking/stretch_to.html
- **RD-J28** (redo of FA-J28): U4 speedboat card lift: 3-4 sparse eased delta_location keys replacing per-frame bump keys. Method: https://docs.blender.org/manual/en/4.3/scene_layout/object/properties/transforms.html (Delta Transforms)
- **RD-J30** (redo of FA-J30): U4 B040 photo/tag: decide apparatus (camera child, waived) vs world-held object with sparse keys; no baked camera pose. Method: https://docs.blender.org/manual/en/4.3/animation/constraints/relationship/child_of.html
- **RD-J5J9** (redo of FA-J5,FA-J9): U5 camera: Track To constraint on hub target empty + pivot-empty orbit, sparse keys; replace per-frame aim/orbit keys in apply_u5.py. Method: https://docs.blender.org/manual/en/4.3/animation/constraints/tracking/track_to.html
- **RD-J4J12** (redo of FA-J4,FA-J12): U5+U6 shafts parented to their Hub empties, Stretch To head, sparse visibility keys; replace per-frame tail keys. Method: https://docs.blender.org/manual/en/4.3/animation/constraints/tracking/stretch_to.html
- **RD-J11** (redo of FA-J11): U6 re-frame as one static FILM_FRAME parent empty (same method as U5 FA-J2) instead of re-keying every object. Method: https://docs.blender.org/manual/en/4.3/scene_layout/object/editing/parent.html
- **RD-J26** (redo of FA-J26): U6 min line width via driver radius=max(base,k*Distance(camera,obj)) (or shared GN group); remove 122k baked keys. Method: https://docs.blender.org/manual/en/4.3/animation/drivers/drivers_panel.html (variable type Distance)
- **GATE-EVAL** (redo of REV-METHOD): Gate reader must evaluate constraints/drivers (depsgraph per frame), since right-way fixes use constraints; fcurve-eval mode would read them wrong. Method: Blender Python API Object.matrix_world / validation-script practice

Note: GATE-EVAL must land before any constraint/driver-based redo is gated, because the gate's fcurve eval mode does not evaluate constraints or drivers (REV-batch1).
