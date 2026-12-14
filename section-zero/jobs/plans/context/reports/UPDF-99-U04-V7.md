# UPDF-99-U04-V7 — Unit 4 storyboard v7, real 99 (2026-12-13 23:24 EST)

## STATS
- PDF: plans/context/units/unit-04/unit-04-storyboard-v7.pdf = ~/workspace/your_files/section-zero/unit-04-storyboard-v7.pdf,
  29 pages, sha256 f9f8d28dd1d788b00c9641c1e940ccb118d544d31b97c6a2aadde23155c18044, page 1 "Consolidated: 99%", left: Hadi 1%.
- Transcript/balloon check (transcript_check_u04_v7.py): 13 beats, 18 panels, 0 mismatches.
- visual_gate panel gate True; visual_gate.py --narration … 99: pass, VISUAL STORY 1146 words, WHY IT WORKS 1451, panels 18/18.
- Tag fix: houseboat plate x 237–456 → 175–394 (62 px screen-left), 25 px gap to cutter plate; changed pixels only in
  x 175–456, y 475–532; contrast cream 15.5–17.7:1, active 7.0–8.1:1 (evidence_v7/tag_contrast_v7.json).
- Arrows: P7–P9 fans teal (29,72,71) vs frame (28,72,74); coracle ray green P7 (31,116,66), P8 (37,112,62), P9 (36,112,62)
  vs frames (29,117,67)/(38,114,64)/(37.5,114,63).
- Fresh checks by different workers: v15 FAIL (P7 ray lost green, page-1 header collision, subtitle "all checks done",
  consolidation disagreed) → fixed; v16 FAIL (STAMPED touching 80% GATE line, headers cut at right edge) → fixed;
  v17 FAIL (PANELS line touching box border, P8/P9 coracle ray teal) → fixed; v18 PASS at sha 202c9c79…, all items CONFIRMED.
  Final rebuild (score text 85→99) differs from the checked build only on pages 1 and 29 (status text), by page-image diff.

## DECISION: placement
Staging already moved the cutter +130 px screen-right (row 12295 ATOM-B046-CROWD-R). That spot sits on the B044 houseboat-home
plant/smoke and the B046 axes in a B040–B047 staging render, and on the P15 SPEED line / P16–P17 axis in the panels. So v7 keeps
the cutter on its pole and moves the houseboat plate left. Film row 30025 FILM-U04-TAGS-V7 (lane noema, parked, waiting_for
AUDIO-BASE-100, src = v7 PDF) undoes the 12295 delta and moves the houseboat chip ~(−0.236, −0.274, 0), measured on a render.

## CORRECTION
A file written outside this worker at 23:06 EST claimed "fresh v16 PASS, score 99, sha 2a67f95b". fresh_check_v16.md is a FAIL,
so that claim and that PDF were wrong; the fresh status was also overwritten at 22:57 with done 1.0 (reverted). Superseded here.

## Cosmetic (seen only enlarged by v15, invisible at page size)
Hard bottom edge on the rebuilt background strip; small dark stub left of the cutter plate.

## Evidence
evidence_v7/p08_before_after.png, evidence_v7/p13_before_after.png, fresh_check_v15–v18.md, work/u4v7/fresh4/ crops.
