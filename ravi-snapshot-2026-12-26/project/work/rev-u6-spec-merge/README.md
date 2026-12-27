# REV-U6-SPEC-MERGE — right way

Reviewed U6-SPEC-MERGE (`work/u6-spec-merge/README.md`): staged full spec
GEN 1-2323 merged into live `unit6-build/spec/`. Verdict: **right way**.
No must-fix. Code only, no Blender.

## Critical list covered (evidence beside this file: probe.log, check-rerun.log, dryrun-1-702.log)

- Full spec merged: INDEX/assets/camera/layout/look/photo/render/sets/sound/
  u6-hide-render byte-equal staged, no proof.json/spec-hub-fill.json in spec/,
  INDEX+anim scope_gen [1,2323], chunks C1 1-702 / C2 703-1319 / C3 1320-1835 /
  C4 1836-2323, layout_objects=243 (probe PASS).
- Facing 9 labels at `spec/u6-facing.json` where L6e reads it; kit
  `asset_place.facing_plan` accepts (check-rerun.log), L6e_facing ok in dryrun
  (not vacuous).
- Intended unioned, never replaced: intended_entries=94 = live_before 82
  preserved + 3 staged-only (Boatness, Destination scale+alpha, house
  fan/pins/mean) + 9 rotation; staged 20 entries all present (17 already in
  live), axis_entries=63 subset, no duplicates (probe).
- Rig/FONT-ROT preserved: camera rig dict verbatim vs pre-merge backup;
  font_rot_live_channels=156, keys <1319 preserved, differing=0 (only the
  last pre-1319 key's right handle re-aims, co/ipo unchanged).
- U6-ARROWS not clobbered: arrow_channels=137, arrow_static=87,
  anim_channels=1543, arrows_tip_items=28, arrows_axis_dashes=3.
- Dryrun rerun with props now landed: from PROJ
  `render-slot/cpulock --job REV-U6-SPEC-MERGE -- nice -n 15 python3 kit/dryrun_build.py unit6-build/spec --range 1-702`
  -> PASS, every layer ok incl. L4_anim/L4b_hide/L6e_facing, census assets
  objects=243 (dryrun-1-702.log). The builder-time L4/L4b/L6e failure
  (props 136 vs 243, owner U6-PROPS-LIB-2) is resolved by that job landing.
  Scoped chunk dir removed after.
- Check rerun: from PROJ `python3 work/u6-spec-merge/check_merge.py` ->
  every check PASS except `todo owners live`, solely because U6-PROPS-LIB-2
  is now done (archive below); all merge claims re-verified.

## Rotation deviation judged explicitly: 9, not old overlay 11 — correct

Old overlay (`work/kit-text-facing/spec-overlay/`, scope 1-1319) rotation
entries = 11: ID/Role cutter+houseboat (4, still facing) + Follow
cutter/houseboat, Use 0-3, Voyage (7). At full scope those 7 are classified
engraved (census rot_change 7.0-16.6 deg > 1 deg threshold) with rotation
keyed in anim (probe: all 7 own rotation_quaternion channels), while the
merged facing 9 (the 4 overlap + Common origin, Destination, House, Drum 1
engraved 02 width, Drum 1 engraved 03 length) are label-class, rot_change
0.0, with no rotation anim — the Damped Track constraint supplies rotation.
Consumer `unit6-build/compare_u6.py` judges a declared rotation entry's
GEN +Z against the camera (`rotation-not-facing-camera`, ang <= 1e-3) and
exempts rotation-vs-reference; declaring the engraved 7 would fail their
keyed screen-parallel rotation against that test, and omitting the 5 new
facing labels would leave their constraint rotation judged against the
screen-parallel reference. Rotation set == facing set exactly, spans
first_drawn..2323, kind intended. Deviation is the objectively correct
consumer set, not a shortcut. Unseen plant (in-memory): adding Follow
cutter to the rotation set breaks set equality (probe.log,
census_outside_facing_rotation=0).

## Archive

- Builder README/check stale within the hour: props-gap failure and TODO
  owner U6-PROPS-LIB-2 scheduled were true at merge; that job has since
  landed (props objects=243, dryrun PASS), so check_merge rerun fails only
  `todo owners live` on the done owner and the live TODO-FILL
  assets.json.library row names a done job. No a/b/c: dryrun passes every
  layer, no consumer reads that row as a pending marker (kit/arrow_layer.py
  TODO consumer is for arrow pending markers), nothing Hadi sees changes.
  Disposition dropped in review-archive.jsonl; next spec-touching job may
  prune the row opportunistically, not a held job.
