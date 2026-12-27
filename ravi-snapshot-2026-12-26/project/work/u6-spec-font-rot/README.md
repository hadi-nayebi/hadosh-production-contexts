# U6-SPEC-FONT-ROT evidence

Fault: unit6-build/gen/CRUDE-C1-FAULTS.md fault 3. Census from PROJ `python3 work/u6-spec-font-rot/census.py`
(log census.log): FONT drawn GEN 1-1319 = 42, engraved 31 (rot_change_deg min 10.4483),
label 11 (max 0.0). Classification in extract_spec_u6.py is by measured rotation change
relative to camera over drawn frames, threshold 1.0 deg in the empty measured gap.

Extract rerun to temp spec (extract-1319.log, diff.log): added 124 channels, owners 31,
all rotation_quaternion, removed 0, changed 0, layout IDENTICAL. Live merge (merge.log):
124 rows into unit6-build/spec/anim.json only, plus refused/MF10/assets text and one
TODO-FILL row; camera.json hash unchanged (cam-rig fill preserved, not overwritten).
Facing declaration: unit6-build/spec-pending/u6-facing.json (11 labels, Damped Track
TRACK_Z rotation only), kit route owner KIT-TEXT-FACING. No kit facing route exists yet
(grep kit/build_unit.py kit/asset_place.py: no DAMPED_TRACK/facing consumption).

Check from PROJ `python3 work/u6-spec-font-rot/check_font_rot.py` (check.log): PASS,
engraved rotation channels 124, keys 1011, worst drawn-frame rotation error deg 0.005991.
Plants drop-engraved / label-keyed / facing-missing each FAIL by name (plant-*.log).
Dry run from PROJ `python3 kit/dryrun_build.py unit6-build/spec --range 1-702`
(dryrun-1-702.log): PASS, L4_anim ok.

Limit: classification is measured inside the extract scope; FONT first drawn after
GEN 1319 (later chunks) classify when that scope is extracted. A label whose facing
rotation is baked in a later scope still classifies label because rotation is measured
relative to the camera. Owner of the later-scope census: U6-SPEC-FILL-C2.
