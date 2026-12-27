# REV-U4-GREASE-PENCIL-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: census.py /
census.log beside this file.

Critical list covered:
- Scratch-copy reruns diff-empty: known-bad log, run log and
  grease-pencil.csv byte-identical from a copied audit.py
  (41 plants bad 0 through classify()+judge()).
- Census re-derived independently: u4 objects 1376 (CAMERA 1
  CURVE 49 EMPTY 201 FONT 102 LIGHT 1 MESH 1022),
  count_outside 0 against all sixteen claimed Blender 4.3
  object types, grease_pencil_objects 0, legacy GPENCIL 0,
  materials 224, modifiers BEVEL 253 + WEIGHTED_NORMAL 253,
  grease_pencil_modifiers 0. Reference Unit 3: objects 1631,
  grease_pencil_objects 0, materials 377, same modifier pair.
  Presence is measured (object type recorded for every
  object), not blind; only an orphan datablock is invisible,
  named as the limit.
- Blind spot measured: extractor reads grease 0, gpencil 0,
  GREASEPENCIL 1. My broader whole-text census
  (grease_?pencil|gpencil|annotation|stroke|onion) over
  dump/geom/sdna/extras hits only "stroke" in the object name
  "B004 | Pencil • tip drives the stroke" — no grease pencil
  field anywhere.
- Vocabulary diffed against the doc myself: Blender Python
  API GreasePencilLayer page (api/4.3, fetched Dec 26 2026) —
  blend_mode enum REGULAR/HARDLIGHT/ADD/SUBTRACT/MULTIPLY/
  DIVIDE exactly the builder set, opacity float [0, 1], hide
  boolean, name never None, frame_number int
  [-1048574, 1048574]. Declare-by-owner+datablock+layer+frame
  with built-scene read-back is the professional carry.
- Decisions (1)–(3) verified in U4-GEN-INPUTS; depends_on
  includes the audit.
- Unseen plants: padded blend " REGULAR" and tuple blend
  UNKNOWN-BLEND (fail closed); padded material NONFINITE.

Archive (2 rows, lesson in worker_research same hour):
1. judge() identity holes — datablock record on a MESH,
   blank owner, duplicate with siblings omitted and
   case-variant layer sibling PASS plants. Live
   datablocks_recorded 0, names clean; consumer declares
   owner+datablock+layer+frame and the GEN check reads the
   built scene, so a/b/c absent.
2. Named limit omits unrecorded GreasePencilLayer fields
   (lock, lock_frame, pass_index, tint_color/tint_factor,
   use_lights, use_masks, viewlayer_render, parent,
   radius_offset, ignore_locked_materials). Live recorded 0;
   consumer declares every layer explicitly and reads the
   built scene back, so a/b/c absent.

Named limits accepted on builder evidence. Pre-existing
SKILL GAP lines still print (printed-dimension etc.), owned
elsewhere.
