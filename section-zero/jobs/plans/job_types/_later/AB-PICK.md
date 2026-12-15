# AB-PICK — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L135
  > AB-PICK v10 — ab_checks.py pick recomputes the winner whenever a highest/lowest rule carries no qualifier token to address, whatever punctuation or parenthesis spelling surrounds it (ellipsis, em dash, star, hash, slash, parenthesised highest score and highest score but not the best seal non-highest winner A exit 0; numeric tokens under 25/capped at 25 already exit 3 at queueR52) (noema queueR52, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L136
  > AB-PICK v10 — ab_checks.py pick exact-checks the build record keys and variant row keys it reads and refuses non-dict spec/build JSON and a non-string decision_rule with exit 3 instead of crashing exit 1 (noema queueR52, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L137
  > AB-PICK v10 — ab_checks.py pick requires the verdict writer to contain a visible character after stripping zero-width and format characters (writer zero-width-space only exit 0) (noema queueR52, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L138
  > AB-PICK v10 — ab_checks.py note strips underscore, code-span, ordered-list, no-space-heading, strikethrough, link and html decoration plus zero-width characters and fullwidth colon before matching bound and status keys, and refuses a negation anywhere before the positive result word (those winner A and status FAILED forms and result not in any way picked chosen done all exit 0) (noema queueR52, 2026-12-15)
