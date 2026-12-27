# REV-U4-TEXT-SCRIPT-AUDIT — verdict: right way (Dec 26, 2026)

No must-fix. Critical list covered:

- Scratch-copy rerun (real copy, inode differs): known-bad log diff-empty,
  42 plants bad 0 through classify()+judge(); texts.csv rows match judge
  output exactly (csv_matches_judge True, 10 rows).
- Own census re-derived from the dumps (census.py/census.log): u4 texts 5,
  counts_texts 5, lengths [3584, 4390, 4391, 4391, 4423], dup_names 0,
  py_names 0; handler kinds exactly the recorded 5, only load_post
  ['_on_blendfile_load_post']; source 10 judged 10 named_unjudged 0
  difference 0; verdicts PASS-LICENCE 4, PASS-NOTE 1, PASS-EMPTY 4,
  PASS-INTERNAL 1. Reference Unit 3: source 10, same verdicts, licence
  lengths identical, START HERE 7230 vs 3584.
- Blind spot measured, not stubbed: extractor reads use_module 0,
  indentation 0, fake_user 0, as_string 1, bpy.data.texts 1,
  bpy.app.handlers 1. Broader synonym census (autorun/register, bpy.app,
  save/undo/load/render handler kinds, licence) over dump/geom/sdna/
  extras: count_outside 0 once Register jaw / Coordinate register object
  names and the load_post key + internal function are claimed.
- Vocabulary checked against the doc myself: Blender API Text page —
  use_module boolean default False, register-on-loading (name must end
  .py; builder's AUTORUN on any name is stricter, fail closed), filepath
  string never None, indentation enum TABS/SPACES. Handler kinds claimed
  are the 5 recorded; decision (3) covers kinds beyond them.
  Declare-by-name with built-scene read-back is the professional carry.
- Decisions (1)–(3) verified in U4-GEN-INPUTS; depends_on includes the
  audit.
- Unseen plants (mine): padded/tuple indentation UNKNOWN-INDENTATION;
  EVIL.PY, evil.py.001, x-OFL.txt.001 OTHER-TEXT (fail closed); padded
  and case-variant handler functions HANDLER-PRESENT; joined handler kind
  UNKNOWN-HANDLER.

Archive (2 rows, lesson folded into worker_research same hour):
1. judge() PASSes zero/huge licence length, sentinel-string use_module,
   padded filepath, unknown licence name, duplicate with siblings
   omitted (live texts 5 exact, consumer declares name+length+content
   source and use_module False explicitly, GEN check reads built scene).
2. Named limit omits unrecorded Text fields current_character/lines/
   is_dirty/is_in_memory/is_modified (consumer declares every text
   explicitly; a/b/c absent).

Pre-existing SKILL GAP lines still print (printed-dimension etc.),
owned elsewhere.
