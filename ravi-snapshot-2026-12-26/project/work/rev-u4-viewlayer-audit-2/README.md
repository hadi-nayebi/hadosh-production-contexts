# REV-U4-VIEWLAYER-AUDIT-2 (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: `census.py`/`census.log`
beside this file, builder evidence `work/u4-viewlayer-audit-2/`.

## Critical list covered

- Vocabulary diffed against the doc myself: fetched
  https://docs.blender.org/api/current/bpy.types.ViewLayer.html
  (Dec 26 2026). Doc use_pass_* set 29, builder PASSES 29,
  missing [] extra [] — use_pass_emit, use_pass_subsurface_color/
  direct/indirect and use_pass_cryptomatte_accurate in;
  use_pass_emission/bloom/roughness out. Non-pass fields: doc 28,
  builder LAYER_FIELDS non-pass 28, missing [] extra [].
  Cycles names judged under their own struct: PASS-CYCLES
  use_pass_volume_direct/indirect, use_pass_shadow_catcher;
  PASS-FIELD-CYCLES use_denoising, denoising_store_passes;
  use_simplify UNKNOWN-PASS.
- Scratch-copy re-runs diff-empty: run.log and known-bad.log
  byte-identical, layers.csv byte-identical and identical to the
  first audit's layers.csv. KNOWN-BAD PASS plants 56 bad 0 through
  classify()+judge(), incl. the five added flags PASS-RECORDED and
  emission/bloom/roughness/use_simplify UNKNOWN-PASS.
- Census re-derived independently from the dumps: u4 source 1419
  judged 1419 named_unjudged 0 difference 0; layer 2 PASS 2, vlc 38
  EXCLUDED 2 (Dissolve | linked surfaces from ViewLayer, Printed
  surfaces from Under the prints) PASS 36, post 3 PASS 3, objflag
  1376 PASS 1375 SHADOW-CATCHER 1 (Window wash).
  pass_keys_recorded 0 of claimed_passes 29,
  cycles_pass_keys_recorded 0, absent_names_recorded 0.
  Synonym census synonym_keys 7 count_outside 3, the two Passing
  light material names and the ViewLayer tree key, none a pass.
  Reference Unit 3: source 1634 judged 1634 difference 0, layer 3
  DISABLED 1 PASS 2, objflag 1631, count_outside 0.
- Unseen plants (mine, through classify()+judge()):
  use_pass_emit2, USE_PASS_EMIT, use_pass_combined2,
  use_pass_volume, use_pass_shadow_catcher2 all UNKNOWN-PASS;
  padded ' use_pass_emit' and list name FAIL-NAME.
- Correction verified in `U4-GEN-INPUTS`: depends_on includes
  U4-VIEWLAYER-AUDIT-2; correction segment states claimed_passes 29
  (not 30), decision (2) corrected — emit is the flag, Cycles
  passes under view_layer.cycles, bloom/roughness refused.
- Method research: Blender Python API ViewLayer page (above) for
  the use_pass_* vocabulary; Google eng-practices review
  looking-for for judging tests by whether they would fail.

## Archive

2 rows, `archive_report.py --check` rc 0, lesson folded into
worker_research same hour — (1) vlc row layer identity unjudged:
ghost layer PASS, padded ' ViewLayer' EXCLUDED plants (live trees
exactly the two layers, trees_without_layer [] printed; consumer
declares layers explicitly); (2) objflag cycles_vis empty/partial
dict PASS (live 4 keys on every one of 1376 objects; consumer
declares object flags and reads the built scene). Named limits
accepted on builder evidence, not archived again.
