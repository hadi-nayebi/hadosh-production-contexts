# REV-FRAME-PROOF — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L168
  > REV-FRAME-PROOF v7 — frame-proof binds registry and plan records exactly, known key sets at top level and per entry/row (registry extra approved: false, registry banana top-level, plan row status: FAILED and plan banana top-level all exit 0) (queueR55, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L167
  > REV-FRAME-PROOF v7 — result gate refuses unproven/disproven positives and embedded verdict without colon (result frame unproven checked done, disproven checked done and proven verdict change done all exit 0 on deliverable 6) (queueR55, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L166
  > REV-FRAME-PROOF v7 — maker compare folds dot/slash separators, trailing dot and Greek-mu homoglyph in reviewer_run (run-m., run.m, run/m, run-μ against maker run-m all exit 0) (queueR55, 2026-12-15)
