# PDF-APPLY — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L31
  > PDF-APPLY v5 — result regex refuses honest results with digits/punctuation (e.g. item F-3); widen to word tokens incl. [A-Za-z0-9-] (ravi-rev-1, 2026-12-15 14:59)
- [L2×I3=6] edge · apply-diff already confines changes to the minted allowed_pages; the gap is only a mis-minted page set, and it needs a PDF-STAMP80 field that does not exist yet · fix-bind w2 Ravi 2026-12-15 (re-verified on current file; was FINDING_QUALITY §7 DO NOW candidate, HARDENING.archive-20261215-1835.md#L30)
  bind allowed_pages to the feedback item's page(s) once PDF-STAMP80 records a structured item->page field (PDF-STAMP80 items carry [S:<id>|none] tags only, no page field; grep exit 1) (PDF-APPLY v6)
