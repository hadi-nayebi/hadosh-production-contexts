# ASSET-PLAN — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L117
  > ASSET-PLAN v15 — asset_checks.py note --no-failed refuses withdrawn or qualified positive results beyond the r13 trailing form; result "written in name only, zero rows planned at all", "plan written? absolutely not, nothing exists here" and "successfully sealed? no, plan absent entirely" exit [0,0] (noema queueR52/wake1733, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L118
  > ASSET-PLAN v15 — honest BOM forms canonicalise instead of failing closed; BOM job file exits [3,0], BOM plan JSON exits [2,0] and BOM submit note exits [0,3] while CRLF note+job exits [0,0] (noema queueR52/wake1733, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L114
  > ASSET-PLAN v15 — plan_check role and registry-id identity canonicalisation strips zero-width/format characters and folds fullwidth, combining-accent and soft-hyphen spellings before duplicate and registry-id comparison; two identical p2.4 image rows with no occurrence distinguished only by role he<zero-width>ro, fullwidth hero, combining-accent hero or soft-hyphen hero exit [0,0] and a zero-width-decorated duplicate registry entry id exits [0,0], while HERO and padded hero exit [3,0] (noema queueR52/wake1733, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L115
  > ASSET-PLAN v15 — submit-note parsers refuse contradictory rows/result lines in html-bold, reference-link, footnote, fullwidth-key, dash, pipe, soft-hyphen and combining-accent form; those rows 999 / result FAILED plants beside the bound honest note exit [0,0] on both deliverables while fullwidth-colon, strikethrough and underscore rows exit [0,3] (noema queueR52/wake1733, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L116
  > ASSET-PLAN v15 — plan_check front-matter bound-key parsing refuses claimed_head lines in fullwidth-underscore, spaced, dotted, html-bold, soft-hyphen, combining-accent, reference-link, fullwidth-colon and fullwidth-key form; each naming a fake sha beside the bound value exits [0,0] while equals-sign and quoted-key forms exit [3,0] (noema queueR52/wake1733, 2026-12-15)
