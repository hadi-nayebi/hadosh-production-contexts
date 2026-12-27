# REV-U4-PHYSICS-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: `census.py` +
`census.log` beside this file; scratch-copy reruns of builder
`audit.py` diff-empty (known-bad log, run log and physics.csv
byte-identical; 32 plants bad 0 through classify()+judge()).

## Critical list covered

- Census re-derived independently: u4 objects 1376 (MESH 1022
  CURVE 49 FONT 102 EMPTY 201 CAMERA 1 LIGHT 1), count_outside 0
  against all sixteen claimed object types; rigid_body key on 0
  objects, field key 0, blank/dup names 0; source 1376 judged
  1376 named_unjudged 0 difference 0, UNRECORDED 1376,
  bodies_recorded 0. Reference Unit 3: 1631, UNRECORDED 1631,
  same modifier pair.
- Blind spot measured, not stubbed: extractor reads rigid_body,
  force_field, field, gravity, point_cache 0 times each; my
  broader synonym census (force-field type names, point cache,
  sim spellings) over dump/geom/sdna/extras hits only Window*
  object names and a gravity_per_frame key — no physics field.
- Modifier channel: BEVEL 253 + WEIGHTED_NORMAL 253; broad
  physics-modifier set (incl. OCEAN/PARTICLE_SYSTEM/MESH_CACHE/
  SURFACE_DEFORM) still 0, so cloth/soft/fluid/collision/
  dynamic-paint presence is measured zero; rigid bodies and
  force fields honestly unmeasured, not proven zero. Scene
  rigid_body_world and gravity recorded 0.
- Vocabulary diffed against the doc myself: Blender Python API
  RigidBodyObject page (fetched Dec 26, 2026) — mass float in
  [0.001, inf] (builder floor exact), enabled boolean, type enum
  ACTIVE/PASSIVE; declare-by-owner+kind with built-scene
  read-back is the professional carry.
- Decisions (1)–(3) verified in `U4-GEN-INPUTS`; depends_on
  includes the audit.
- Unseen plants: padded/case-variant/tuple type UNKNOWN-TYPE;
  mass just below floor FAIL-RANGE; missing mass/enabled and
  string enabled NONFINITE; GREASEPENCIL kind UNKNOWN-OWNER
  (fail closed).

## Archive (2 rows, lesson folded into worker_research)

1. judge() PASSes huge mass, body on CAMERA/LIGHT, extra body
   keys (nonsense collision_shape, negative friction), blank
   owner with absent field, duplicate with siblings omitted,
   case-variant sibling (live bodies_recorded 0, names clean;
   consumer declares owner+type+mass+enabled, GEN check reads
   built scene).
2. PHYSICS_MODIFIERS omits OCEAN/PARTICLE_SYSTEM/MESH_CACHE/
   SURFACE_DEFORM and the named limit omits collision_
   collections, mesh_source, use_deform/use_margin/
   use_start_deactivated (live modifiers BEVEL/WEIGHTED_NORMAL
   only, broad census 0; consumer declares by owner+kind).

Pre-existing SKILL GAP lines still print (printed-dimension
x22 etc.), owned elsewhere. Named limits accepted on builder
evidence.
