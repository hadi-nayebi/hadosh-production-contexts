# REV-U4-VERTEX-GROUP-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: `census.py` /
`census.log` beside this file; builder evidence
`work/u4-vertex-group-audit/`.

## Critical list covered

- Scratch reruns diff-empty: known-bad log, run log and
  vertex-groups.csv byte-identical from a copied audit.py
  (29 plants bad 0 through classify()+judge()).
- Census re-derived independently from the dumps: u4 objects
  1376 (MESH 1022 CURVE 49 FONT 102 EMPTY 201 CAMERA 1 LIGHT 1),
  unrecorded 1173, pass_none 203, count_outside 0, sum 1376.
  Reference Unit 3: objects 1631, unrecorded 1358, pass_none
  273, count_outside 0. Same modifier pair both units:
  BEVEL 253 WEIGHTED_NORMAL 253, every modifier record
  [type, name, null, null] — node_group/object slots only, no
  vertex_group name recorded anywhere.
- Blind spot measured, not stubbed: extractor dump_build.py
  reads vertex_groups 0 times (modifier line records type,
  name, node_group, object only); broad key census
  (group|weight|vertex|deform|vgroup|dvert) across
  dump/geom/sdna/extras hits only groups (compositor node
  groups, empty) and node_groups 2 — no group/weight key
  hides the data. Mesh attribute combos 3, none group-named;
  custom-prop group keys none.
- Decisions (1)–(3) verified in `U4-GEN-INPUTS` task text;
  depends_on includes the audit.
- Unseen plants (mine, census.log): GPENCIL/VOLUME/CURVES/
  POINTCLOUD/LIGHT_PROBE/SPEAKER owner kinds UNKNOWN-OWNER
  (fail closed); missing kind UNKNOWN-OWNER; group int
  NONFINITE. Accepted-finding plants below.
- Method cited: Blender Python API VertexGroup page
  (https://docs.blender.org/api/current/bpy.types.VertexGroup.html,
  fetched Dec 26 2026) — index int [0, inf] readonly,
  lock_weight boolean, weight float [0, 1], Object.vertex_groups
  reference; declaring groups by owner+name with a built-scene
  read-back is the professional carry for unrecorded state.

## Archive (2 rows, lesson folded into worker_research)

1. Claimed owner/non-owner sets omit GPENCIL, VOLUME, CURVES,
   POINTCLOUD, LIGHT_PROBE, SPEAKER (real Blender object
   types; GPENCIL carries vertex groups) — UNKNOWN-OWNER,
   fail closed; live count_outside 0.
2. judge() PASSes a recorded group on a non-owner
   (EMPTY/CAMERA/ARMATURE), nonsense/lowercase consumer,
   huge index/n_weighted, zero-weighted consumed group,
   padded/case-variant group name, duplicate index across
   siblings. Live groups_recorded 0; consumer declares groups
   by owner+name and the GEN check reads the built scene.

Named limits accepted on builder evidence (consumer spelling
presence/type only; source groups invisible, GEN check reads
built scene; whether any of the 1173 owners carries a group
unmeasured by design).
