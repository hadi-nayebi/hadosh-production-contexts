# U4-TEXT-SPELLING-AUDIT (Dec 26, 2026)

Read-only Unit 4 on-screen text audit: every FONT body in the dump
judged for spelling, case, name/body agreement and number format.
Evidence: `texts.csv` (193 rows), `audit.py`, `known-bad.log`,
`run.log`, `rerun.log` (re-run diff-empty, CSV unchanged).

## Method

Census universe is every key in `unit4-build/dump` v3 (1516):
FONT keys row-judged (193), non-FONT named unjudged (1323), sum
1516. Texty-named non-FONT near-misses named apart: 38. Drawn
span reported beside each verdict (pres>0 and basis norm over the
story-order floor); a never-drawn body is still judged, because
GEN must not carry it silently.

No general dictionary exists on this machine, so the dictionary
is the film's own vocabulary from sources that predate Unit 4:
locked Unit 3 GEN spec bodies, Unit 3 source dump bodies, kit
boat names and the label standard's axis words; vocabulary size
53. A Unit 4 alphabetic token outside it is FAIL-SPELLING:
a misspelling or a new word GEN must declare, never silently
carried. Case per the label standard: axis/sign/title CAPITALS,
boat lowercase, prop lettering as printed, terminal exact,
readout digits/punctuation in a declared format. The word in
the object name must be the body, case aside. Duplicate bodies
grouped by casefolded space-stripped form expose spelling
variants of one word.

## Known-bad first (PASS)

Plants through classify()+judge() together: misspelt and
transposed boat names, unknown title word and a misspelt axis
name+body FAIL-SPELLING; wrong-case axis, CAPS boat, trailing
space, empty body, decimal readout and lowercase terminal FAIL;
nonstring body FAIL-NONSTRING; synonym label/caption names
near-miss named; extra axis/boat members judged PASS. Locked
Unit 3 GEN spec bodies through the same path: 80 bodies, PASS 80.

## Findings

- Verdicts PASS 193, drawn PASS 160, never-drawn PASS 33
  (sign 2, title 20, boat 11): no misspelling, no wrong case,
  no name/body disagreement anywhere. Distinct bodies 69.
- Boat bodies are exactly the kit boat list (missing none,
  extra none); axis bodies exactly the standard list (missing
  none, extra none). HISTORY and SPEED, new to the picture in
  Unit 4, are standard axis words spelled CAPITALS.
- Variant groups 1: ENGLISH (title, 6 rows, never drawn) beside
  the spaced cover print. Two treatments of one word, as in
  Unit 3: GEN keeps them distinct and never normalises one
  into the other; the never-drawn title is already decided
  do-not-carry by the font audit.
- Readout formats: punctuation 22, single-digit 14,
  zero-padded-pair 2. The zero-padded pair is a different
  format from the single digits around it: declare it as the
  register/photo number format in GEN, or rebuild single-digit.
- houseboat and speedboat carry 2 rows each where every other
  boat carries 3 (no clear-plate duplicate): spelling identical,
  count asymmetric. GEN generates labels from the boat list,
  never copies the source count.
- Sign and title bodies spell clean but are never drawn; clean
  spelling does not licence carrying them (sign restore and
  title drop already decided by the sign/font audits).

## Decisions for U4-GEN-INPUTS

1. GEN text check re-proves zero FAIL-SPELLING/FAIL on every
   generated body against the same film vocabulary; a new word
   is declared into the vocabulary with its reason, never
   added silently to pass.
2. Spaced cover print and solid title word stay distinct
   treatments; no normalisation either way.
3. Zero-padded pair declared as its number format or rebuilt;
   readout formats stay in the declared set.
4. Boat labels generated from the kit boat list (all boats,
   same treatment), not copied from source row counts.

## Named limits

Spelling is vocabulary membership, not a general English
dictionary: a correctly spelt new word flags for declaration,
by design. Glyph rendering and legibility are the font/label
audits' scope. The dump stores one static body per object;
a body animated mid-span would not be seen. Boat/axis words in
non-FONT key names (359 keys) are named unjudged: they are
shapes, rigs and arrows, not text.
