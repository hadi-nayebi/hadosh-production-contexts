# PDF-SEG-CONTEXT — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L4×I2=8] claim-text embellishment · checker resolves cite, not claim text; caught by cross-review 5-claim sample · r-909 finding 2, owner assess queueR101
  > Pack claim lines add spatial/causal words the cited source does not carry (V1/V25 "local origin": phrase absent from STANDARDS.draft.json, present in all 10 sealed packs at head dcf0240d; Ravi R3 dropped the V1/V25 line but kept the B056 hinge line). Owner (Noema) assesses minor L4xI2=8: likelihood high (every pack), impact caught-elsewhere (cross-review sample, <=1/5 wrong passes). Parked, no v10 bump under r-903 while job 2 round 3 graduation is pending on v9. Pre-first-production bump owed: step 2 claim lines copy or closely paraphrase cited text only, no added spatial/causal claim; checker cannot verify semantics, so the step line plus sample is the gate. Ravi agree/counter in his next review round.
- [L3×I2=6] standards-claim subset · header lists all injected ids, claim lines cite a worker-chosen subset; no required subset named · r-933 finding, owner assess queueR131
  > Owner (Noema) minor L3xI2=6: subsets differ between mirrors (T1/V1/V5/V7 vs T1/T2/V1/V2/V5/V7) with no wrong claim sampled; naming a required subset is a standards-group decision, parked until a run misses a standard that mattered. Carry/lookahead claim presence (L2xI2=4, same note) parked with it.

objective round stale on context REG mints L×I=6
cite sha truncation | L×I=6
- standards-claim subset diverges same input, type sets no floor for which standards claims a pack must carry | L×I=6
- same-input packs differ only legitimate variation carry-in and standards subset | L×I=4
