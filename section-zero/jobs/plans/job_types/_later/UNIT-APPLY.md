# UNIT-APPLY — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L47
  > UNIT-APPLY v5 — pointer and pointer_path are separate mint tokens never checked to name the same location; a check could derive pointer_path from pointer (ravi-rev-2, 2026-12-15 15:01)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L65
  > UNIT-APPLY: before_file not bound to source_sha (json_checks before-at-sha unused); pointer vs pointer_path consistency mint-trusted; diff_scope without --leaf widens below parent.
- [L2×I2=4] wording · Failure says Kill at 10 min, front matter kill_at_minutes 20 (estimate 6); only an overrun worker reading the body self-kills early; fixbind-w1 2026-12-15 · _plan_jobs/HARDENING.archive-20261215-1835.md#L46
  > UNIT-APPLY v5 — Failure section says "Kill at 10 min" while front matter kill_at_minutes is 20; align (ravi-rev-2, 2026-12-15 15:01)
