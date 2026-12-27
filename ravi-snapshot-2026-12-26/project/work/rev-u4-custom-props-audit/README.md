# REV-U4-CUSTOM-PROPS-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: `census.py`/`census.log`
beside this file, builder evidence `work/u4-custom-props-audit/`.

## Critical list covered

- Known-bad and live re-runs from a scratch copy diff-empty, props.csv
  byte-identical: 33 plants through classify()+judge() (NaN/inf/bool/
  int/float/nested/None NONFINITE, blank/None/int key FAIL-KEY,
  duplicate DUPLICATE-KEY, MATERIAL/lowercase/plural/list/None owner
  UNKNOWN-OWNER, `_private`/object `cycles` FAIL-UNRECORDED-KEY,
  past-bound FAIL-TRUNC, opaque reprs PASS-OPAQUE).
- Census re-derived independently: Unit 4 rows 743, PASS 737,
  PASS-OPAQUE 6, shapes INT 648 BOOL 51 TEXT 25 FLOAT 12 ARRAY-REPR 5
  IDPROP-REPR 1 JSON 1, distinct keys 23, distinct kv 39, objects
  1376, owners 636, scene props 6, max value length 147, nonstring 0;
  lesson 628, background 48, arrow_upgraded 20. Reference locked
  Unit 3 source same judge: rows 985, PASS 979, PASS-OPAQUE 6,
  objects 1631, owners 881, scene props 7. Census source 743 judged
  743 named_unjudged 0 difference 0.
- Extractor verified in source (`unit1-inventory/inv_method/
  dump_build.py`): custom_props recorded scene str[:200] and object
  str[:120], underscore-private keys skipped, object cycles skipped,
  no other owner family recorded — so string-only values, opaque
  array/group contents and invisible families are measured, not
  stubbed. Object types live MESH/EMPTY/FONT/CURVE/CAMERA/LIGHT,
  count_outside the claimed owner set 0.
- Decisions (1)–(5) verified in `U4-GEN-INPUTS` task text; depends_on
  includes the audit.
- Method research: Blender manual, Data-Blocks (every data-block can
  carry Custom Properties, so unrecorded families are a real surface;
  https://docs.blender.org/manual/en/latest/files/data_blocks.html,
  fetched Dec 26 2026); declaring props by owner+key+typed value or
  dropping by name, with built-scene read-back, is the professional
  carry. Google eng-practices review looking-for for judging tests by
  whether they fail on known-bads.

## Archive (lesson folded into worker_research same hour)

1. Claimed owner-kind set omits LIGHT_PROBE and GREASEPENCIL, real
   Blender object types; both read UNKNOWN-OWNER (fail closed), live
   object types count_outside 0. repeat_key
   `audit claimed owner-kind set incomplete`.
2. Printed dimensions unbounded and key identity unjudged: 100-digit
   INT, TEXT `nan`/`inf`/`1e999`, padded/case key variants (` cycles`,
   `Cycles`, trailing newline) PASS; live keys exact 23, values
   measured, consumer declares typed values by owner+key. repeat_key
   `audit judge: printed dimension never judged`.

Named limits accepted on builder evidence: string truncation at
120/200, source types and array/group contents unrecorded, other
owner families and private/object-cycles props invisible, judged on
plants only; consumer declares zero or each by owner+key and reads
the built scene back.
