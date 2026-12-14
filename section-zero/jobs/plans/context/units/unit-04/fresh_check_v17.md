# Fresh check v17: Unit 4 storyboard v7 (independent third checker, 2026-12-13 22:55 EST)

PDF: unit-04-storyboard-v7.pdf, sha256 `eda4d670d27a2aab2313ae06ffe556a73a898f6a61f07f991814b6b665ac5c54` (matches the expected value), 29 pages, A4 landscape.
Evidence: ~/workspace/section-zero/polish/work/u4v7/fresh3/ (abbreviated F/ below). Renders: n-NN.png (60 dpi), hi-NN.png (150 dpi), x-01.png (page 1 at 300 dpi). The only files written are this one and fresh_status_v7.json.

## 1. Page 1 header, no touching text, PANELS line inside the box: OFF
Rows measured at 300 dpi by colour mask (F/x-01.png):

| Line | Rows |
|---|---|
| Green "STAMPED 02:46 (v4) · v7: tag whole…" | 432–466 |
| Blue "80% GATE…" | 473–501 |
| Blue "PANELS v7 (fix_tags_v7.py…)" | 508–533 |
| Gold box bottom border | 533 (antialias), 534–539 (core) |
| Right column: green NARRATION GATE | 411–436 |
| Right column: red CLOCK / STAMPED | 322–353 / 367–401 |

- **Fixed:** STAMPED and 80% GATE now have a 6 px gap and no longer touch. 80% GATE and PANELS have a 6 px gap. The right-column lines do not collide.
- **New defect:** the PANELS line now sits on the box's bottom border.
  - Its descenders, the "(" ")" "_" "y" "p" glyphs, have blue ink on rows 529–533, and the border starts on row 533–534.
  - That leaves 0 px clearance, and the descenders visibly touch the gold line.
  - In v16 the gap was 11 px (rows 497–523 vs border 534). Moving the line down 11 px used up exactly that gap.
- Crops: F/p1_panels_border_zoom.png (3× zoom, contact plainly visible), F/p1_header_left.png, F/p1_header_right.png.
- **Fix:** grow the box by about 8–10 px, or tighten line spacing, so PANELS clears the border by at least 6 px.

## 2. No text cut off at the right edge, pages 1–29: CONFIRMED
- **Automated scan:** at 150 dpi, the rightmost 6 px column holds 0 ink pixels (<200 grey) on every page 1–29. In v16, pages 7–12, 17 and 18 had ink there.
- **Pages 2–3:** the 60 dpi scan only reported "edge rows" because the background median was sampled from panel art. In fact the panels end at about x=678/702, leaving a white margin, so no art or text reaches the edge.
- **Running headers:** they now end in "…" inside the margin. Seen on p7 ("…name what th…"), p12 ("…recorded,…"), p17 and p18 ("TARGET = fi…").
- **Big titles:** they now wrap onto two lines (p7, p17).
- Crops: F/n-07.png, F/n-12.png, F/n-17.png, F/n-18.png.

## 3. Regressions
- **Subtitle / score: CONFIRMED.**
  - The page shows "Consolidated: 85%" and "left: fresh check v7 + Hadi 1%".
  - The checklist shows ✗ Fresh panel check 0/14 and ✗ Hadi approval 0/1, with everything else full. 100 − 14 − 1 = 85.
  - Crop: F/n-01.png.
- **P7 green coracle ray and teal fan: CONFIRMED.**
  - Green mask, 1732 px: frame (29,117,67), v7 (30,116,66).
  - Teal fan, 13142 px: frame (28,72,74), v7 (28,71,72).
  - Crop: F/arrow_cmp_p07.png. The PDF's P7 (p3, F/n-03.png) shows the green ray.
- **P8 teal fan: CONFIRMED.** 14168 px: frame (28,72,74), v7 (29,72,71).
- **P8 / P9 green coracle segment: OFF (minor, same class as the P7 fix).**
  - In the ground-truth frames p08.jpg and p09.jpg, the ray down to "coracle" is green: 435 and 436 green-mask px at x 480–490, y 305–441.
  - In panels_v7 p08 and p09 that ray is teal: (26,65,54) at the frame's green pixels, and 0 green-mask px in the whole v7 panel.
  - P7 got the green back, but the same ray stays teal on P8 and P9.
  - The panel files are unchanged since v16 (03:30 timestamps); v16 checked only the P8/P9 teal fan, not this ray.
  - Crop: F/p08_green_zoom.png (frame left, v7 right; green vs teal is obvious), F/arrow_cmp_p08.png.
- **'houseboat' / 'cutter' plates on P8–P11 and P13–P17: CONFIRMED.**
  - Both words are whole on all 9 panels, separated by a gap, with no overlap.
  - The plates are cream on P8/P9 and light green from P10 on.
  - Crop: F/plates_v7_p08-p17.png. In the PDF, P8 is on p3 and P9–P12 are on p4 (F/n-04.png), both whole.
- **Transcript check: CONFIRMED.** `transcript_check_u04_v7.py` reports 13 beats, drawn panels 18, mismatches 0.
- **Narration gate: CONFIRMED.** `visual_gate.py --narration … 99` reports pass True, story 1146 words, why 1451 words, panels_described 18/18, fails [].
- **Narration pages: CONFIRMED.** VISUAL STORY (p17–18), the written description (p7–), the live film check (p12) and panel-by-panel (p20) all have clean layout, with nothing cut off or overlapping.
- **Descriptions match the panels: CONFIRMED** for the descriptions spot-checked:
  - P1–P3 on p20.
  - P8 houseboat plate fix and B042 dim/light-green plates on p17–18 vs p3–4.

## Summary
CONFIRMED:
- 2: right-edge clipping fixed.
- Subtitle and score.
- P7 green and teal.
- P8 teal.
- Plates.
- Transcript check 0 mismatches.
- Narration gate.
- Narration layout.
- Descriptions.

OFF:
1. Page 1: the PANELS line descenders now touch the gold box border (0 px clearance; the fix moved the line onto the border). STAMPED and 80% GATE no longer touch.
2. P8/P9: the green coracle ray segment in the frame is drawn teal in v7. It is not recoloured like P7. The panels are unchanged since v16 and v16 missed this.

VERDICT: FAIL
