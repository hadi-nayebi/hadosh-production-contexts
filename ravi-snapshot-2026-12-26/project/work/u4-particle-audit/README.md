# Unit 4 particle system audit (Dec 26, 2026)

Read-only prep. Evidence: audit.py, known-bad.log, run.log,
rerun.log (diff-empty, CSV byte-identical), particles.csv
1376 rows.

## Method

A particle system lives on Object.particle_systems and carries
a name, a seed and a settings datablock that is never None and
is reusable by multiple systems; settings carry type EMITTER or
HAIR, count, frame_start, frame_end, lifetime, physics_type and
render_type (Blender Python API ParticleSystem and
ParticleSettings pages, fetched Dec 26, 2026). GEN systems are
declared by owner, name and settings, or zero by declaration,
never carried silently. Adding a system puts a particle-system
modifier in the owner's stack, so the recorded modifier census
is a second channel for presence beside the blind field.

## Census (run.log)

- source 1376 judged 1376 named_unjudged 0 difference 0.
- verdicts UNRECORDED 1376. systems_recorded 0: no extractor
  records particle systems or a particle-settings datablock
  family. field_synonyms claimed_particle_systems 0
  count_outside 0 across dump, geom, sdna and extras;
  extractor_particle_systems_reads 0 in dump_build.py;
  top_level_keys 16 and counts_keys 13, neither naming a
  particle family.
- owner_kinds MESH 1022 CURVE 49 FONT 102 EMPTY 201 CAMERA 1
  LIGHT 1, count_outside 0. All sixteen Blender object types
  are claimed, so no type reads clean by omission and every
  absent field verdicts UNRECORDED by name.
- modifiers BEVEL 253 WEIGHTED_NORMAL 253,
  particle_system_modifiers 0, objects_with_modifiers 253.
  The recorded stack channel carries no system, so presence is
  measured zero there even though the systems field is blind.
- reference_u3_source, same judge: source 1631 judged 1631
  difference 0, UNRECORDED 1631, systems_recorded 0, modifiers
  BEVEL 253 WEIGHTED_NORMAL 253, particle_system_modifiers 0.
  Locked Unit 3 has the same blind field and the same zero
  modifier channel.

## Known-bad (known-bad.log)

KNOWN-BAD PASS plants 39 bad 0 through classify()+judge():
duplicate, blank, whitespace and padded system names, blank,
None and list settings, NaN, inf, bool, fractional, negative
and string count, bool and negative seed, NaN frame_start, inf
lifetime and string frame_end all NONFINITE; lowercase, plural,
joined and list settings type UNKNOWN-TYPE; lowercase and
unknown physics UNKNOWN-PHYSICS; lowercase and unknown render
UNKNOWN-RENDER; start after end and lifetime below its floor
FAIL-RANGE; field absent UNRECORDED on MESH, EMPTY and CAMERA;
plural, lowercase, joined and unhashable owner kinds
UNKNOWN-OWNER.

## Decisions written into U4-GEN-INPUTS

1. GEN particle systems declared by owner and name with their
   settings datablock named, or zero by declaration; the GEN
   check reads particle_systems and settings from the built
   scene and re-proves zero NONFINITE, UNKNOWN-TYPE,
   UNKNOWN-PHYSICS, UNKNOWN-RENDER, FAIL-RANGE and
   UNKNOWN-OWNER, because the dump records none of it.
2. Settings declared with type, count, seed, frame_start,
   frame_end, lifetime, physics_type and render_type, or the
   settings datablock dropped by name; a settings block shared
   by several systems is declared once and named by each
   system that uses it.
3. The modifier channel stays a presence proof: a
   particle-system modifier in a built stack with no declared
   system, or a declared system with no modifier, is refused
   by name.

## Named limits

System names, settings names and every settings value are
absent from every dump file and judged on plants only; whether
any of the 1376 unrecorded owners carries a system in the
source blend is measured only through the modifier channel,
which reads zero, and the GEN check must still read the built
scene. Count magnitude beyond type and sign, child systems,
point caches, vertex-group density controls and instance
object or collection references are unjudged here and belong to
the declaration when a system is ever declared.
