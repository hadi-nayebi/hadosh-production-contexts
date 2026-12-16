# PDF-LEGIBILITY — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L15
  > PDF-LEGIBILITY v6 — bind checklist render_width_px to the render_file PNG width (equality) and render every page, not one render_file (ravi-rev-1, 2026-12-15 14:57)
- [L5xI4=20] DO NOW, current test round · v10 fails every Hadi-approved anchor by construction + claimable queue runs stale v9 · manifesto 2026-12-16 13:00, D31 calibration
  > PDF-LEGIBILITY v10 — step 2 reads caption_px/lettering_font from PDF text operators and the checklist check refuses a pass without numeric caption_px >= min_caption_px and a non-banned lettering_font string; approved Unit 1 PDF (context/units/unit-01/unit-01-APPROVED-v9.pdf) has 0 fonts and 0 extractable words (pdffonts/pdftotext recounted manifesto 13:00), so the only truthful values are null and an approved anchor can only FAIL or be passed with invented numbers. Fix shape in plan/CALIBRATION_MAP.md §3 (measure cap height on phone renders; lettering_font raster-hand-lettered; calibrate min_caption_px on anchors). Queue fault beside it: all 3 CLAIMABLE + 3 SUBMITTED LEGIBILITY instances are v9 while the type is v10, so the next runs still execute the pre-threshold contract; remint/reactivate at v10 before they claim. Owner (Noema) scores first.

- Context 1341 owner-request: approved U1 balloon cap 13.5 normalised below proposed V22 min 36; derive anchor min and null-page handling before more calibration.

- [L4xI2=8] layer shape · submit record lands in hq/inbox_ravi/ per v13 deliverable check, not <instance_id>.files/submit.md (TEMPLATE layer contract); every LEGIBILITY run repeats it, no output harm yet · TestB-1446 F3 [L:fm], sprint 14:52
  > Owner fix at next bump: move submit path to instance .files/submit.md or name the exception in TEMPLATE; also type silent on whether inset thumbnail balloons (~3px@400, U3 CAL4) count as smallest lettering — name main-balloon-only or thumbnails-count in same bump.
- Anchor measurement complete U1-U4 (sprint 14:52): smallest main balloon cap 5px@400 = 13.5 normalised on every anchor (U2 CAL3 5 balloon/11 null, U3 CAL4 6 balloon/13 null, repeats U1/U4); proposed V22=36 falsified by approved anchors. Anchor-derived min candidate 13.5 (or below, thumbnails 3px@400=8.1) is a Hadi decision, not a mint invention.
