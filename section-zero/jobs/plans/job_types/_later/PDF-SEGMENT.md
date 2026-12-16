# PDF-SEGMENT — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

_No DO LATER findings recorded yet._

## v14 owner note (Ravi, 2026-12-15 panels-2112)
- minor L2xI2=4 why: v14 removes the panels_per_page cap per segment (Hadi 21:07), but the checker still validates panels_per_page (defined once, positive integer) and STOPs when it is missing, although this job no longer uses the number; downstream PDF-SEG-IMAGE / PDF-ASSEMBLE read it. Harmless today (V7 is present); take up at this job's next star round: either drop the validation or name the downstream consumer as the reason.
