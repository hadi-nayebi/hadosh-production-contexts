# Why first builds fail review — shortcut verdicts since 12:00 EST, Dec 25, 2026

Job RS-FIRST-ROUND-CAUSES (research, H153/H154). Hadi 18:02: doing it once
without redo is the win; improve so work needs little redo and is fast enough.

## Census (measured from jobs.json; redo RS-FIRST-ROUND-CAUSES-2)

- Cutoff stated: finished_at 12:00–18:01 EST Dec 25, 2026, parsing BOTH epoch-float
  and ISO finished_at spellings; type `review` and REV- rows excluded (the verdict
  is copied onto them, counting both double-counts). Round 1 claimed 36 by parsing
  ISO only — it dropped 8 epoch-timestamped jobs and included AUDIT-U3-METHOD
  (type review). Corrected census: **43** (REV-RS-FIRST-ROUND-CAUSES recount).
- 22 are first rounds; 21 are redo rounds (numeric suffix) failing again — the
  redo brief fixed the named hole and review found the next one in the same class.
- Evidence quality: 19 holes are quoted in the job's review_note; for the other 24
  no review_note was recorded on the build and the hole had to be read from the
  redo job's task or the review job's evidence. That gap itself hides causes
  from the next builder.
- Self-check: script parses the table below and asserts its job set equals the
  census set recomputed from jobs.json (43 = 43, no missing, no extra).

## Classes (primary hole per job; counts sum to 43)

| Class | Count | What it is |
|---|---|---|
| A missed spelling/shape | 17 | Enumeration over an open vocabulary misses a plain spelling/shape (alias, getattr, %-fold, epoch time, huge int, mixed known+unknown words, live process shapes) |
| B twin point / not wired to consumer | 8 | Two predicates/consumers disagree, or the merge/fix is not adopted by the real consumer (render identity x3, gated_ready vs validate, staging copies still read) |
| E scope incomplete vs consumer | 10 | Claimed coverage omits fields the consumer reads (camera intrinsics, basis norms, audio signature, manifest inputs, head dims) |
| C false claim / unverified number | 4 | Docstring/summary/count asserts what code or source does not (longest still, fixed-in-rebuild, keyword audit counts, hand-flagged count) |
| D empty evidence passes | 4 | Degenerate input silently succeeds (best=0 still, NaN camera 'still', cover-nothing manifest) |

## Every job, classified

