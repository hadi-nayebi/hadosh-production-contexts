# U4-CAMERA-DATA-AUDIT (Dec 26, 2026)

Read-only census of every camera data record in
`unit4-build/dump/dump-v3.json`, judged against the locked Unit 3
source dump (`unit3-build/dump/dump-v9.json`) through the same judge.
Evidence: `audit.py`, `cameras.csv` (csv_rows 1), `known-bad.log`,
`run.log`, `rerun.log` (re-run diff-empty, CSV byte-identical).

## Known-bad first

KNOWN-BAD PASS plants 45 bad 0, through classify()+judge() together:
NaN/inf/bool/string lens NONFINITE, zero and negative lens FAIL-RANGE,
NaN sensor NONFINITE, zero sensor FAIL-RANGE, clip equal, reversed,
start zero and start negative FAIL-RANGE, NaN/short/string clip
NONFINITE, NaN/string shift NONFINITE, lowercase/plural/joined/
unknown/unhashable type UNKNOWN-TYPE, lowercase kind UNKNOWN-TYPE,
dof int NONFINITE, users zero FAIL-RANGE, fractional/bool/string
users NONFINITE, users mismatch FAIL-USERS, blank name NONFINITE,
linked lib LINKED, unknown and joined anim path UNKNOWN-TYPE,
vmin above vmax, NaN vmax, zero/bool nkeys and inverted span
NONFINITE, span outside the frame range FAIL-RANGE. Clean, ORTHO,
nonzero shift, dof on and animated dof PASS. Reference locked Unit 3
source through the same judge: reference_u3_source cameras 1
verdicts PASS 1, lens 35.0, sensor 36.0, type PERSP, dof False,
clip [0.10000000149011612, 1000.0], shift [0.0, 0.0], users 1,
animated_paths empty, frames [1, 4084].

## Census

objects_source 1376, data_kinds MESH 1022, EMPTY 201, FONT 102,
CURVE 49, CAMERA 1, LIGHT 1. census source 1 judged 1
named_unjudged 0 difference 0, verdicts PASS 1. scene_camera and
counts_cameras 1 agree with the one CAMERA record; frames [1, 1962].
synonym_names_outside_camera 11, all named near-miss props (photo,
flash, shutter, viewfinder), none a second camera. types_live
PERSP 1, count_outside 0 against the claimed PERSP/ORTHO/PANO set.

The one camera: object Camera | Wide → Tray, data Perspective 35 mm,
lens 35.0, sensor 36.0, type PERSP, clip [0.10000000149011612,
1000.0], shift [0.0, 0.0], users 1, refs 1, lib local,
shift_nonzero 0, extra_keys empty, missing_keys empty. It matches
the locked Unit 3 record field for field except divergences_vs_u3
anim_paths and dof: dof True with dof_on 1, animated_paths
dof.aperture_fstop and dof.focus_distance, each nkeys 5, span
[1, 1893], interp BEZIER; aperture vmin 0.6399999856948853, vmax
64.0, v_first 64.0, v_last 64.0; focus vmin 4.0, vmax
6.099999904632568, v_first 5.489999771118164, v_last 4.0. That is
the depth-of-field divergence the render-settings audit already
named; this audit adds that every other camera field is identical
to the locked unit, clip planes included.

## Recorded and absent fields

recorded_fields 11: kind, name, lib, users, anim, lens, sensor,
type, dof, clip, shift (extractor CAMERA branch in
unit1-inventory/inv_method/dump_build.py: lens, sensor_width, type,
dof.use_dof, clip_start/clip_end as the clip pair, shift_x/shift_y
as the shift pair). absent_fields 14, absent from the dump
entirely: sensor_fit, sensor_height, ortho_scale,
passepartout_alpha, show_passepartout, show_limits, show_mist,
display_size, dof.focus_object, dof.aperture_blades,
dof.aperture_rotation, dof.aperture_ratio, and the static
dof.focus_distance and dof.aperture_fstop values (only fcurve
ranges are recorded). No other dump file records camera fields:
extras, geom, sdna and deps carry no lens, clip or sensor keys.

## Decisions written into U4-GEN-INPUTS

(1) GEN declares every camera data field explicitly, recorded and
absent alike, clip planes included, and the GEN check reads them
back from the built scene, re-proving zero NONFINITE/UNKNOWN-TYPE/
FAIL-RANGE/FAIL-USERS/LINKED; the dump proves only the recorded
fields, so absent fields are never assumed at Blender defaults.
(2) The one camera carries declared at lens 35.0, sensor 36.0,
PERSP, clip and shift as measured, matching locked Unit 3; any
divergence from the locked units is declared by name before spec
fill. (3) dof and its two animated paths are the one divergence:
GEN dof off with no aperture/focus animation unless Hadi keeps the
focus pull, which is his call already recorded; a kept pull
declares both paths with ranges. (4) Exactly one camera data-block,
local, users equal to referencing objects; a second camera or a
linked camera data-block is declared or refused.

## Named limits

Absent fields are judged on plants only where the record shape
carries them; sensor_fit, passepartout and the static dof values
cannot be read from any dump, so a non-default source value there
is invisible here and the GEN check must read the built scene.
Anim judging covers path vocabulary, key count, value range and
span; keyframe values between vmin and vmax and interpolation
shape are the animation-channel audit's read. Divergence is against
the Unit 3 source record, the locked precedent the dump holds.
