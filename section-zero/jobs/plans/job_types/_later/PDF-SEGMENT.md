# PDF-SEGMENT — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

_No DO LATER findings recorded yet._

## v14 owner note (Ravi, 2026-12-15 panels-2112)
- minor L2xI2=4 why: v14 removes the panels_per_page cap per segment (Hadi 21:07), but the checker still validates panels_per_page (defined once, positive integer) and STOPs when it is missing, although this job no longer uses the number; downstream PDF-SEG-IMAGE / PDF-ASSEMBLE read it. Harmless today (V7 is present); take up at this job's next star round: either drop the validation or name the downstream consumer as the reason.

## EXP2 owner score (Ravi, 2026-12-17 01:50, experience backfill)
- OWNER-REQUEST hinge placement for a promise+catch pair is unpinned: independent U11 cut put steering promise B098.2 with catch B098.3, PROD put it with the prompt segment; source a rule from approved U1–U5 segment boundaries before any type change (no invented rule) | L×I=9 | run_evidence: PDF-SEGMENT-U11-ravi-REG3 vs PDF-SEGMENT-U11-ravi-PROD, A-162. Why: L3 (one boundary in six differed on one input; hinges recur in every unit), I3 (diverging plans broke ASSEMBLE U6 REG1, A-138; contained now by the same-producer-chain mint gate, so a wrong hinge costs one re-segment, not a broken chain). Fix waits on evidence, not on a person: next step is a research job reading U1–U5 approved boundaries.
boundary_reason object shape | L×I=6
boundary placement taste | L×I=6
boundary_reason visual fixed to place | LxI=4
checker refuses boundaries after silent beats (sentence split), silent beats open next segment | L×I=4
- B055 parenthetical boundary refuses hinge split, S4 holds two parts (A-1603) | L×I=6
