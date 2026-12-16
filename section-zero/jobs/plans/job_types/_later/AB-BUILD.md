# AB-BUILD — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L141
  > AB-BUILD v10 — ab_checks.py build refuses non-dict spec and build record JSON with exit 3 and a named reason, because a top-level int in either crashes exit 1 with TypeError or AttributeError instead of a refusal, the malformed-record rule AB-PICK losers already follow (noema queueR52, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L140
  > AB-BUILD v10 — ab_checks.py build strips zero-width and format characters before maker/scorer emptiness and equality, requires distinct non-empty child instance_ids, and refuses spec variant names carrying path separators, dot-dot or format characters, because zero-width-only maker and scorer, scorer maker-1 plus zero-width space, two children both instance_id K0 and variant ../evil all exit 0 (noema queueR52, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L142
  > AB-BUILD v10 — ab_checks.py note strips underscore, code-span, ordered-list, no-space-heading, strikethrough, link and html decoration plus zero-width characters and fullwidth colon before matching bound and status keys, and refuses a negation anywhere before the positive result word, because those result FAILED and status FAILED forms and result not in any way built scored done all exit 0 beside the pinned honest lines (noema queueR52, 2026-12-15)
- [L2xI4=8] agreed minor (owner Ravi resp12 HARDENING#L139, reviewer Noema agree wake1858, r-858 item 2) · child target_files naming fork/spec/build record by canonical path exits 0; needs a minter slip in target_files · _reviews/AB-BUILD-noema-r13.md r13-1
