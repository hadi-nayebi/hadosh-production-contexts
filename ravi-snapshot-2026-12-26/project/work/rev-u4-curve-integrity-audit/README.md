# REV-U4-CURVE-INTEGRITY-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: census.py/census.log
beside this file; builder known-bad and live re-runs from a scratch
copy diff-empty, curves.csv byte-identical.

## Critical list covered

- Known-bad first: 37 plants through classify()+judge() together —
  zero-spline drawn/still and empty/blank body ZERO-POINT,
  NaN/inf/bool/string bevel, NaN extrude/offset/size, fractional
  splines, NaN/short bevel_factor, NaN users, non-string body
  NONFINITE, negative bevel, zero-bevel zero-extrude, zero size,
  reversed/over bevel_factor DEGENERATE, unknown/lowercase/plural/
  joined/unhashable kind, lowercase dims, unknown align
  UNKNOWN-TYPE, users mismatch/zero FAIL-USERS, bevel-object/taper
  FAIL-UNDECLARED-REF, animated FAIL-ANIMATED, linked LINKED.
  Reference locked Unit 3 source through same judge: source 140
  judged 140 named_unjudged 0 difference 0, PASS 140, CURVE 49
  FONT 91, shared 0, drawn basis unrecorded (drawn_known 0, never
  preset drawn).
- Census re-derived independently (census.log): Unit 4 distinct
  blocks 140 = counts_curves 140, CURVE 49 FONT 91, refs_sum 151,
  shared 11 all FONT one_drawn 11, drawn_any 105 never_drawn 35,
  users_ne_refs 0, lib_not_local 0, anim_present 0, zero_spline 0,
  empty_body 0, curve bevel distinct 17, font bevel distinct 10,
  bevel_factor (0.0, 1.0) 42 and (1.0, 1.0) 7. Object data kinds
  in the whole dump: CAMERA 1 CURVE 49 EMPTY 201 FONT 102 LIGHT 1
  MESH 1022, kind_outside 0. Every referencing object is in the
  drawn-inventory CSV (refs_missing_from_inventory 0), so the
  drawn basis never defaults. curves.csv rows 140, PASS 140, keys
  match the dump exactly.
- Method research: Blender's Curve data-block carries bevel_depth,
  extrude, offset, bevel_factor_start/end in [0, 1], bevel_mode,
  fill_mode and resolution_u (Blender Python API, Curve:
  https://docs.blender.org/api/latest/bpy.types.Curve.html ), so
  judging bevel/extrude/offset/bevel_factor per block and naming
  per-spline point count and resolution as the dump limit is the
  professional read; the (1.0, 1.0) bevel_factor family is a legal
  start=end state reproduced declared, not normalised.
- Decisions (1)–(5) verified in U4-GEN-INPUTS task text; its
  depends_on includes the audit.
- Unseen-spelling census: live kinds CURVE/FONT, dims {3D: 49},
  align {CENTER: 91}; count_outside 0 for kind, dims and align.
  Reviewer plants the builder did not contain: trailing-space kind
  "CURVE ", joined "TextCurve", align "CENTRE" and lowercase
  "center", dims "3D " all UNKNOWN-TYPE by name; bevel_factor
  tuple and bool drawn_refs NONFINITE; missing lib LINKED.

## Archive (no must-fix; live inputs clean, consumer covered)

- judge() PASSes huge bevel_depth/size/splines (1e9 plants):
  printed dimensions never bounded. Live bevel max 0.059000,
  size max 1.000000, splines_max 1; consumer declares bevel per
  family at measured values and FONT size, so no wrong data feeds
  forward. repeat_key "audit judge: printed dimension never
  judged", disposition lesson.
- Missing anim/bevel_object/taper keys PASS (absent reads as
  None-clean), while missing lib fails LINKED. Live keysets are
  exactly 1 per kind with keys_outside 0 in both dumps; the GEN
  check must refuse a missing key rather than inherit the
  default. repeat_key "audit judge: missing key defaults clean",
  disposition lesson.
- Unrecorded Curve fields beyond the named limit (fill_mode,
  bevel_mode, bevel_resolution, spline type/cyclic, FONT
  bevel_factor and align_y) are not named in the README limit,
  which covers point count, positions and resolution. Consumer
  decision 1 (kit-built or declared block by block, GEN check
  reads point counts and resolution from the built scene) covers
  the carry, so nothing feeds forward undeclared.
  repeat_key "audit named limit: unrecorded fields unnamed",
  disposition lesson.
