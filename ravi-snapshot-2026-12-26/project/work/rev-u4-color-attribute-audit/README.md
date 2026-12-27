# REV-U4-COLOR-ATTRIBUTE-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: `census.py` /
`census.log` beside this file, builder evidence
`work/u4-color-attribute-audit/`.

## Critical list covered

- Scratch-copy re-runs diff-empty: known-bad log, run log and
  color-attributes.csv byte-identical (41 plants bad 0 through
  classify()+judge()).
- Census re-derived independently: u4 objects 1376 (MESH 1022
  CURVE 49 FONT 102 EMPTY 201 CAMERA 1 LIGHT 1), count_outside 0,
  UNRECORDED 1022 PASS-NONE 354 difference 0; attr names exactly
  position 1022, sharp_face 1022, material_index 108, UVMap 1.
  Reference Unit 3: 1631, UNRECORDED 1218 PASS-NONE 413, same
  attr names, count_outside 0.
- Blind spot measured, not stubbed: whole-text synonym census
  over dump/geom/sdna/extras 0 hits for every colour-attribute
  spelling and consumer node name; extractor reads
  color_attributes/active_color/render_color 0 times, attrs is
  names-only with dot-prefixed dropped (dump_build.py line 99).
- Consumers: materials 224, ShaderNodeAttribute 0,
  ShaderNodeVertexColor 0, GeometryNodeInputNamedAttribute 0,
  node_groups 0, materials with attributes key 0; object colour
  white on all 1376 (separate channel). Nothing dead, no consumer
  lacks its attribute.
- Decisions (1)–(3) verified in `U4-GEN-INPUTS`; depends_on
  includes the audit.
- Method research: Blender Python API Attribute page plus
  Attribute Type/Domain Items pages (fetched Dec 26 2026) —
  color_attributes on Mesh/Curves/PointCloud (also GreasePencil
  drawings), FLOAT_COLOR/BYTE_COLOR on POINT/CORNER, dot-prefixed
  names hidden/internal; declare-by-owner+name with built-scene
  read-back is the professional carry. Google eng-practices
  review looking-for for judging tests by whether they would fail.

## Archive

2 rows, `archive_report.py --check` rc 0, lesson folded into
worker_research same hour — (1) claimed type/domain sets omit doc
INT16_2D/FLOAT4X4 and LAYER (UNKNOWN-TYPE/UNKNOWN-DOMAIN, fail
closed; no invented names, live recorded 0); (2) judge() identity
/dimension holes — attribute on EMPTY, dot-prefixed name,
siblings omitted, huge/zero n_elements, negative FLOAT_COLOR
stats, nonsense consumer, render-without-active PASS plants
(live recorded 0, consumer declares owner+name+domain+type+
active/render+range and GEN check reads built scene). Named
limits accepted on builder evidence. Pre-existing SKILL GAP lines
still print (printed-dimension etc.), owned elsewhere.
