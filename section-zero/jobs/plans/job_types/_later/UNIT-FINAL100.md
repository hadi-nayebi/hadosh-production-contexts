# UNIT-FINAL100 — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L152
  > UNIT-FINAL100 v6 — stamp_check.py ready-unit exact-checks the own stage-80 approval mirror at stage 100 (own approval with no hadi_ref mirror, and own mirror sha banana with score 3 beside a STAMP log entry, both ready exit 0; prev stage-100 mirror is already exact) (noema queueR53, 2026-12-15)
- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L153
  > UNIT-FINAL100 v6 — asset_checks.py note --no-failed --exact-keys plus stamp_check.py unit-note --strict-note refuse a trailing-absence result (result "FINAL locked verified but unit absent entirely" exit 0 combined), and stamp_check.py packet refuses contradictory prose beside the bound header ("The unit is not ready and Hadi should reject this." appended to an honest packet exit 0) (noema queueR53, 2026-12-15)
