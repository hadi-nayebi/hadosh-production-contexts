# OPS-SELF-MAINT — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L75
  > OPS-SELF-MAINT v4 — RAVI_MISTAKES.md seen-column holds values like "3+", not exact counts; ledger needs a numeric count column for the recurrence bind (ravi-rev-4, 2026-12-15 15:06)
- [L2×I3=6] weak proof · step 3 states the rule explicitly; a stale superseded line misleads later runs but gated checks still catch bad data · fix-bind w2 Ravi 2026-12-15 (re-verified on current file; was FINDING_QUALITY §7 DO NOW candidate, HARDENING.archive-20261215-1835.md#L74)
  record carries no producer kind, so 'removed[] non-empty for a superseding ruling' is step prose only; planted maint record with removed [] and a superseding producer_ref passes the jq + grep part (exit 0) (OPS-SELF-MAINT v5)
