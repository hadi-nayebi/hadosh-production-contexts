# Fresh check v18 — Unit 4 storyboard v7 (independent fresh checker, 2026-12-13 23:17 EST)

PDF: unit-04-storyboard-v7.pdf, sha256 `202c9c79c5e6005dce43e3b475c8ed6f73c7d6675db5b05c831355a02a0733bd` (= expected), 29 pages, A4 landscape, raster pages (no text layer, so all text checks are visual).
Evidence dir: ~/workspace/section-zero/polish/work/u4v7/fresh4/ (F/). Renders: n-NN.png (60 dpi), hi-NN.png (150 dpi), x-01.png (page 1 at 300 dpi). Only this file and fresh_status_v7.json were written in plans/.

## 1. Page 1 header spacing at 300 dpi (v17 OFF #1) — CONFIRMED
Rows measured by colour mask on F/x-01.png:

| Line | Rows (300 dpi) |
|---|---|
| Green STAMPED 02:46 (v4) · v7… (left) | 432–466 (x ≤ ~1513) |
| Blue 80% GATE PASS… | 473–501 |
| Blue PANELS v7 by code… | 508–536 (last ink row 536, descender antialias) |
| Gold box bottom border | antialias 547–548, core 549–557 |
| Checklist heading | 595–647 |
| Right col: red CLOCK / red STAMPED by Hadi / green NARRATION GATE | 322–353 / 367–401 / 411–436, x ≥ 2021 |

- PANELS descenders → border: rows 537–546 have 0 ink pixels, so the clearance is **10 px** (≥6 required). In v17 it was 0 px.
- STAMPED → 80% GATE: 6 px gap. 80% GATE → PANELS: 6 px gap. Neither touches.
- Box bottom (557) → Checklist heading (595): 37 px.
- Right column: the gaps are 13 px and 9 px. It starts at x≥2021, while the left lines end by x≈1513, so nothing collides.
- Crops: F/p1_panels_border_zoom.png, F/p1_header_300dpi.png, F/p1_header_band.png.

## 2. P8/P9 coracle ray colour (v17 OFF #2) — CONFIRMED
Panels resized to 1280×720 and compared with groundtruth/v1. Green mask: (g>95)&(g>r+45)&(b<0.65g)&(r<90). The ±16 box is around (28,72,74).

| Panel | Frame green px / bbox / median | v7 green px / bbox / median | Overlap | v7 green outside ray box (x468–502, y285–454) |
|---|---|---|---|---|
| P8 | 534 / x480–491 y300–441 / (38,114,64) | 636 / x480–492 y301–443 / (37,112,62) | 450 | 0 |
| P9 | 530 / x480–491 y298–440 / (37.5,114,63) | 630 / x480–492 y301–442 / (36,112,62) | 444 | 0 |
| P7 | 1819 / x480–503 y243–441 / (29,117,67) | 1744 / x480–503 y243–440 / (31,116,66) | 1741 | 3 px not in the frame mask (antialias) |

- **P8/P9 ray:** it is now frame green; the median differs by ≤3 per channel. The v5 art had 0 green px.
- **No stray green strokes:** on P8/P9 every v7 green pixel lies in the coracle ray box. The 186 px outside the frame mask are only the ray being ~1 px wider or longer.
- **Teal fan stays teal:**
  - P8: v7 median (29,72,71) vs frame (28,72,74).
  - P9: v7 median (29,72,71) vs frame (28,72,74).
  - P7: v7 median (27,69,71) vs frame (28,72,74).
- **Teal pixel counts:** in v7 they are 11.6k / 10.8k / 12.2k vs the frame's 14.5k / 13.9k / 13.5k. The pixels missing from the mask are antialias/shaded stroke edges at (23,58,52)–(44,85,83), which is still teal, not another hue.
- Crops: F/p08_coracle_ray_frame_v7_v5.png, F/p09_coracle_ray_frame_v7_v5.png, F/p07_coracle_ray_frame_v7_v5.png. Each shows frame | v7 | v5. The green ray down to "coracle" is visible in the frame and in v7.

## 3. Regression checks
- **sha256: CONFIRMED.** It matches the expected value above.
- **Plates: CONFIRMED.**
  - 'houseboat' and 'cutter' are whole, separated by a gap, non-overlapping and readable on all 9 panels: P8, P9, P10, P11, P13, P14, P15, P16, P17.
  - They are cream on P8/P9 and light green from P10 on. Crop: F/plates_v7_p08-p17.png.
  - On the PDF pages, both are whole on p3 (P8), p4 (P9–P12), p5 (P13–P16) and p6 (P17). See F/n-03.png … n-06.png.
- **Right-edge ink: CONFIRMED.** At 150 dpi (1754 px wide), the rightmost 6 px column holds 0 pixels <200 grey on all 29 pages.
- **Page 1 score: CONFIRMED.**
  - The page reads "Consolidated: 85%" and "left: fresh check v7 + Hadi 1%".
  - The checklist shows ✗ Fresh panel check (0/14) and ✗ Hadi approval (0/1); all other items are full.
  - 15+10+10+5+10+15+15+5 = 85. Crop: F/n-01.png.
- **Transcript check: CONFIRMED.** `python3 unit-04/transcript_check_u04_v7.py` reports 13 beats, drawn panels 18, mismatches 0.
- **Narration gate: CONFIRMED.** `python3 visual_gate.py --narration unit-04/unit-04-storyboard-v7.pdf 99` reports pass True, score_out 99.0, VISUAL STORY 1146 words, WHY 1451 words, panels_described 18/18, fails [].
- **Narration descriptions match the panels: CONFIRMED.** Spot-checked P8, P9, P10, P11, P12, P15 and P18 against the panels:
  - P8: keepsake card lower right, and the cutter plate beside the houseboat plate.
  - P9: all plates cream, with the card.
  - P10: the other rays and plates dim, light-green active plates.
  - P11: white-and-blue cutter toy on the front rim, beside the teal houseboat.
  - P12: dashed leaders, and the tips glow where they almost touch.
  - P15: houseboat lifted, dashed drop line, SPEED.
  - P18: galleon and carrack plates at upper left, then the retro computer.
  - The panel-by-panel page p23 (F/p23_view.png) shows each still beside its text.
  - Narration pages p7–p29 are laid out cleanly with nothing overlapping (F/contact_p07-29.png).
- **Balloons: CONFIRMED.** Every panel on p3–p6 has ≤2 balloons. They sit in the background or sky corners and do not cover the key objects (tray, arrows, toys, plates).

## Summary
OFF: none. Both v17 OFF items are fixed: the PANELS line now clears the border by 10 px, and the P8/P9 coracle ray is frame green with no stray green. No regressions were found.

VERDICT: PASS
