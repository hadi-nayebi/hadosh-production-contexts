# U4-CURVE-INTEGRITY-AUDIT (Dec 26, 2026)

Read-only census of every distinct CURVE and FONT data-block in
`unit4-build/dump/dump-v3.json`, referencing objects and drawn basis
(from the reviewed drawn-inventory CSV) counted beside. Evidence:
`audit.py`, `curves.csv` (140 rows), `known-bad.log`, `run.log`,
`rerun.log` (re-run diff-empty).

## Known-bad first

KNOWN-BAD PASS plants 37 bad 0, through classify()+judge() together:
zero-spline drawn and still ZERO-POINT, empty/blank body ZERO-POINT,
NaN/inf/bool/string bevel NONFINITE, negative bevel and zero-bevel
zero-extrude curve DEGENERATE, NaN extrude/offset/size NONFINITE,
zero size DEGENERATE, fractional splines NONFINITE, unknown/lowercase/
plural/joined kind UNKNOWN-TYPE, lowercase dims and unknown align
UNKNOWN-TYPE, bevel-factor reversed/over DEGENERATE and NaN/short
NONFINITE, users mismatch and zero users FAIL-USERS, NaN users
NONFINITE, bevel-object and taper FAIL-UNDECLARED-REF, animated data
FAIL-ANIMATED, linked LINKED, non-string body NONFINITE, unhashable
kind UNKNOWN-TYPE. Reference locked Unit 3 source through the same
judge: source 140 judged 140 named_unjudged 0 difference 0, verdicts
PASS 140, kinds CURVE 49 FONT 91 count_outside 0 keys_outside 0,
shared 0 (its drawn basis is unrecorded here: drawn_known 0, never
preset drawn).

## Census

u4 source 140 judged 140 named_unjudged 0 difference 0; verdicts
PASS 140; kinds CURVE 49 FONT 91 count_outside 0 keys_outside 0;
counts_curves 140 rows 140 match 1 refs_sum 151 drawn_refs 105
never_refs 46; shared 11 one_drawn 11 drawn_any 105 never_drawn 35;
zero_point 0 degenerate 0 nonfinite 0 unknown_type 0 fail_users 0;
curves_csv_rows 140.

- CURVE: splines_total 49 splines_max 1, dims 3D 49, bevel_depth
  min 0.002000 max 0.059000 distinct 17 zero 0, extrude zero 49,
  offset zero 49, bevel_factor (0.0, 1.0) 42 and (1.0, 1.0) 7,
  bevel_object 0 taper 0. The (1.0, 1.0) family is the same shape in
  the Unit 3 reference; reproduce it declared, never silently
  normalised to (0.0, 1.0).
- FONT: body_len_min 1 body_len_max 15, bevel_depth min 0.000000
  max 0.012000 distinct 10 zero 76, extrude min 0.000250
  max 0.072000 distinct 9 zero 0, offset max 0.026000 distinct 5
  zero 87, size_distinct 4 size_min 0.047000 size_max 1.000000,
  align CENTER 91. Fonts: Bfont Regular 38, DM Mono Regular 20,
  Fraunces Bold 4, Lora Bold 16, Oswald Bold 13.
- Shared 11 are all FONT blocks referenced by a drawn ink object
  plus its never-drawn clear-plate twin (one_drawn 11); never_drawn
  35 blocks carry only where declared.

## Decisions written into U4-GEN-INPUTS

1. GEN curves kit-built or declared block by block; check re-proves
   zero ZERO-POINT/DEGENERATE/NONFINITE/UNKNOWN-TYPE/FAIL-USERS and
   reads per-spline point counts and resolution from the built
   scene (the dump records neither).
2. Bevel declared per family at the measured values (CURVE distinct
   17, FONT distinct 10), bevel_factor pairs reproduced exactly,
   the (1.0, 1.0) family declared by name.
3. Shared FONT data 11: reproduce the clear-plate sharing declared
   or build separate data; never an undeclared second user.
4. No bevel-object, taper, animated-data or linked curve carried
   undeclared (live 0 each); any GEN one is declared by name.
5. never_drawn 35 carry only where declared, rest drop by name;
   FONT body/size/align/font declared, empty body refused.

## Named limits

The dump records spline count, bevel, extrude, offset, size and
bevel_factor, but no per-spline point count, point positions or
curve resolution, so zero-point inside a spline and resolution are
judged on plants plus the GEN built-scene read in decision 1, not
live. Drawn basis is the reviewed drawn-inventory CSV. Font file
identity is the font audit's read; here font name/path presence and
the geometry numbers are judged.
