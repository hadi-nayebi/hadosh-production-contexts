# REV-U4-PARTICLE-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: `census.py` /
`census.log` beside this file, builder evidence
`work/u4-particle-audit/`.

## Critical list covered

- Scratch-copy re-runs diff-empty: known-bad and run logs
  byte-identical, particles.csv byte-identical (39 plants
  through classify()+judge()).
- Census re-derived independently: u4 objects 1376 (MESH 1022
  CURVE 49 FONT 102 EMPTY 201 CAMERA 1 LIGHT 1),
  count_outside 0 against all sixteen claimed object types;
  objects_with_particle_systems_key 0; modifiers BEVEL 253
  WEIGHTED_NORMAL 253, particle_system_modifiers 0. Reference
  Unit 3: objects 1631, same modifier pair,
  particle_system_modifiers 0, key absent on all.
- Blind spot measured, not stubbed: extractor dump_build.py
  reads particle_systems 0 times (particle 0); my broader
  synonym census (particle|emitter|psys|hair|point_cache|
  physics) across dump/geom/sdna/extras: broad_synonym_keys
  {} count_outside 0.
- Vocabulary diffed against the doc myself (Blender Python API
  ParticleSettings page, fetched Dec 26 2026): type enum
  EMITTER/HAIR, physics_type NO/NEWTON/KEYED/BOIDS/FLUID,
  render_type NONE/HALO/LINE/PATH/OBJECT/COLLECTION, count int
  [0, inf], lifetime float [1, 1.04857e+06] — builder sets and
  floors match exactly.
- Decisions (1)-(3) verified in U4-GEN-INPUTS task text;
  depends_on includes the audit.
- Unseen plants (mine): padded settings NONFINITE, system
  list shape NONFINITE, padded physics UNKNOWN-PHYSICS, tuple
  settings_type UNKNOWN-TYPE; start equals end and lifetime
  exactly at floor PASS (doc boundaries).
- Method cited: Blender Python API ParticleSettings page;
  declare-by-owner+name+settings with built-scene read-back
  and the modifier presence channel is the professional carry.

## Archive

2 rows appended, lesson folded into worker_research same hour:
(1) judge() PASSes huge count (10^12), blank owner, duplicate
with siblings omitted and case-variant sibling name (live
systems_recorded 0, consumer declares by owner+name, GEN check
reads built scene); (2) field-synonym pattern omits hair /
point_cache / physics spellings the README names (my broader
census count_outside 0, extractor field shape authoritative).
Named limits accepted on builder evidence.
