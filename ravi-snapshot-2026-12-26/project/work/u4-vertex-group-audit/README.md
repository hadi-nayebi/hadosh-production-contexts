# Unit 4 vertex group audit (Dec 26, 2026)

Read-only prep. Evidence: audit.py, known-bad.log, run.log,
rerun.log (diff-empty, CSV byte-identical), vertex-groups.csv
1376 rows.

## Method

Vertex groups live on Object.vertex_groups (name, index,
lock_weight; weight in [0, 1]) and are consumed by name, e.g.
ArmatureModifier.vertex_group and BevelModifier.vertex_group
(Blender Python API VertexGroup page and general index, fetched
Dec 26 2026). GEN groups are declared by owner and name or
dropped by name; a group no consumer names is dead state.

## Census (run.log)

- source 1376 judged 1376 named_unjudged 0 difference 0.
- verdicts UNRECORDED 1173, PASS-NONE 203. groups_recorded 0:
  no extractor records vertex groups. field_synonyms
  claimed_vertex_groups 0 count_outside 0 across dump, geom,
  sdna and extras; extractor_vertex_groups_reads 0 in
  dump_build.py.
- owner_kinds MESH 1022 CURVE 49 FONT 102 EMPTY 201 CAMERA 1
  LIGHT 1, count_outside 0. Claimed owners are MESH, CURVE,
  SURFACE, LATTICE and FONT; EMPTY, CAMERA, LIGHT and ARMATURE
  are claimed non-owners.
- modifiers BEVEL 253 WEIGHTED_NORMAL 253, armature_modifiers 0,
  objects_with_modifiers 253. BevelModifier carries a
  vertex_group name the dump does not record, so a bevel limited
  by a group is invisible here.
- mesh_attr_combos 3 (position+sharp_face 913,
  position+material_index+sharp_face 108,
  position+sharp_face+UVMap 1): no group-named mesh attribute
  hides the weights.
- reference_u3_source, same judge: source 1631 judged 1631
  difference 0, UNRECORDED 1358 PASS-NONE 273, groups_recorded
  0, modifiers BEVEL 253 WEIGHTED_NORMAL 253. Locked Unit 3 has
  the same blind spot and the same modifier pair.

## Known-bad (known-bad.log)

KNOWN-BAD PASS plants 29 bad 0 through classify()+judge():
duplicate, blank and whitespace group names, NaN/inf/bool/string
weights, wmin above wmax, bool or negative n_weighted,
fractional index, lock_weight int, blank or list consumer all
NONFINITE; weight outside [0, 1] FAIL-RANGE; recorded group with
no consumer DEAD; field absent UNRECORDED on an owner and
PASS-NONE on EMPTY/CAMERA; plural, lowercase, joined and
unhashable owner kinds UNKNOWN-OWNER.

## Decisions written into U4-GEN-INPUTS

1. GEN vertex groups declared by owner and name with index,
   lock_weight and weight range, or dropped by name; the GEN
   check reads vertex_groups from the built scene and re-proves
   zero NONFINITE/FAIL-RANGE/UNKNOWN-OWNER/DEAD, because the
   dump records none of it.
2. Every modifier's vertex_group name declared or empty by
   declaration, BevelModifier included; a bevel limited by an
   undeclared group is refused by name.
3. Dead groups (no armature or modifier consumer naming them)
   dropped by name, never carried as silent state; armature
   deform declared zero unless a group and its consumer are
   both declared.

## Named limits

Group names, indices, lock_weight, per-vertex weights and every
modifier's vertex_group name are absent from every dump file and
judged on plants only; a source group, dead or consumed, is
invisible here and the GEN check must read the built scene.
Consumer spelling is judged for presence and type only, not
against a claimed modifier vocabulary. Whether any of the 1173
unrecorded owners actually carries a group in the source blend
is unmeasured by design (no Blender in this job).
