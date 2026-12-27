# REV-U4-CAMERA-DATA-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: census.py/census.log
beside this file; builder evidence work/u4-camera-data-audit/.

## Critical list covered

- Known-bad and live re-runs from a scratch copy diff-empty,
  cameras.csv byte-identical: 45 plants through classify()+judge()
  (NaN/inf/bool/string lens, zero/negative lens and sensor,
  clip equal/reversed/zero/negative start, unknown type and anim
  path, dof int, users shapes, linked lib, anim span shapes).
  Reference locked Unit 3 source cameras 1 PASS 1, lens 35.0,
  sensor 36.0, PERSP, dof False, clip [0.1, 1000.0], shift [0, 0].
- Extractor verified in source
  (unit1-inventory/inv_method/dump_build.py CAMERA branch): records
  carry lens, sensor_width, type, dof.use_dof, clip pair, shift pair
  beside kind/name/lib/users/anim, so the 14 absent fields are
  measured absent, not stubbed. Reviewer token grep over every
  unit4-build/dump/*.json: sensor_fit, sensor_height, ortho_scale,
  passepartout, show_limits, show_mist, display_size, focus_object,
  aperture_blades/rotation/ratio, lens_unit, panorama, fisheye,
  stereo all 0 hits.
- Census re-derived independently (census.log): objects 1376,
  data_kinds MESH 1022 EMPTY 201 FONT 102 CURVE 49 CAMERA 1 LIGHT 1;
  cameras 1 = scene_camera = counts_cameras 1, refs 1, record keys
  exactly the 11 recorded fields; divergent fields vs Unit 3 exactly
  anim and dof (dof.aperture_fstop/dof.focus_distance, nkeys 5,
  span [1, 1893]); types_live PERSP 1 count_outside 0 against
  PERSP/ORTHO/PANO; anim_paths_live count_outside 0; synonym names
  outside CAMERA 11 named props, wider optic/focal/dolly/tripod
  probe 0. Census source 1 judged 1 named_unjudged 0 difference 0.
- Decisions (1)–(4) verified in U4-GEN-INPUTS task text; its
  depends_on includes the audit. DOF keep/drop stays Hadi's recorded
  call; every other camera field identical to the locked unit.
- Unseen plants the builder did not contain (census.log):
  trailing-space/titlecase type and trailing-space kind
  UNKNOWN-TYPE; anim paths dof.use_dof, sensor_fit and a list path
  UNKNOWN-TYPE; float span NONFINITE; lib None LINKED.
- Method research: Blender Python API Camera page
  (https://docs.blender.org/api/3.6/bpy.types.Camera.html) —
  clip_start/clip_end defaults 0.1/1000.0, sensor_fit
  AUTO/HORIZONTAL/VERTICAL, dof settings block; the audit's field
  list and absent-field naming match the API surface, and GEN
  declaring every field instead of assuming defaults is the
  professional carry.

## Archive (3 rows, lesson folded into worker_research same hour)

1. Printed dimensions unbounded: lens/clip_end/shift 1e9-scale PASS,
   anim v_first outside [vmin, vmax], unknown interp and idx 3 PASS
   (live lens 35.0, clip [0.1, 1000.0], shift [0, 0], v_first inside
   range, interp BEZIER, idx 0; consumer declares measured values,
   interp shape is the channel audit's read).
2. Missing anim key and extra keys (sensor_fit) PASS in judge()
   (live keysets exactly the 11 recorded fields, extra/missing
   printed empty; GEN check must refuse missing/extra keys).
3. Unrecorded Camera fields unnamed in the limit: lens_unit, angle,
   panorama/fisheye, stereo and cycles camera settings are absent
   from every dump file and unnamed (consumer decision 1, every
   field declared explicitly, covers the carry).

Named limits accepted on builder evidence (absent fields judged on
plants only, GEN check reads built scene; anim judging is path
vocabulary/count/range/span, keyframe shape is the channel audit's
read; divergence against the Unit 3 source record).
