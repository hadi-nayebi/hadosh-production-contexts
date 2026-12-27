# REV-U4-PAUSE-RETIME-AUDIT — verdict: shortcut

Evidence re-derived, not copied: known-bad re-run PASS (planted sentence
2.00 s OVER, controls OK); audit re-run diff-empty vs run.log and
pauses.csv (23 rows); beat texts B036-B048 and U3 endings B021-B035
checked against Transcript.md; bounds match section_zero_standards
pause ceiling (sentence 0.7-0.95, idea 1.1-1.5, rhetorical ~1.6).
Census/plants: census.py + census.log beside this file.

## Covered right way
- Over-bound list stands: B036->B037 1.81 s idea, B039->B040 1.65 s
  rhetorical, B044->B045 1.71 s rhetorical threshold-sensitive
  (1.59 s stricter), B047 intra 1.62 s rhetorical = U4-47 call owed
  to Hadi with +28 f retime silence named. All four in U4-GEN-INPUTS
  task text; depends_on includes the audit.
- Beat boundary = idea, question-ending = rhetorical, phrase unjudged
  are named assignments; sensitivity.log shows marginal OVERs.
- U3 reference measured honestly: inter-take OVER 8, OK 4, UNDER 3;
  consumer says do not cite U3 precedent. Claim_proof reference
  "locked Unit 3 pause set passes" is false and reported as such.

## Must-fix (c: feeds wrong data into U4-GEN-INPUTS)
Intra-beat classification uses a 0.40 s duration floor
(audit.py: gap >= 0.40 and k-th boundary -> sentence, else phrase),
so short sentence pauses are labelled phrase/UNJUDGED:
- B037 second gap 0.37 s: beat has 0 commas, 2 sentence boundaries,
  2 intra gaps — both are sentence boundaries; row 4 says phrase.
- B044 gap 0.39 s: 0 commas, 1 boundary, 1 gap — sentence; row 14
  says phrase.
- B045 second gap 0.39 s: segment durations match the 3 sentences;
  row 17 says phrase.
True kinds: sentence 7, phrase 3, idea 9, rhetorical 4; verdicts
OVER 4, OK 4, UNDER 12, UNJUDGED-phrase 3 (claimed sentence 4,
phrase 6, UNDER 9, UNJUDGED 6). README census, "counts match"
limit, and U4-GEN-INPUTS "intra-take sentence 0.40-0.46 s x4"
(should be 0.37-0.46 s x7) are wrong. Known-bad plants preset the
kind into judge() and never exercise classification — same shape as
REV-U4-LABEL-STANDARD-AUDIT.
Redo scope: classify intra gaps by boundary order/position in the
beat text (phrase only at a comma/clause), known-bad through
classify+judge including a planted short (0.37 s) sentence pause in
a no-comma beat, re-derive census/verdicts, correct README and the
U4-GEN-INPUTS consumer text in the same batch as code-done.
Birthplace: builder heuristic + judge-only known-bad; lesson folded
into worker_research census line same hour.

## Archive
- Unseen kind spellings ("section", "Sentence") crash judge() with
  KeyError, not refused by name; live census kinds outside claimed
  set = 0 (census.log), kinds are internal, no consumer reads them.
- Gaps under 0.20 s are not rows (B043 sentence boundary among
  them): census floor named in README; no over-bound pause can hide
  under 0.20 s, under-range only, same not-a-defect class.
