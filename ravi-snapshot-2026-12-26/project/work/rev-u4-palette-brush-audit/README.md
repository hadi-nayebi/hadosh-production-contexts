# REV-U4-PALETTE-BRUSH-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: census.py/census.log
beside this file.

## Critical list covered

- Scratch-copy reruns diff-empty (real copies, inode differs):
  known-bad log (48 plants bad 0 through classify()+judge()), run log
  and palette-brush.csv byte-identical.
- Census re-derived independently: u4 objects 1376 (CAMERA 1 CURVE 49
  EMPTY 201 FONT 102 LIGHT 1 MESH 1022), count_outside 0 against the
  claimed object kinds, duplicate names 0; source 1376 judged 1376
  named_unjudged 0 difference 0, UNRECORDED 1376. Top keys 16 and
  counts keys 13 name no palettes/brushes family. Reference Unit 3:
  1631 objects, UNRECORDED 1631, same key sets. Presence is
  unmeasured (no object-type channel), named as the limit — the
  honest claim, not a measured zero.
- Blind spot measured: extractor reads palette/brush/paint/
  tool_settings/unified 0 times each. Broader whole-text synonym
  census (palette|brush|paint|sculpt|swatch|unified_paint|
  tool_settings|color_picker|vertex_paint|weight_paint|
  texture_paint) over dump/geom/sdna/extras, name-stripped:
  count_outside 0. Brush/paint hits are prop names (37/1 objects).
- Vocabulary diffed against the doc myself: Blender Python API Brush
  page (docs.blender.org api/4.0, fetched Dec 26 2026) — blend enum
  exactly the builder 23 values, size int [1, 5000], strength
  [0, 10], weight [0, 1]; no invented names. Declare-by-name with
  built-scene read-back is the professional carry.
- Decisions (1)–(3) verified in U4-GEN-INPUTS task text; depends_on
  includes the audit.
- Unseen plants: padded blend " MIX", tuple blend and MULTIPLY
  UNKNOWN-BLEND; joined/case family UNKNOWN-FAMILY; missing paint
  flag NONFINITE (fail closed).

## Archive

2 rows appended, archive_report.py --check rc 0, lesson folded into
worker_research same hour — (1) judge() identity holes: duplicate
siblings omitted, case-variant sibling, blank owner, palette on
CAMERA, empty/huge colors PASS plants (live recorded 0, consumer
declares by name with every color/setting, GEN check reads built
scene); (2) named limit omits unrecorded Brush fields
alpha/spacing/jitter/curve/texture_slot/mask_texture/use_unified_*
(consumer declares every brush/palette explicitly). Pre-existing
SKILL GAP lines still print (printed-dimension x25 etc.), owned
elsewhere.
