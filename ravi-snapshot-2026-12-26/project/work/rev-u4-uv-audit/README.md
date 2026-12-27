# REV-U4-UV-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: `census.py` /
`census.log` beside this file, builder evidence
`work/u4-uv-audit/`.

## Critical list covered

- Scratch reruns diff-empty: builder `audit.py` copied to
  /tmp/rev-uv, `--known-bad` and `--u4` stdout byte-identical
  to stored known-bad.log / run.log (32 plants bad 0 through
  classify()+judge()), uv-layers.csv byte-identical.
- Census re-derived independently from the dumps: u4 objects
  1376 (MESH 1022 CURVE 49 FONT 102 EMPTY 201 CAMERA 1 LIGHT 1,
  count_outside 0), source 1376 judged 1376 named_unjudged 0
  difference 0, verdicts UNRECORDED 1021 RECORDED-ATTR 1
  PASS-NONE 354. Attr names whole census: position 1022,
  sharp_face 1022, material_index 108, UVMap 1 — the only UV
  trace. Tex-image materials exactly [B040 | Photograph], sole
  uv-or-consumer owner Photo | Full frame (MESH, UVMap).
  Reference Unit 3: objects 1631, UNRECORDED 1217
  RECORDED-ATTR 1 PASS-NONE 413, same photo surface, consumer
  B033 | Photograph.
- Blind spot measured, not stubbed: extractor dump_build.py
  reads uv_layers 0 times (grep); broader whole-text synonym
  census over dump/geom/sdna/extras hits only texcoord 11
  (ShaderNodeTexCoord node-type strings) and uvmap 1 (the
  attribute name) — no uv_layers/active_render/active_clone
  key or value anywhere.
- Decisions (1)–(3) verified in `U4-GEN-INPUTS` task text;
  depends_on includes U4-UV-AUDIT.
- Unseen plants (mine, through classify()+judge()): VOLUME /
  CURVES / POINTCLOUD owner absent UNKNOWN-OWNER (fail closed).
- Method cited: Blender Python API MeshUVLoopLayer page
  (https://docs.blender.org/api/current/bpy.types.MeshUVLoopLayer.html,
  fetched Dec 26 2026) — name, active, active_clone,
  active_render booleans, uv per face corner; declare by
  owner+layer name with built-scene read-back is the
  professional carry. Google eng-practices review looking-for
  for judging tests by whether they would fail.

## Archive

2 rows appended, `archive_report.py --check` rc 0, lesson folded
into worker_research same hour — (1) claimed owner/non-owner
sets omit VOLUME/CURVES/POINTCLOUD (UNKNOWN-OWNER, fail closed;
live count_outside 0) and the consumer census counts only
ShaderNodeTexImage while 11 materials carry ShaderNodeTexCoord
whose UV output could sample a layer (wiring unrecorded;
consumer declares zero-or-each layer per mesh); (2) judge()
identity/dimension holes: padded layer name, huge coords,
huge/zero n_loops, nonsense consumer, layer on EMPTY,
siblings omitted, active_clone unjudged all PASS, attr-only
blank consumer DEAD not NONFINITE (live layers recorded 1
attribute name, consumer declares name+flags+range, GEN check
reads built scene). Pre-existing SKILL GAP lines still print
(printed-dimension x19 etc.), owned elsewhere. Named limits
accepted on builder evidence.
