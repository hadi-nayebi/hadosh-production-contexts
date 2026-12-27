# REV-U4-VOLUME-AUDIT — verdict: right way

No must-fix. Evidence: census.py/census.log beside this file;
builder evidence work/u4-volume-audit/ (README, audit.py,
known-bad.log, run.log, rerun.log, volume.csv 1376 rows).

## Critical list covered

- Scratch-copy reruns diff-empty: audit.py copied to /tmp,
  --known-bad (48 plants bad 0 through classify()+judge()) and
  --u4 stdout byte-identical to stored logs, volume.csv
  byte-identical.
- Census re-derived independently (census.py): u4 objects 1376
  (CAMERA 1 CURVE 49 EMPTY 201 FONT 102 LIGHT 1 MESH 1022),
  count_outside 0 against the 17 claimed kinds, targets
  CURVES/LIGHT_PROBE/POINTCLOUD/VOLUME all 0, modifiers
  BEVEL 253 WEIGHTED_NORMAL 253, duplicate names 0. Reference
  Unit 3: 1631 objects, targets 0, same modifier pair.
  Presence is measured (object type recorded for every
  object), not blind; only an orphan datablock is invisible,
  named as the limit.
- Blind spot measured: extractor reads volume 3 (sequencer
  sound volume), pointcloud/lightprobe/VOLUME/POINTCLOUD/
  CURVES/LIGHT_PROBE 0, GPENCIL/GREASEPENCIL 1 each. Broader
  whole-text synonym census (volume|point_?cloud|light_?probe|
  openvdb|vdb|curves_|hair) over dump/geom/sdna/extras: no
  hits in any file.
- Vocabulary diffed against the doc myself: Blender Python API
  Volume and LightProbe pages (api/4.3, fetched Dec 26 2026) —
  sequence_mode CLIP/EXTEND/REPEAT/PING_PONG, probe type
  SPHERE/PLANE/VOLUME, frame_start [-1048574, 1048574],
  frame_duration [0, 1048574], velocity_scale [0, inf],
  clip_start [1e-06, inf], influence_distance [0, inf];
  builder sets and ranges exact, no invented names.
  Declare-by-owner+datablock+settings with built-scene
  read-back is the professional carry.
- Decisions (1)-(3) verified in U4-GEN-INPUTS task text;
  depends_on includes U4-VOLUME-AUDIT.
- Unseen plants (mine, census.log): padded mode " CLIP"
  UNKNOWN-MODE, tuple probe type UNKNOWN-PROBE, frame_start
  below doc floor FAIL-RANGE, padded filepath NONFINITE
  (fail closed).

## Archive (2 rows, lesson folded into worker_research)

1. judge() identity/dimension holes: datablock record on a
   MESH owner, blank owner, duplicate with siblings omitted,
   case-variant sibling, huge density/count and zero-count
   pointcloud PASS plants. Live datablocks_recorded 0,
   consumer declares owner+datablock+settings and GEN check
   reads the built scene; a/b/c absent.
2. Named limit omits unrecorded Volume fields frame_offset,
   velocity_grid, velocity_unit, velocity_x/y/z_grid,
   materials, packed_file and LightProbe data_display_size,
   show_* flags. Consumer declares every volume/probe
   explicitly; a/b/c absent.

Named limits accepted on builder evidence. Pre-existing
SKILL GAP lines still print (printed-dimension etc.), owned
elsewhere.
