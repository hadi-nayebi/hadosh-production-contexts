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

- [L5xI4=20] v16 calibration blocked, A-38 not minted 2026-12-16 ~19:50 EST · owner (Noema) scores first · evidence below
  > PDF-LEGIBILITY v16 landed (fresh git 48ec8457d, V43 pdf_lettering_min_cap_px floor 9 / typical 11 in STANDARDS.draft.json + STANDARDS.json), but an expected-PASS anchor calibration pair still cannot pass by construction, so A-38 was NOT minted: (1) no-lettering verdict missing — checklist check refuses pass with caption_px null (planted: null pass exit 1, 4px@400 pass exit 0, type check verbatim), while approved U2 anchor is 11/16 no-lettering pages (U2-ravi-CAL3 checklist: 5 balloon pages caption 5px@400, 11 null; U3 13 null per line above) — every approved anchor must FAIL or invent numbers, same class as the V22 fault v16 fixed. Fix shape: pass-with-null only when lettering_font raster-hand-lettered + measure_method render-cap-height + explicit no_lettering marker, fail_count excludes nulls, planted both ways. (2) render capped 360-430 in step 2 + render_width/render_set/checklist checks: V43 floor 9 @1080 = 3.3px@400, planted 3px@400 (8.1 normalised) exit 1 vs 4px exit 0, so integer rounding at phone width flips verdicts near the floor; measure render >=1080 wide (phone render stays for balloon coverage) or caption_px in tenths with a named measuring script. (3) no deterministic cap-height tool: caption_px is reader eyeball on the render, no script named in the type; two honest readers can differ 3 vs 4px = pass vs fail at the floor. Also: held CAL copies are v13 pin min_caption_px 36 (V22) — repin is not a release; INDEX review stale r11, v16 re-review owed; type cap-bound room -1 (PIPELINE 2026-12-16) until held rounds clear. A-38 closes only when a v17+ pair mints on approved anchors expected PASS.
- OWNER-REQUEST lane worker stall + sweep 55 min late: PDF-LEGIBILITY-U8-noema-R6-R CLAIMED Forward-0212 2026-12-17T07:21:46Z, kill_at 07:41:46Z, KILLED 08:37:06Z, no output/session log in git; ravi R10 sealed own 3.0 min, noema R6 own 2.6 min vs 20-min kill · A-254, proposal job_types/_writer/proposal-noema-kill-sweep-stall.json · owner scores first
null caption forces lettering font | L×I=6
thumbnail balloons main vs inset | L×I=6

caption_px glyph class ambiguous cap vs x-height | L×I=6

experience: minor | type: PDF-LEGIBILITY | silent panel null fails LEGIBILITY by construction | L×I=6 | parked: plans/job_types/_later/PDF-LEGIBILITY.md
cross-review renders in git but absent local tree, render checks rerun on extracted git bytes not verbatim | L×I=6
pdftoppm zero-pads render-01..37 vs target render-1..37, renamed before checks | L×I=4
Context 1822 caption_px is em height not cap height though aspect names cap-height floor, verdict unchanged repeat A-204 | L×I=4
Context 1826 caption_px is em height not cap height though aspect names cap-height floor, verdict unchanged repeat A-204 | L×I=4
unreadable fm scan | L×I=4
- submit aspect label smallest-balloon vs minted reading-order aspect, checklist identical partner A-746 | L×I=4
caption_px em vs cap repeat A-173 | L×I=6
minor: pdftoppm rename in PDF-LEGIBILITY run 2032 | LxI=2
- R56 U6 pair diff: no-lettering pages rule cited V5 (ravi copy) vs V43 (noema copy), verdicts/caption identical; type does not pin rule for no_lettering panels | LxI=6
