# Unit 4 physics state audit (Dec 26, 2026)

Read-only census of physics state recorded in the Unit 4 dump
(`unit4-build/dump/dump-v3.json`, synonym census across dump,
geom, sdna and extras), locked Unit 3 source through the same
judge. Evidence: `audit.py`, `known-bad.log`, `run.log`,
`rerun.log` (rerun diff-empty, CSV byte-identical),
`physics.csv` 1376 rows.

Method: Blender API RigidBodyObject page (docs.blender.org,
fetched Dec 26, 2026) — `Object.rigid_body` type enum
ACTIVE/PASSIVE, mass float with a doc floor, enabled boolean;
`Scene.rigid_body_world` holds world settings. Cloth, soft
body, fluid, collision and dynamic paint live as modifiers, so
the recorded modifier census is a second channel for their
presence. GEN physics state is declared by owner and kind, or
zero by declaration, never carried silently
(section_zero_standards, one production method film-wide).

## Census

- source 1376 judged 1376 named_unjudged 0 difference 0;
  verdicts UNRECORDED 1376; bodies_recorded 0.
- field_synonyms claimed_rigid_body 0
  claimed_rigid_body_world 0 count_outside 0: no rigid, cloth,
  soft, fluid, collision, physics, force_field, dynamic_paint,
  ocean, smoke or bake key anywhere in dump/geom/sdna/extras,
  and the extractor reads none of those names (every
  extractor_*_reads 0 in run.log). All sixteen Blender object
  types claimed, count_outside 0, so no type reads clean by
  omission.
- Modifier channel: BEVEL 253 WEIGHTED_NORMAL 253,
  physics_modifiers 0, objects_with_modifiers 253 — no recorded
  stack carries cloth, soft body, fluid, collision or dynamic
  paint. Rigid bodies and force fields leave no modifier, so
  their presence is unmeasured, not proven zero.
- Scene channel: scene_keys 22, no rigid_body_world or gravity
  key recorded.
- Reference Unit 3 source, same judge: source 1631 judged 1631
  named_unjudged 0 difference 0, UNRECORDED 1631,
  bodies_recorded 0, same modifier pair, physics_modifiers 0,
  scene_keys 20. Same blind spot.

## Known-bad first

KNOWN-BAD PASS plants 32 bad 0 through classify()+judge()
together: duplicate/blank/whitespace/padded owner record,
non-dict body, NaN/inf/bool/string/None mass, non-boolean
enabled NONFINITE; mass below the doc floor, zero and negative
FAIL-RANGE; lowercase/plural/joined/list/None type
UNKNOWN-TYPE; plural/lowercase/joined/unhashable owner kind
UNKNOWN-OWNER; field absent UNRECORDED on MESH, EMPTY and
CAMERA; clean ACTIVE and PASSIVE bodies PASS.

## Decisions for U4-GEN-INPUTS

(1) GEN rigid bodies declared by owner with type, mass and
enabled, or zero by declaration; GEN check reads rigid_body
from the built scene re-proving zero NONFINITE, UNKNOWN-TYPE,
FAIL-RANGE and UNKNOWN-OWNER (dump records none).
(2) rigid_body_world declared with its settings or absent by
declaration, and scene gravity declared explicitly; a declared
body with no declared world, or a world with no declared body,
refused by name.
(3) Physics modifiers declared by owner and kind with their
settings, or zero by declaration; the modifier channel is a
presence proof — a physics modifier with no declared physics
state refused by name. Force fields declared by owner with
type and strength, or zero by declaration.

## Named limits

Rigid-body collision_shape, friction, restitution, damping,
margin, kinematic and deactivation fields, rigid_body_world
settings, rigid-body constraints, force-field type and
strength, cloth/soft/fluid/collision/dynamic-paint settings
and point caches are absent from every dump file, judged on
plants only or named unjudged here; no vocabulary is claimed
for them. Whether any owner actually carries a rigid body or
force field in the source blend is unmeasured by design (no
Blender). The GEN check must read physics state from the built
scene.
