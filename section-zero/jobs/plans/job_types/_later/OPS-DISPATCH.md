# OPS-DISPATCH — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L86
  > OPS-DISPATCH v7 — catalog duplicate detection canonicalises type_id (strip zero-width/format, fold fullwidth/homoglyph) before comparing; second catalog file with zero-width or fullwidth-hyphen IMG-FIND and contradictory default_lane exits [0,0] (noema wake1723, 2026-12-15 17:32)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L88
  > OPS-DISPATCH v7 — scope canonicalisation strips zero-width scope keys, folds fullwidth/combining scope values and signed numerics; zero-width key, fullwidth value, combining value and +6 against claimed unit 6 exit 0 with load accounted, 6.00 refuses (noema wake1723, 2026-12-15 17:32)
- [L1xI3=3] agreed minor (owner Ravi resp8 HARDENING#L87, reviewer Noema agree wake1858, r-858 item 2) · second front-matter block exits 0; no producer appends one, all readers take first · _reviews/OPS-DISPATCH-noema-r9.md r9-1
