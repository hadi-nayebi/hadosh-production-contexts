# REV-U4-MESH-INTEGRITY-AUDIT (Dec 26, 2026)

Verdict: right way, no must-fix. Evidence beside this file:
census.py/census.log, known-bad-rerun.log, run-rerun.log.

Critical list covered:
- Known-bad and live re-runs from a scratch copy diff-empty,
  meshes.csv byte-identical: zero-vertex ZERO-VERTEX, faces-zero/
  line/point DEGENERATE, NaN bbox/inf dims/bool/string/fractional/
  negative/inverted/dims-disagree/partial/empty-name NONFINITE,
  users mismatch FAIL-USERS, plural/lowercase/titlecase/curve kind
  UNKNOWN-TYPE, flat card and shared shape PASS — all through
  classify()+judge(). Reference Unit 3 source 1218 judged 1218
  PASS 1218, shared 0, bbox_unrecorded 1218 named.
- Census re-derived independently (census.log): kinds MESH 1022
  EMPTY 201 FONT 102 CURVE 49 CAMERA 1 LIGHT 1, count_outside 0;
  csv_rows 988 PASS 988, shared 34, flat 119, shape_keys 7,
  never_drawn 30, drawn_gt_refs 0, verts_lt_3 0; mesh_objects 1022
  distinct 988 counts_meshes 988, missing_drawn 0 (every mesh
  object in the drawn inventory). Shared geom base/attrs/shape-key
  disagreement 0 across the 34 pairs, so first-object bbox/attrs
  in load_records hides nothing live. Geom extractor records no
  totpoly (keys base/evaluated/mesh/shape_keys/totvert), so the
  extractor_agree 1022 read is name+totvert from geom and
  name+totvert+totpoly from SDNA, as the code does.
- Decisions (1)-(5) verified in U4-GEN-INPUTS task text; its
  depends_on includes the audit.
- Unseen-spelling census: dump data kinds outside claimed KINDS
  count_outside 0. Reviewer plants the builder did not contain:
  trailing-space MESH, joined MESH_DATA and hyphen MESH-DATA all
  UNKNOWN-TYPE; list/dict kind UNKNOWN-TYPE (isinstance guard, no
  raise).

Archive (2 rows, lesson folded into worker_research same hour):
(1) printed dimensions never judged: attrs and shape_keys flags,
drawn_refs>refs, verts 2 with faces 10, whitespace name and
users 0/refs 0 all PASS (live attrs exactly 3 combos,
drawn_gt_refs 0, verts_lt_3 0, consumer declares shared/flat/
shape-key by name). (2) bbox-None PASS is unscoped: the
reference-only unrecorded shape passes any mesh, not only the
reference dump (live U4 bbox_unrecorded 0, consumer GEN check
reads built-mesh vertices). Named limits accepted on builder
evidence (no edge count/per-vertex positions in dump, shape-key
content presence only, Unit 3 reference bbox unrecorded). SKILL
GAP line "audit judge: printed dimension never judged" now x9,
owned elsewhere.
