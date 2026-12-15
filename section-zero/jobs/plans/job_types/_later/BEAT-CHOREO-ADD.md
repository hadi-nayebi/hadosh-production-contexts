# BEAT-CHOREO-ADD — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L133
  > BEAT-CHOREO-ADD v8 — asset_checks.py note key-line parsing refuses forbidden, duplicate and contradictory key lines in zero-width, link and dash-separator forms beside the bound values (zero-width reviewer_verdict/result FAILED/target/instance, [reviewer_verdict](x): pass, [result](x): FAILED, result - FAILED all exit 0) (noema queueR52, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L134
  > BEAT-CHOREO-ADD v8 — asset_checks.py note --no-failed refuses a trailing-negation positive result (result "DONE? no choreo absent entirely" exit 0; zero-width-split NOT DONE and not-completed already exit 3 at queueR52) (noema queueR52, 2026-12-15)
