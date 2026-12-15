# JSON-REVIEW — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L181
  > JSON-REVIEW v6 — json_review_check verdict binds every defect path to the scene and beat it names, refusing a pointer pinpointing neither a scenes nor a beats element (or requiring scene=none beat=none for a unit-level path), and refuses leading-zero pointer indexes and duplicate defect lines (r7 holes; defect path=/unit/id re-planted queueR55 exit 0) (queueR55, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L183
  > JSON-REVIEW v6 — json_review_check note refuses a negation anywhere before the reviewing verb including hardly, barely, did-not-happen and curly-apostrophe contractions while keeping no-defects-found honest (r7 holes; result review was not in any way done today re-planted queueR55 exit 0) (queueR55, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L184
  > JSON-REVIEW v6 — json_review_check claim refuses non-canonical registry identity in every form, stripping zero-width/format characters and surrounding whitespace before type_id, scope.unit, worker, claimed_by, maker_run and chain_makers comparison, refusing non-string type_id or non-mapping scope with a named reason instead of hiding the maker or crashing (r7 holes, trailing-space/zero-width/integer type_id, bare-string scope, zero-width scope.unit and worker identity passed exit 0, list type_id crashed exit 1) (queueR55, 2026-12-15)
