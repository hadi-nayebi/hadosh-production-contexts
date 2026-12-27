# U4-SPEC-MERGE — Unit 4 spec complete for C1 (code-done Dec 26 2026, about 16:10 EST)

Result: `python3 kit/dryrun_build.py unit4-build/spec --range 1-680` **PASS**. All 14 layers ok, 0 rows skipped. Log: dryrun-final6.log.
Next step: `kit/build_unit.py -- unit4-build/spec <out.blend> --range 1-680` (Blender, C1).

## What it does
`unit4-build/merge_spec_u4.py` (`--check` only computes and writes nothing; it is idempotent). Proof goes to `unit4-build/proof/spec-merge-u4.json`.
- **Camera rig.** The 13 RIG_KEYS are copied from spec-camera-fill.json, with reframe_for_map_true_xy false (the Unit 3 GEN value). CO-1 proof: the Unit 3 GEN f4084 camera matches the v3 f1 camera to 2.98e-8. The v3 keyed camera location/rotation channels are dropped, so the rig is the only thing driving the camera.
- **Boats.** The 12 shared boats are asserted equal to Unit 3 GEN. Cutter is -60.5202° at length 0.709, arrow length 0.709, and takes the speedboat's overlap shrink of 0.627; its rig keys are rescaled to the plan rest of 0.613069. overlap_episodes is [].
- **Boat-attached props.** These are re-placed with pin XY = hub + (L+0.091)·dir, a relation measured on all 12 Unit 3 GEN pins (worst 1e-7). Map pin and B039 Vertical projection take the full XY. B037 Lift takes Y only; this is an inference from v3, where Lift y equals pin y on every frame. B038 Plumb line and Size-and-history-stay-fixed stand on the speedboat pin spot. Children follow their parents. Word cards are unchanged, since Unit 3 GEN matches v3.
- **Print (REFV5-3).** B040 | Photograph is now a world object at the v5 f748 pose (loc -4.477, 5.294, 3.043; world scale 2.967). Only B040 and Flash stay camera children.
- **Sound.** mix.proof is PASS u4-audio.json and pauses stay []. The approved trims [[119,-9],[1290,-3]] are recorded as `sound.post_compare_retime` for the 1950 copy.
- **SIGN.** The 10 local sign rows are dropped from layout and always_hidden, so the linked workshop set draws the sign.
- **Rows-A** (OG-4, OG-6, NE-7, BC-1, BC-2, NE-2) are applied. Focus ring runs are corrected to 182-235 and 440-492.
- **Rows-B.** MG-3, AR-4 and CC-1 easing are applied. RD-J28 is archived and the v3 dense card delta keys are restored. SO-5 leaders: enter {0,1}, exit {3,14} fade.
- **Hidden all of Unit 4.** B023 history rods (10 objects) are in always_hidden. 8 CRT shell rows on the linked set cannot be keyed, so they are dropped and declared in set-extras-dropped.
- **Markers.** The None third field is stripped.
- **TODO-FILL.** 17 rows cleared. Kept: ROUNDTRIP ×2 and U4-PHOTO-C2 ×2 (C2).

## Kit changes (pipeline, need review)
- **chunk_scope.py.**
  - Unreadable dump channels and late non-finite cells refuse only within the chunk range.
  - Adds NOT_SPEC DECISIONS-APPLIED, POST_BUILD photo capture rows, and per-unit hide intended_diff_frames.
  - New `unused_materials`: MATERIAL owners in anim/look with no layout, arrow or leader user are dropped from the scoped spec. This dropped 'Map | houseboat | line | glow C6'.
  - test_chunk_scope: 69 PASS (8 new cases for the range rules; no new test yet for unused_materials).
- **spec_eval.fades_applied_problems.** A fades layer with zero groups no longer refuses.
- **build_unit.L2c_link_arrow_materials.** It also links look-param owners. Missing names fall back to the declared `assets.arrow_materials_library` (unit3 u3_props.blend: the Unit 3 GEN arrow and sheen colours). A name in neither library still refuses.
Backups: chunk_scope.py.before and spec_eval.py.before in this folder. Spec before the merge: spec-before/.

## Not done / open
- check_skeleton.py has not been rerun on the final spec; that run was killed mid-way. CONSUMED-PINS and INDEX count rules may flag the merge edits.
- Still pending in DECISIONS-APPLIED (built as v3, per coordinator): SO-5 (row text), NE-1, CC-2, CO-6, PA-1.
- Flags: cutter and speedboat sit 0.48° apart at the same length, so they share the shrink; this needs a viewer check. CRT shell parts draw as the linked set draws them.
