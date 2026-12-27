# REV-U4-ARMATURE-LATTICE-AUDIT (Dec 26, 2026)

Verdict: **shortcut** — one must-fix. Evidence: census.py/census.log
beside this file; scratch reruns in scratch/.

## Critical list covered

- Scratch-copy reruns diff-empty: known-bad log (52 plants bad 0
  through classify()+judge()), run log and armature-lattice.csv
  byte-identical.
- Census re-derived independently: u4 objects 1376 (CAMERA 1 CURVE
  49 EMPTY 201 FONT 102 LIGHT 1 MESH 1022), count_outside 0
  against the sixteen claimed object types, armature/lattice/meta
  objects 0, modifiers BEVEL 253 + WEIGHTED_NORMAL 253, parents
  OBJECT 1376, duplicate names 0; source 1376 judged 1376
  named_unjudged 0 difference 0, PASS-NONE 1376. Reference Unit 3:
  1631 objects, families 0, same modifier pair, parents OBJECT
  1631. Presence is measured (object type recorded for every
  object), not blind; only an orphan datablock is invisible, named
  as the limit.
- Blind spot measured: extractor reads armature/bone/lattice/
  metaball/ARMATURE/LATTICE/META 0 times each; my broader
  whole-text synonym census (armature|bone|lattice|metaball|
  meta_?ball|metaelem|rig|skinning) over dump/geom/sdna/extras
  hits only "rig" 284 (object names) — no family field anywhere.
  Modifier and parent channels agree: armature/lattice modifiers
  0, bone_parents 0.
- Vocabulary diffed against the docs myself: Blender Python API
  Armature page (api/4.3, fetched Dec 26 2026) pose_position
  POSE/REST exact; Lattice page interpolation_type_u/v/w
  KEY_LINEAR/KEY_CARDINAL/KEY_CATMULL_ROM/KEY_BSPLINE exact,
  points_u/v/w int [1, 64]; MetaElement page radius [0, inf],
  stiffness [0, 10]. Declare-by-owner+datablock+member with
  built-scene read-back is the professional carry.
- Decisions (1)-(3) verified in U4-GEN-INPUTS; depends_on
  includes the audit.
- Unseen plants: padded pose UNKNOWN-POSE, tuple interpolation
  UNKNOWN-INTERP, padded element type UNKNOWN-TYPE, datablock on
  EMPTY NONFINITE (fail closed).

## MUST-FIX (c — feeds the GEN check vocabulary)

The claimed element-type set includes TUBE, which is not a
Blender 4.3 Metaelem type: the api/4.3 Metaelem Type Items page
(fetched Dec 26 2026) lists exactly BALL, CAPSULE, PLANE,
ELLIPSOID, CUBE. My plant: element_type TUBE verdicts PASS. The
README states the six-name set as the cited API fact, and the
consumer GEN check inherits it, so a spec declaring a TUBE
element passes the pre-Blender judge and Blender assignment
raises mid-session — the admission-discovery class. Redo scope
exactly: ELEMENT_TYPES = the five doc names, a TUBE
UNKNOWN-TYPE known-bad plant, README/docstring wording
corrected; census, channels and decisions already proven — do
not redo those.

## Archive

2 rows appended, lesson folded into worker_research same hour —
(1) judge() identity/dimension holes: points 65 above doc max,
huge stiffness/length, blank owner, duplicate with siblings
omitted and case-variant sibling PASS plants (live datablocks
recorded 0, consumer declares owner+datablock+member, GEN check
reads built scene); points 1 is doc-legal but FAIL-RANGE
(stricter than doc, named). (2) named limit omits unrecorded
Armature display_type/collections/show_*/use_mirror_x, Lattice
use_outside/vertex_group, MetaElement hide/select/size_x/y/z/
use_scale_stiffness (consumer declares every member explicitly).
Pre-existing SKILL GAP lines still print, owned elsewhere.
