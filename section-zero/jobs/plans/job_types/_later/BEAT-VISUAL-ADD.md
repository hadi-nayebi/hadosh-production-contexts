# BEAT-VISUAL-ADD — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L179
  > BEAT-VISUAL-ADD v8 — visual_checks.py std_values refuses a duplicate std name in the visual/structure groups even when one row's value is non-numeric, bool or missing (lead-in 0.1 beside a second lead-in row valued banana, true or absent passes element exit 0, re-planted queueR55) (queueR55, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L227
  > visual_checks std_values counts a row by key before id: a second row {"id":"lead-in","key":"other-name","value":0.5} beside lead-in 0.1 passes element exit 0, so a duplicate id masked by a distinct key is not counted; a padded duplicate name "lead-in " valued -9999 also passes element exit 0 as an unused distinct name.
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L180
  > BEAT-VISUAL-ADD v8 — visual_checks.py note key scan catches zero-width and BOM key forms, link-reference and bare-table key lines and bold/heading plain FAILED lines, and the result scan refuses the unsuccessfully adverb of the named unsuccessful phrasing (res<zwsp>ult: FAILED, asset<zwsp>: asset-9, BOM result: FAILED, [result]: FAILED, result | FAILED, ## FAILED and a sole result visual layer added unsuccessfully all exit 0 beside the bound values, re-planted queueR55) (queueR55, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L225
  > visual_checks note invisible-character strip covers U+200B-U+200D, U+2060, U+FEFF and U+00AD only: a duplicate result: FAILED key line spelled with U+2064, U+FE0F, U+034F or U+180E inside "result" passes note exit 0 beside the bound values, while the zero-width and BOM forms from r8 exit 1.
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L226
  > visual_checks note plain-failure scan misses further spellings: blockquote "> FAILED", underscore-bold "__FAILED__" (the trailing underscore defeats the word-boundary), fullwidth FAILED, and an HTML-comment result: FAILED line all pass note exit 0, while **FAILED** and ## FAILED exit 1.
