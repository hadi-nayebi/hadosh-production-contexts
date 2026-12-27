# Review: U4-ARMATURE-LATTICE-AUDIT-2 (Dec 26, 2026)

Verdict: **right way** — no must-fix. Redo scope was exactly the
REV-U4-ARMATURE-LATTICE-AUDIT must-fix; census, channels and
decisions were already proven and not redone.

## Critical list covered

- Vocabulary diffed against the doc myself: Blender Python API
  metaball primitive enum is exactly BALL, CAPSULE, PLANE,
  ELLIPSOID, CUBE (docs.blender.org, fetched Dec 26, 2026);
  TUBE/ELIPSOID are the legacy spellings. `ELEMENT_TYPES` in
  `work/u4-armature-lattice-audit/audit.py` is exactly those
  five names (count 5, TUBE not in set, census.log); docstring
  and both READMEs name TUBE as legacy refusing by name.
- Scratch-copy reruns diff-empty: known-bad log (53 plants,
  bad 0, incl. legacy TUBE UNKNOWN-TYPE through
  classify()+judge()), run log, and CSV byte-identical to the
  builder's and to the before copies.
- Census re-derived independently (census.py/census.log): u4
  objects 1376 (CAMERA 1 CURVE 49 EMPTY 201 FONT 102 LIGHT 1
  MESH 1022), count_outside 0 against the sixteen claimed
  object types, armature/lattice/meta objects 0, duplicate
  names 0, modifiers BEVEL 253 + WEIGHTED_NORMAL 253,
  parent_types OBJECT 1376; source 1376 judged 1376
  named_unjudged 0 difference 0, PASS-NONE 1376. Reference
  Unit 3: source 1631, PASS-NONE 1631, families 0, same
  modifier pair. Presence is measured (object type recorded
  for every object), not blind; only an orphan datablock is
  invisible, named as the limit.
- Blind spot unchanged and measured: whole-text census for
  TUBE/CAPSULE/ELLIPSOID/ELIPSOID/metaball/meta_ball across
  dump/geom/sdna/extras hits 0, count_outside 0.
- Consumer: U4-GEN-INPUTS depends_on includes the redo and its
  task carries the correction — element types exactly the
  five doc names, legacy TUBE refuses UNKNOWN-TYPE — so the
  GEN check vocabulary inherits the fix. Decisions (1)–(3)
  stand as written.
- Unseen plants (mine, through classify()+judge()): padded
  " TUBE", tuple ("BALL",), mixed-case "Cube", trailing
  "ELLIPSOID " and joined "CAPSULEBALL" all UNKNOWN-TYPE
  (fail closed); each of the five doc types PASSes.
- Method cited: Blender API Metaelem Type Items;
  declare-by-owner+datablock+member with built-scene
  read-back is the professional carry. Read-only throughout:
  no Blender, spec, pins or delivery; heavy steps under
  cpulock.

## Archive

No new archive items: the round-1 judge-identity and
named-limit items were archived with a worker_research lesson
in REV-U4-ARMATURE-LATTICE-AUDIT and are unchanged by this
vocabulary-only redo (live datablocks_recorded 0, consumer
declares every member explicitly). Pre-existing SKILL GAP
lines still print (printed-dimension x25 etc.), owned
elsewhere; `archive_report.py --check` rc 0.
