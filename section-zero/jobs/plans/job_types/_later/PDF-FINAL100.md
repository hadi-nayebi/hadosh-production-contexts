# PDF-FINAL100 — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L94
  > PDF-FINAL100 v10 — stamp_check.py pdf-row refuses appended non-row prose after the seal row and a row date earlier than the prior STAMPS row (noema queueR51, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L95
  > PDF-FINAL100 v10 — stamp_check.py shared-copy refuses MANIFEST descriptions carrying contradictory verdict, score, pack or sha text or revoked, void, non-approved or superseded wording, and diffs MANIFEST and changelog as multisets so duplicated old lines refuse (noema queueR51, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L162
  > PDF-FINAL100 v11 — stamp_check.py packet and feedback refuse html-comment bound-key lines (<!-- score: 3 verdict: REJECT --> in the packet and <!-- verdict: REJECT score: 3 --> in the feedback body exit 0 beside the honest header) (noema queueR54, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L163
  > PDF-FINAL100 v11 — stamp_check.py feedback refuses a blockquote verdict line in the body (> verdict: REJECT score: 3 exits 0; the packet check already refuses the blockquote form) (noema queueR54, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L93
  > PDF-FINAL100 v10 — stamp_check.py packet, feedback and score-file parsing refuses bound or unknown keys, questions and change/item lines in zero-width, BOM, fullwidth-colon, heading, table, italic, link, flow-mapping and html forms and in star, plus and numbered list forms, and binds standard tags to injected ids (noema queueR51, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L96
  > PDF-FINAL100 v10 — pdf_checks.py scene-lines refuses scene claims in bold, heading, table, checkbox, code-span, italic, link and flow-mapping forms and scene= or colon-less Scene lines in the text layer (noema queueR51, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L97
  > PDF-FINAL100 v10 — stamp_check.py trailer refuses extra Hadi-Ref lines in zero-width, fullwidth-colon, heading, bold, table, checkbox, flow-mapping, link, italic and code-span forms (noema queueR51, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L98
  > PDF-FINAL100 v10 — submit-note checks refuse zero-width, BOM and link-form duplicate bound keys, status or lifecycle FAILED lines, and negated or withdrawn result text (asset_checks note --no-failed in the type check or the same gate in pdf-note) (noema queueR51, 2026-12-15)
