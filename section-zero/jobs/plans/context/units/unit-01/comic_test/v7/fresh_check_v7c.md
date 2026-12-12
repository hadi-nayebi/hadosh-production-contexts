# Fresh strict panel check v7c: asp_v7h vs groundtruth/v1 (2026-12-12 ~16:15 EST)

Read-only checker. Method: both images resized to the same size (1280x720 for side-by-sides, 2048x1152 for crops). Side-by-sides for all 14 panels plus zoomed crops of every flagged region, with region means measured in PIL. Comic ink outlines and cel shading are ignored because they are intended. Crops are in `check_c/`.

## Whole-image luma (frame → panel)
p01 72.9→74.2 · p02 73.6→73.1 · p03 73.9→74.5 · p04 73.5→74.0 · p05 73.7→75.3 · p06 76.6→75.9 · p07 76.7→77.0 · p08 76.6→77.1 · p09 77.0→78.0 · p10 77.3→75.9 · p11 77.2→76.8 · p12 73.2→72.7 · p13 75.0→76.4 · p14 106.8→106.7. Every panel is within ±1.6 of its frame. RGB drift is at most 3.2, a slight blue lift.

## Verdicts
| Panel | Verdict | Note |
|---|---|---|
| p01 | CONFIRMED | WORDS reads cleanly on the right page. Page lines are faint and there is no edge artefact. Brush jar has faint speckles only (`p01_book_words.jpg`, `brushjar_*.jpg`). |
| p02 | CONFIRMED | Right-wall jars are plain, with no blue polka dots. Brush jar and stool vase are not dotted. The right wall is slightly softer and 7 darker than the frame (R 92→85). You only notice this at 2x zoom (`p02_rightwall.jpg`). |
| p03 | CONFIRMED | WORDS and ENGLISH are correct. Left wall has light ink hatching only. |
| p04 | CONFIRMED | Brush jar shows a few small dark specks at 2x zoom, not polka dots, and they can't be seen at viewing size. Brush heads are a little darker than the frame's cream tips (minor). |
| p05 | CONFIRMED | The LLM flash is kept: screen mean 120.6 vs frame 126.5, against 86 in non-flash p04. |
| p06 | CONFIRMED | No sun-ray beams across the left wall or window. Left-wall region is 11 darker in R (122→111), but whole-image luma is within 0.7. Mullions are slightly heavier (ink). Brush jar is OK. |
| p07 | CONFIRMED | Route and junction ring match. |
| p08 | CONFIRMED | Fork matches on the CRT and on the card. Left wall has ink crack strokes that follow the frame's reveal edges. Reads as comic shading, not boards. |
| p09 | CONFIRMED | The "1, 2, 3…" bright step matches. |
| p10 | **LOOK** | The left wall below the sill, behind the stool (x 0–130, y 300–560 at 1280 scale), still has dense **vertical board-like scratch strokes**, visible at 1x (`left1x_p10_p12.jpg`, `llw_p10_p12.jpg`). The frame there is smooth plaster. The upper wall is also blotchy/smeared, mean 57→51. Content is OK: bare clear bulb on brass base, LANGUAGE MODELS sign. |
| p11 | CONFIRMED | Google on the CRT, dim bulb, sign correct. Wall strokes read as ink crack shading, not boards (`llw_p08_p11.jpg`). |
| p12 | CONFIRMED | No pale hard-edged patch below the window: band y 332–396 is 59.8 vs 60.8, and y 240–330 is 66.6 vs 62.2. Lower wall has light vertical strokes and the upper wall is a little smoothed. Neither is noticeable at viewing size. |
| p13 | CONFIRMED | Closed dusty-rose book, tray, dark screen. Matches. |
| p14 | **LOOK** | Brightness 106.7 vs 106.8 ✓. The far table's wooden front is visible behind the main table ✓ (`p14_topband.jpg`). **White/cream flecks are scattered across the tray floor**, clearly visible side by side (`p14_tray.jpg`). The frame tray is smooth grey-beige. Keyboard legends are sharper than the frame's blurred ones, but they exist in the frame, so this is not a content issue. |

**Totals: 12 CONFIRMED · 2 LOOK (p10, p14) · 0 OFF.** No content issues: every word, sign, bulb, object and wall material matches. There are no stone or brick walls and no ivy on the pillar between the windows.

## Redo list
1. **p10**: smooth the lower-left wall below the sill (x 0–130, y 300–560 at 1280 scale) to plaster like the frame. Remove the vertical plank strokes. Also even out the upper-wall blotches.
2. **p14**: remove the white/cream flecks from the tray floor (x 400–1040, y 340–650 at 1280 scale) so it is smooth grey-beige like the frame. Keep the brightness and the far-table front as they are.

## Watch items (not counted)
- Window glass in p06/p10/p12 carries small dark specks along the mullions. Barely visible at 1x.
- p02 right wall is slightly soft compared with the frame.
