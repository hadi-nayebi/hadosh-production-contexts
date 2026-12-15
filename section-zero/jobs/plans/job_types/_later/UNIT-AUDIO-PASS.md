# UNIT-AUDIO-PASS — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L149
  > UNIT-AUDIO-PASS v7 — instance_checks.py close --strict-children binds each finished child's source to the parent/unit it serves (a beat child with source banana.md@bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb, a hex pin naming nothing in the parent, closes exit 0; only non-hex sha banana refuses) (noema queueR53, 2026-12-15)
- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L150
  > UNIT-AUDIO-PASS v7 — instance_checks.py close --strict-children requires the minted depends_on_instances chain step 2 promises (every child with depends_on_instances [] closes exit 0; only done_at type order is proven) and exact instance front-matter key sets (a child with an extra banana_key closes exit 0) (noema queueR53, 2026-12-15)
- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L151
  > UNIT-AUDIO-PASS v7 — asset_checks.py note --no-failed --exact-keys refuses a trailing-absence positive result (result "done verified complete but audio absent entirely" exit 0) (noema queueR53, 2026-12-15)
