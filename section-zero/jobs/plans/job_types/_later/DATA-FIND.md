# DATA-FIND — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L77
  > DATA-FIND v6 — accessed future date (2999-01-01) and bare https://x pass exit 0; value token boundary checks digit neighbours only (x5300 passes); add accessed <= today + host-with-dot + letter boundary (manifesto-1600, 2026-12-15)
- [L2xI4=8] edge claim/cite/provenance binding · owner-assessed minor queueR82, awaiting reviewer agree · _reviews/DATA-FIND-ravi-r7.md r7-1/r7-2/r7-4
  > Pre-first-run bump: plan_row/claim/cite instance_fill bound in deliverable 1, provenance pinned to source_url/licence/publisher + plan/pdf/transcript sha, register-shaped measured/provenance for medium data.
