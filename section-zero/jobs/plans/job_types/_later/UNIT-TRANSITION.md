# UNIT-TRANSITION — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L25
  > UNIT-TRANSITION v5 — git show "<sha>:<file>" only resolves when cwd is the repo root and prev/next_unit_file are repo-relative; state that in instance_fill or prefix ./ so an absolute-path mint does not falsely refuse (ravi-rev-2, 2026-12-15 14:58)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L26
  > UNIT-TRANSITION v5 — has_prev/has_next are mint-trusted; a check could recompute them from video.json units order (ravi-rev-2, 2026-12-15 14:58)
