# REV-U4-TEXT-SPELLING-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Critical list covered on the
real product (Unit 4 dump FONT bodies, locked Unit 3 spec reference,
re-run from a scratch copy; no Blender/spec/pins/delivery touched).

## Covered

- Known-bad re-run diff-empty (`known-bad-rerun.log`): misspelt and
  transposed boat, unknown title word, misspelt axis name+body
  FAIL-SPELLING; wrong-case axis, CAPS boat, trailing space, empty
  body, decimal readout, lowercase terminal FAIL; nonstring
  FAIL-NONSTRING; synonym label/caption near-miss named; extra
  axis/boat members judged PASS; locked Unit 3 spec bodies 80
  PASS 80, all through classify()+judge() together.
- Live re-run diff-empty (`run-rerun.log`, texts.csv byte-identical):
  census keys 1516 = judged FONT 193 + named unjudged non-FONT
  1323, texty near-miss 38 named; classes prop 76, readout 38,
  boat 37, title 20, axis 16, terminal 4, sign 2; verdicts
  PASS 193, drawn PASS 160, never-drawn PASS 33 (sign 2, title 20,
  boat 11); distinct bodies 69; variant groups 1 (ENGLISH title
  beside spaced cover print); readout formats punctuation 22,
  single-digit 14, zero-padded-pair 2; boat bodies exactly kit
  BOATS (missing/extra none), axis bodies exactly the standard
  list; boat/axis-word non-FONT keys 359 named unjudged.
- Census re-derived (`census.py`/`census.log`): CSV rows 193 match
  the dump FONT key set exactly; exact name/body mismatches 0 in
  readout/axis/boat/terminal/prop/sign (.001 stripped; title
  First-numbers digit list is the one named exception); vocabulary
  53, every token a correctly spelt film word or single letter.
  Decisions (1)–(4) verified in U4-GEN-INPUTS task text; its
  depends_on includes the audit.
- Reviewer unseen plants: Tag/Heading/Glyph synonym names
  near-miss named; spaced boat "house boat" FAIL-SPELLING;
  synonym glyph/type/font/name non-FONT census count_outside 0.

## Archive (3 rows, lesson folded into worker_research same hour)

1. Name/body agreement is judged only for axis/boat/terminal:
   readout wrong digit (Ink | 6 body "7"), title word swap,
   prop wrong letter, cover swap, sign word order and
   single-letter title plants all PASS — live exact mismatches 0
   in every class, so no wrong body reaches GEN from this audit;
   a/b/c absent. GEN check must state agreement per class.
2. Reference spelling is self-judged: vocabulary is built partly
   from the locked Unit 3 spec bodies it then passes (80 PASS 80
   cannot fail spelling), and Unit 3 source-dump bodies also enter
   the vocabulary — live vocabulary 53 inspected, all correctly
   spelt, and Unit 4 bodies are judged against pre-Unit-4 sources;
   conclusions unchanged.
3. Declared readout format set is wider than live Unit 4 readout
   (circa-year, digit-list-ellipsis, bracketed-digit,
   unicode-minus-digit plants PASS; live readout formats only
   punctuation/single-digit/zero-padded-pair) — consumer decision
   (3) keeps formats in "the declared set" without naming which;
   no live row uses the extra forms.

Named limits accepted on builder evidence: vocabulary membership
not a general dictionary (new word flags for declaration by
design), glyph legibility font/label scope, static dump body
(mid-span body animation unseen), boat/axis words in 359 non-FONT
key names named unjudged.
