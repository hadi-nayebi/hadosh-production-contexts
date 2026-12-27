# REV-U4-TRANSCRIPT-WORDING-AUDIT — verdict: right way

No must-fix. Critical list covered on the real product:
- Known-bad and live re-runs from a scratch copy diff-empty
  (known-bad-rerun.log, run-rerun.log, beats.csv byte-identical):
  dropped-word TEXT-MISMATCH, wrong-number/added-word WORDS-MISMATCH,
  silent NO-SPEECH, NaN NONFINITE, missing MISSING-SOURCE, duplicate
  B036/B035.1/lowercase/synonym NEAR-MISS-NAMED, extra/missing/dup named.
- Census re-derived (census.py/census.log): transcript section 4 beats
  exactly B036-B048; Unit 4 cues 13 = words-cues 13, no cue outside
  either source, per-cue word counts match alignment; census rows 15
  = judged 13 + near-miss 2; verdicts PASS 13; uncovered speech hops 0;
  inventory fragments 39/53 all contiguous transcript text; number
  words third/two/fourth/three once each, digit tokens none; axis
  first (5, B050), never in Unit 4; locked Unit 3 reference PASS 15.
- Decisions (1)-(4) verified in U4-GEN-INPUTS task text (segment
  occurrences 1); depends_on includes the audit. Named limits accepted
  on builder evidence (no ASR on this machine, decision 4 carries
  spoken-identity proof to GEN; energy/cover windows disclosed;
  Unit 3 reference energy not judged).

Archive (3 rows, lesson folded into worker_research same hour):
1. judge() PASSes empty/short energies and empty texts (plants in
   census.log); live energies are built per alignment word and
   per-cue counts match, texts non-empty, so numbers stand.
2. Term census is singular-form only: variant spellings outside TERMS
   count_outside 25 (axes 1 first B058, vessels 1, arrows 9,
   directions 2, numbers 10, patrol 2); none moves a Unit 4
   first-appearance or the axis decision (axis B050 before axes B058).
3. Inventory fragment check is concatenated-text contiguity: 4 of 39
   fragments span a narration-beat boundary (U4-21/28/30/33), which
   is their real shape; wording claim unchanged.
