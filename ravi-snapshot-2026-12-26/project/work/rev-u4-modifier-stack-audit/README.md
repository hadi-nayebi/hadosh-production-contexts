# REV-U4-MODIFIER-STACK-AUDIT — verdict: right way (Dec 26, 2026)

No must-fix. Critical list covered:
- Known-bad and live re-runs from a scratch copy under cpulock diff-empty
  (known-bad-rerun.log, run-rerun.log; modifiers.csv byte-identical):
  render-off/viewport-off/temp-disabled/virtual/NaN-string-bool-zero
  factor/unknown-lowercase-synonym type/known-undeclared/reversed-single-
  duplicate stack/index mismatch/source disagreement all refused by name
  through classify()+judge(); reference Unit 3 source modifier_objects 253
  modifiers 506 same_object_set 1 param_diff_objects 0, GEN spec
  modifier_objects 232 modifiers 464 declared_stack 232.
- Census re-derived (census.py/census.log): csv_rows 506, PASS 464
  PASS-NEVER-DRAWN 42, BEVEL 253 WEIGHTED_NORMAL 253, modes 7 x506,
  names Roundover/Surface normals 253 each, agree 506, animated 0,
  objects 253 all stack BEVEL+WEIGHTED_NORMAL, never 21 drawn 232,
  bevel value_distinct 43 res 3 profile 0.5 spread uniform,
  wn_mode 0 wn_flag 1 weight 50 thresh 0.01, defgrp/node_group/target 0.
  Dump identity: dump_objects 1376 dump_modifiers 506 identity_match True;
  raw SDNA universe 1376 objects, 253 modifier objects, set equal to dump;
  modifier-object nonfinite mw frames 0 (drawn basis hides none live).
- Decisions (1)-(5) verified in U4-GEN-INPUTS task text; depends_on
  includes U4-MODIFIER-STACK-AUDIT.
- Unseen-spelling census: dump modifier types outside the claimed KNOWN
  set (55 types) count_outside 0. Reviewer plants the builder did not
  contain: Bevel titlecase, trailing-space BEVEL, WEIGHTED-NORMAL hyphen,
  WEIGHTEDNORMAL joined all FAIL-UNKNOWN-TYPE; drawn negative and mode
  float NONFINITE; missing bevel value FAIL-FACTOR.

Archive: 3 rows, lesson folded into worker_research same hour —
(1) judge() PASSes name-diverge/animated/node-group-ref plants, flags only
(live 0 each, consumer decisions forbid them; GEN check judges flags);
(2) weight negative/huge, thresh huge, missing profile/angle/spread PASS
(live uniform, consumer re-proves against reference values);
(3) editmode-off/unknown mode bit PASS, ModifierData.flag and wn_flag
absent from consumer decision (live mode 7 on 506, wn_flag 1, flag 1/5).
Named limits accepted on builder evidence (static SDNA mode/parameters,
drivers/NLA not in dump re-proved in GEN build, bevel limit/miter/
material-index unjudged, drawn is presence at visible scale).