| Job | Class | Hole |
|---|---|---|
| U2-COMPARE-SET-INSTANCE | E | basis norms/direction + both-dump enumeration unjudged |
| U2-COMPARE-CAMERA-FILTER | E | GEN intrinsics/res/shift/clip unjudged, FIX1 fallback |
| SYS-REDO-CHAIN-REVIEW-TYPE | A | exemption spellings not tied to verdict-copy mechanism |
| GATE-U2-GEN | E | compare proof not bound to dump/blend by hash; provenance + presence coverage unjudged |
| GATE-U2-GEN-2 | E | compare contract identity + FIX1 provenance still unpinned |
| SYS-KNOWN-BAD-CATALOGUE | A | silent site cap; crashed mutants pass; verdict spellings unenumerated |
| SYS-KNOWN-BAD-CATALOGUE-2 | A | dotted-key mutant label collisions; malformed allow containers crash unnamed |
| GATE-U2-GEN-3 | A | malformed channels/compare shapes crash unnamed instead of failing by name |
| U2-COMPARE-2 | E | fade control sz_fade holds before/after span unjudged |
| U2-COMPARE-CAMERA-FILTER-2 | E | camera fields still incomplete vs consumer |
| SYS-RENDER-ADMISSION-DEPS | A | render/gate identity grammar vs live id spellings |
| SYS-DAILIES-TRIGGER | A | parity/finite/preview-id shapes |
| SYS-DAILIES-TRIGGER-2 | A | duplicate/out-of-range/bool/nonfinite parity shapes |
| SYS-WRANGLER-ESTIMATE-BIND | A | huge streak bypasses hysteresis/crashes; corrupt promises file reads silent |
| SYS-ESTIMATE-DONE-PROMISE | A | huge-int told_finish OverflowError |
| SYS-PREVIEW-ESTIMATE-PASS | D | invalid/missing odd_last_t falls back to last_frame_t and judges anyway (docstring said never) |
| SYS-CONSTRAINT-STRIP-STR | B | headline fallback kind filter disagrees with meaning filter |
| SYS-CONTENTION-ATTRIB | A | live worker process shapes unclassified |
| CHUNK-MAP | E | boundary parity vs draft consumer grid |
| SYS-DRAFT-POLICY | B | ESTOPEN/render identity twin predicates disagree |
| U3-SPEC-SKELETON-3 | E | audio signature/pauses/gain fields incomplete |
| CHUNK-MAP-2 | B | overrides not bound to footage measured on (stale source) |
| DRAFT-PRESET-3 | E | chunk manifest input set incomplete |
| SYS-DRAFT-POLICY-2 | B | render identity two tests disagree; stale 15fps text |
| SYS-DRAFT-POLICY-3 | B | one-identity wiring incomplete across consumers |
| SYS-CLAIMPROOF-QUALITY-U3-2 | A | epoch finished_at silently dropped from census |
| U3-KIT-STAGING-6 | E | world head dims not tied to spec expected_head |
| SYS-CI-GREEN-U3 | A | gate type/marker half untested; oracle borrows helpers |
| SYS-DEBT-DUPLICATE | B | drift r_ledger twin point still reads duplicate as debt |
| SYS-CLAIMPROOF-QUALITY-U3-3 | C | G2 rule written, never applied; count hand-flagged |
| SYS-CI-GREEN-U3-2 | A | mixed known+unknown type words; glued id spellings |
| U3-KIT-STAGING-7 | A | alias/getattr/dict-dispatch evades entry-point scanner |
| U3-CHUNK-STILLS | D | best count 0 / no camera silently picks still |
| U3-KIT-STAGING-8 | A | %-fold/f-string fold + prefilter skip |
| U3-CHUNK-STILLS-2 | D | NaN/inf camera matrix reads 'still' |
| SYS-CI-GREEN-U3-3 | A | film_gate near-miss markers; open type vocabulary |
| SYS-CLAIM-GATE-ENUM-SOURCE | D | cover-nothing manifest passes; substring case-ids |
| U3-TASTE-QUESTIONS | C | 'longest still' false vs own Q5 |
| KIT-MERGE-STAGING | B | merge not adopted: consumers still read staging copies |
| SYS-REWORK-GATE-VOCAB-FIX | B | gated_ready vs validate disagree; docstring false |
| U3-SCREENSHOT-TRACE | C | G1 fix wrong vs standard; G4 numbers wrong |
| U3-SCREENSHOT-TRACE-2 | C | summary overclaims/wrong screenshots/early-late |
| KIT-MERGE-STAGING-2 | A | staging-import scanner misses plain spellings |

## Cheapest self-probe per class (run before code-done, minutes not rounds)

- A: mutate your own classifier/scanner with 10 spellings you did NOT write the
  code for (alias, getattr+concat, %-format, f-string, tuple-assign, epoch vs ISO,
  bool, huge int, mixed known+unknown, glued prefix). Any survivor = not done.
  Better: close the vocabulary at the source (validate refuses off-list values),
  then the enumeration is finite — SYS-CI-GREEN-U3-3 rescope direction.
- B: grep every consumer of the thing you changed (predicate name, module, file)
  and run ONE disagreeing input through each pair; assert same answer. A merge is
  done only when grep shows no consumer reading the old copy.
- E: derive the field list from the consumer (AST/grep of reads), never from
  memory; diff claimed-covered vs consumer-reads; every gap is covered or named
  out of scope with evidence.
- C: re-derive every number/superlative in your summary from its source by script
  (longest, count, tally) and check each docstring sentence against a probe;
  delete any sentence you cannot point at code/data for.
- D: feed the empty/zero/NaN/missing case first; it must refuse by name. If it
  returns a plausible-looking answer, that is the bug review will find.

## Builder-brief checklist (8 lines, paste into every brief)

1. Enumerate the class from the consumer/source, not from memory; state boundary.
2. Mutate your own check with 10 unseen spellings/shapes; survivors named or fixed.
3. Grep all consumers/twin points; one disagreeing input, same answer everywhere.
4. Empty/zero/NaN/missing/huge inputs refuse by name, never plausible output.
5. Every number and superlative re-derived by script from its source.
6. Docstring/summary sentences each point at code or data; delete the rest.
7. Live-data census: run on the real register/scene shape, count what you touched.
8. State what you did NOT cover; a named limit is a flag, a silent one is a shortcut.

## Reading for Ravi

The dominant failure is not effort or honesty: builders test the shapes they
thought of, reviewers test the next shape. Classes A+B+E = 35/43 are all
"claim wider than enumeration". The fix that compounds is upstream: briefs carry
the reviewer's probe list (checklist above) and vocabularies close at the source,
so first rounds enumerate a finite class. Redo rounds failing again (21/43) show
narrow redo briefs must re-run the whole class probe, not only the named hole.
