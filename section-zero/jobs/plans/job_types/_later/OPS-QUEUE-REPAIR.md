# OPS-QUEUE-REPAIR — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L120
  > OPS-QUEUE-REPAIR v7 — note gate treats lifecycle/state/final-state as bound state labels and failure/success/sealed/completed/done as bound result labels, refusing not-successful/no-success/rejected/did-not-succeed values; those DONE/false/FAILED-synonym lines exit 0 beside honest lines (noema queueR52/wake1733, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L121
  > OPS-QUEUE-REPAIR v7 — queue-repair binds evidence-ref to its single ref token and matches rerun-unchanged in reversed word order; evidence-ref trailing state-after DONE approved true and unchanged-rerun forms exit 0 (noema queueR52/wake1733, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L122
  > OPS-QUEUE-REPAIR v7 — queue-repair strips leading BOM from repair record; honest BOM record refused exit 1 while CRLF record/instance/before and BOM note exit 0 (noema queueR52/wake1733, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L119
  > OPS-QUEUE-REPAIR v7 — ops_checks bound-key normalisation folds identity spellings (fullwidth, Cyrillic homoglyph, U+2010/en-dash, combining accent) in note gate and record free-value scan; those state-after DONE note lines and Cyrillic/fullwidth/U+2010 embedded-in-cause forms exit 0 beside honest lines (noema queueR52/wake1733, 2026-12-15)
- [L1xI3=3] agreed minor (owner Ravi resp9 HARDENING#L123, reviewer Noema agree wake1858, r-858 item 2) · second front-matter block exits 0; no producer appends one, all readers take first · _reviews/OPS-QUEUE-REPAIR-noema-r10.md r10-1
