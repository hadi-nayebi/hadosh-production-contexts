# REV-U4-NODE-GROUP-AUDIT — verdict: right way

No must-fix. Evidence: census.py/census.log (own census + unseen
plants), scratch/ (real copy, inode differs), scratch-known-bad.log,
scratch-run.log.

## Critical list covered

- Scratch-copy reruns diff-empty: known-bad log (45 plants bad 0
  through classify()+judge()), run log and node-group.csv
  byte-identical.
- Census re-derived independently from the dumps: u4 source 3222
  judged 3222 named_unjudged 0 difference 0; families object 1376,
  data 1175, material 224, action 427, collection 18, image 1,
  world 1, node_group 0, library 0; verdicts PASS-LOCAL 3222,
  LINKED 0, OVERRIDE 0, UNRECORDED 0; lib values local 3222 only;
  duplicate names 0 in every unique family; libraries 0,
  node_groups 0, counts agree. Data records without a lib field:
  201, all EMPTY objects (no datablock exists to link) — census
  universe is every lib-bearing record, as claimed. Reference
  Unit 3: source 3711 PASS-LOCAL 3711, libraries 0, node_groups 0,
  data_without_lib 271 EMPTY. Link state is measured (extractor
  lib() per record), not blind; only fonts/texts/scene carry no
  lib field, named as the limit.
- Channels re-derived: material/world/compositor group refs 0,
  nodes_modifiers 0, collection_instances 0, action_lib local 344
  (u3 reference 187), no other value.
- Blind spot measured: extractor node_groups reads 3, libraries 3,
  override_library 1, ShaderNodeGroup 1, CompositorNodeGroup 0,
  GeometryNodeGroup 0, TextureNodeGroup 0. Broader synonym census
  (node_?groups?|librar*|override*|linked*|append*|proxy*|relocat*)
  over dump/geom/sdna/extras: count_outside 48, all "linked" from
  the collection name Dissolve linked surfaces — not a library link.
- Vocabulary diffed against the doc myself: Blender Python API
  NodeTree page (docs.blender.org, fetched Dec 26 2026) —
  subclasses exactly CompositorNodeTree, GeometryNodeTree,
  ShaderNodeTree, TextureNodeTree, the builder TREES set; no
  invented names. Declare-by-name+bl_idname+lib+users with
  built-scene read-back, shared assets linked from the versioned
  kit library, is the professional carry (section_zero_standards).
- Decisions (1)–(3) verified in U4-GEN-INPUTS task text;
  depends_on includes U4-NODE-GROUP-AUDIT.
- Unseen plants: padded bl_idname, tuple bl_idname and
  GeometryNodeTree.001 UNKNOWN-TREE; padded linked filepath
  NONFINITE; font/scene family UNKNOWN-FAMILY; padded library
  filepath NONFINITE (fail closed).

## Archive

2 rows appended, archive_report.py --check rc 0, lesson folded
into worker_research same hour — (1) judge() identity/dimension
holes: huge users, duplicate with siblings omitted and
case-variant sibling PASS plants (live duplicates 0, lib all
local, consumer declares name+bl_idname+lib+users and GEN check
reads built scene); records() hardcodes library lib="local"
unnamed beside the libraries count (live libraries 0, a Library
ID is never itself linked). (2) named limit omits unrecorded
NodeTree/Library fields (interface, bl_label, use_fake_user,
is_embedded_data, override reference target already named;
consumer declares every group/library explicitly).
Pre-existing SKILL GAP lines still print (printed-dimension x25
etc.), owned elsewhere.
