# U4-MESH-INTEGRITY-AUDIT (Dec 26, 2026)

Read-only census of every distinct mesh data-block in the Unit 4 dump:
vertex and face counts, zero-vertex and degenerate meshes, nonfinite
bbox and dims, and mesh data shared between objects, against the
locked Unit 3 precedent.

## Known-bad first (`known-bad.log`, PASS)

Plants through classify()+judge() together, plants 26 bad 0: clean,
flat card, shared shape and bbox-unrecorded reference shape PASS;
zero-vertex drawn and still ZERO-VERTEX; faces zero, line bbox and
point bbox DEGENERATE; NaN bbox, inf dims, bool verts, string faces,
fractional verts, negative faces, NaN users, inverted bbox, dims
disagreeing with bbox, partial bbox and empty name NONFINITE; users
above and below refs FAIL-USERS; plural, lowercase, titlecase and
curve kind UNKNOWN-TYPE near-miss named. Reference locked Unit 3
source through the same judge: source 1218 judged 1218
named_unjudged 0 difference 0, verdicts PASS 1218, zero_vertex 0
degenerate 0 fail_users 0, shared 0, bbox_unrecorded 1218 (that dump
records no mesh bbox; drawn basis none_reference).

## Unit 4 result (`run.log`, `meshes.csv`, rerun diff-empty)

- Census: source 988 judged 988 named_unjudged 0 difference 0,
  verdicts PASS 988. Data kinds MESH 1022, count_outside 0.
  counts_meshes 988 rows 988 match 1, mesh_objects 1022 refs_sum 1022.
- Integrity: verts_total 60438 faces_total 39524, verts_min 4
  verts_max 1980, faces_min 1 faces_max 522. zero_vertex 0
  degenerate 0 fail_users 0 conflicts 0. Extractor cross-check:
  extractor_agree 1022 extractor_disagree 0 (dump, geometry and SDNA
  extractors agree on mesh name, totvert and totpoly per object).
- Shared data: shared 34 shared_refs 68 refs_max 2 users_max 2,
  shared_drawn_pattern both_drawn 0 one_drawn 34 none_drawn 0. Every
  shared mesh is a Clear plate pair: the drawn object and its
  never-drawn clear-plate twin share one mesh data-block, the same
  layer-split pair the collection and compositor audits found.
- Shape: flat_one_zero_axis 119 (cards, judged PASS flagged flat),
  shape_keys 7, bbox_unrecorded 0. evaluated_differs_base 8: the
  turning leaves, dictionary leaves and Direction head, where
  modifiers or shape keys move the evaluated bbox off the base mesh.
- Drawn: drawn_any 958 never_drawn 30 never_drawn_objects 30.
- Attributes: position+sharp_face:879,
  position+material_index+sharp_face:108,
  position+sharp_face+UVMap:1.

## Decisions for U4-GEN-INPUTS

(1) GEN meshes kit-built or declared per mesh; the GEN check re-proves
zero ZERO-VERTEX, zero DEGENERATE, zero NONFINITE and zero FAIL-USERS
on the built scene, reading built-mesh vertices itself because the
dump records no per-vertex positions. (2) Shared mesh data declared:
the source pattern is one drawn object plus its clear-plate twin on
one data-block; GEN either reproduces that sharing declared or builds
separate data, never sharing by accident. (3) Flat one-axis meshes
are cards and stay flat declared; a bbox collapsed further is
degenerate and refused. (4) Shape-key meshes declared by name with
their keys; evaluated-vs-base bbox differences come only from
declared modifiers or shape keys. (5) Never-drawn meshes carry only
where declared (clear-plate twins, rigs); the rest drop by name.

## Named limits

The dumps record no edge count and no per-vertex positions, so
nonfinite vertices are judged through bbox and dims only; a single
nonfinite vertex inside a finite bbox would pass here and the GEN
check must read vertices. Shape-key content is not in the dump,
presence only. The Unit 3 reference dump records no mesh bbox, so
its flat and degenerate-by-bbox rows are unjudged there; counts,
users and sharing are the precedent read.
