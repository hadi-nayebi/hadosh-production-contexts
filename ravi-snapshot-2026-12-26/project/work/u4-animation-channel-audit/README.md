# U4-ANIMATION-CHANNEL-AUDIT (Dec 26, 2026)

Read-only Unit 4 animation-channel audit: every fcurve, every
evaluated channel and every action in the dump judged.
Evidence: `channels.csv` (1659 rows), `evaluated.csv` (1016
rows), `audit.py`, `known-bad.log`, `run.log`, `rerun.log`
(re-run diff-empty, both CSVs unchanged).

## Method

Census universes are structural, never keyword-bound: every
fcurve in every anim block of `dump-v3.json` (objects, object
data, material node trees, scene compositor), every evaluated
channel in `v3.json`, and every action against anim-block
references. Drawn is pres>0 with max world basis norm over the
story-order floor; a material channel's drawn frames are the
max over its user objects; EMPTY owners are named rigs.
Judge: finite key values, span and intervals inside the unit
range, interpolation in the declared vocabulary with
hide/visible paths CONSTANT, no undeclared fcurve modifiers,
owner drawn, constant-but-keyed named, non-constant BEZIER on
scale or a colour alpha component named. Bezier overshoot is
proved on evaluated data (drawn negative-determinant frames,
object-colour alpha range), because the dump stores fcurve
summaries, not key handles.

## Known-bad first (PASS)

19 plants through classify()+judge() together: NaN, inf,
string and bool key values NONFINITE; orphan on a never-drawn
owner ORPHAN-NEVER-DRAWN; constant-keyed named; bezier alpha
named; span out of range FAIL-SPAN; unknown and empty
interpolation, bezier hide path and undeclared modifier
FAIL-INTERP; synonym paths near-miss named and still judged;
extra member judged PASS. Reference: locked Unit 3 GEN
evaluated channels 1238, finite 1045, nonfinite named 193,
unreadable 0, frames 842; Unit 3 source fcurves 1869 with
verdicts BEZIER-SCALE-ALPHA 491, CONSTANT-KEYED 643, PASS 735
and hard failures 0 through the same judge.

## Findings

- Anim blocks 427 (object 344, data 1, material 81, scene 1).
  Census fcurves 1659 judged 1659, named unjudged 0. Classes
  object 446, rig 674, data 2, material 537. Keys total 47668,
  span min 1, span max 1962, the whole unit range and nothing
  outside it. No NONFINITE, FAIL-SPAN or FAIL-INTERP anywhere:
  every key value finite, every interpolation declared, every
  hide/visible channel CONSTANT, no fcurve modifiers.
- Verdicts PASS 554, BEZIER-SCALE-ALPHA 426,
  CONSTANT-KEYED 546, ORPHAN-NEVER-DRAWN 133. Flags equal
  verdicts: no channel carries two findings at once.
- Constant-but-keyed 546 channels hold 18812 keys that never
  change value: material colour components (Body 156, Bounce
  156, Glow 26, of which the alpha component is 134, all
  constant), location 105, rotation_euler 84, scale 17,
  delta_location 2. These are vector and colour components
  keyed beside their animated siblings. Carried silently they
  are dead animation; GEN sets the static value and keys only
  what moves, or declares the family.
- Orphan channels 133 sit on 50 never-drawn owners (MESH 92,
  FONT 33, CURVE 8 fcurves): the Clear plate duplicate family,
  the Echo family and B006 | next step, all named in the log.
  Their animation can never be seen; GEN never carries them.
- Bezier scale channels 426, all on scale, none on alpha: the
  alpha component is constant everywhere, so no material fade
  is hiding in the curves. Overshoot proof on evaluated data:
  drawn negative-determinant frames 0, object-colour alpha
  min 1.0 and max 1.0 with outside range 0. Drawn nonfinite
  world-matrix cells 5292 and alpha nonfinite 588 belong to
  the already-decided never-carry duplicate rows, named in
  earlier audits.
- Actions 427, every one referenced once, unreferenced 0,
  missing 0, zero-fcurve actions 1 (the compositor action).
- Evaluated channels 1016 judged 1006, named unjudged
  unreadable 10, all PASS where judged; constant evaluated
  channels 807. The unreadable 10 are named in the log
  (terminal duplicate body_hash and Echo duplicate bevel
  channels): named, never read, never carried.

## Decisions for U4-GEN-INPUTS

1. GEN channel check re-proves zero NONFINITE, FAIL-SPAN,
   FAIL-INTERP and ORPHAN-NEVER-DRAWN on generated curves;
   hide/visible interpolation CONSTANT; fcurve modifiers
   declared per channel or absent.
2. Constant-keyed channels are dropped to static values in
   GEN (vector and colour components keyed beside animated
   siblings included), or the family is declared with its
   reason; never carried silently.
3. Never-drawn owners carry no animation into GEN: the Clear
   plate duplicates, Echo family and B006 | next step are
   generated only if drawn, with their channels declared.
4. Bezier scale is the declared motion grammar; GEN proves
   no negative determinant on drawn frames and alpha inside
   range, and any animated alpha component is declared as a
   fade per asset, never silent.
5. Unreadable channels are named and never read or carried;
   the GEN dump proves zero unreadable, or names each one
   with its reason.
6. Every generated action is referenced by its owner; a
   zero-fcurve action is dropped or declared.

## Named limits

The dump stores fcurve summaries (span, intervals, value
extrema), not key handles, so bezier overshoot between keys
is judged on evaluated world matrices and alpha, not on
handles. Key-value extrema are the finite proof; a nonfinite
handle with finite keys would show in evaluated data, where
the only nonfinite cells are the named never-carry rows.
Motion shapes themselves are the motion-grammar audit's scope.
