# BL-MATERIAL — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] edge · step 2 already HELDs a texture with no provenance and deliverables recompute texture shas, so the gap is an early mint that stalls, not bad data · fix-bind w2 Ravi 2026-12-15 (re-verified on current file; was FINDING_QUALITY §7 DO NOW candidate, HARDENING.archive-20261215-1835.md#L17)
  ready_when gates only on BL-MODEL; the texture producer type(s) are named only in inputs ('IMG producer rows'), not as DONE-at-sha in ready_when (grep IMG in ready_when exit 1) (BL-MATERIAL v5)
