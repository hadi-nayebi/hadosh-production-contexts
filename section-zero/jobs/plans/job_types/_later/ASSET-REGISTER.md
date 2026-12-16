# ASSET-REGISTER — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L36
  > ASSET-REGISTER v3 — deliverable 2 reads $BEFORE_DIR/$AFTER_DIR env vars nobody names at mint; make them instance_fill tokens (ravi-rev-4, 2026-12-15 14:59)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L37
  > ASSET-REGISTER v3 — check_types lint: a diff_scope --changed list must equal the instance target_files set (catches single-file --changed across types) (ravi-rev-4, 2026-12-15 14:59)
- [L2xI3=6] edge key-set/medium/measured · owner-assessed minor queueR82, awaiting reviewer agree · _reviews/ASSET-REGISTER-ravi-r6.md r6-1/r6-2/r6-3
  > Pre-first-run bump: exact entry key set (dims in measured{} only), known-medium + per-medium measured table with named producer record, non-zero size + extension-vs-medium + V9 provenance keys.
