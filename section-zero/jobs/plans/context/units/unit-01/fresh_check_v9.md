# Fresh check v9 r3: P10 comic (comic_test/asp_v9/p10.jpg, 21:58, = v9/p10_r3.jpg) vs ground truth (groundtruth/v1/p10.jpg)

Checked 2026-12-12 ~17:00 EST by a fresh read-only worker. Both images were compared at 1280x720, with the comic downscaled from 2048x1152 using Lanczos. Previous rounds: fresh_check_v9_r1.md (LOOK-1, the scratchy pillar) and fresh_check_v9_r2.md (LOOK-2 blur patch, LOOK-1 remaining).

Diff against r2 (v9/p10_r2.jpg): pixels changed by more than 8 luma fall only inside x 0–153, y 259–590 at 1280 scale. That is the stated box x 0–135, y 280–570 plus its feather margin. Outside the box the mean abs difference is 0.06, which is JPEG noise.

Crops are in `comic_test/v9/check3/`:
- pillar_native_vs_frame.jpg: native 2048 crop of x0–170 y270–580, beside the frame
- pillar_zoom3x.jpg
- feather_right_3x.jpg: x100–170 y260–600
- feather_top_bottom_3x.jpg: y255–305 and y545–595
- flip_pillar_p9_p10_p11_frame.jpg
- pillar_top_p9_p10_frame.jpg
- flip_tl_p9_p10_p11_frame.jpg
- flip_p9_p10_p11.jpg
- side.jpg
- stool.jpg

## VERDICT: CONFIRMED (0 content, 0 look)

## 1. Walls
- **Upper-left wall and window (x 0–320, y 0–250): unchanged and fine.** Sharpness (sum of mean abs x and y gradient) is 42.1, against 41.3 in P9, 38.8 in P11 and 25.8 in the frame, which is a soft render. The ivy and panes are crisp. The top-left brightness cell is +0.8.
- **Pillar beside the stool (x 0–38, y 352–565): LOOK-2 closed.**
  - The airbrushed band is gone. The area now reads as plaster with light grain and a soft shadow.
  - Gradient is 7.3, against 4.6–5.3 in the frame and 7.9 in P9. That is inside r2's 5–8 target.
  - Brightness of the band is 40.0, against 40.8 in the frame.
  - The dark blob at x 0–30, y 520–565 has folded into the wall-floor shadow. Its mean is 27.6, against 25.5 in the frame, with std 10.9 against 7.5. At 3x it reads as the corner shadow, not a smudge.
- **Seam and leftover strokes (x 38–60, y 395–520): LOOK-1 closed.**
  - No seam is visible at native size or at 3x.
  - Column steps at x 36–42 are 5.9–8.4. That is a little above r2's ≤5 target, but no hard edge shows.
  - The steps of 10 at x 44–46 come from the stool's front-left leg ink line, not a seam.
  - The dense board-like hatch is gone. What remains is a few thin, sparse crack lines at about x 10–50, y 410–490. They read as plaster cracks, lighter than P11's hatching and in the same family as P9's crack lines.
  - Gradient for x 38–60 is 16.3 (it includes the leg edge), against 14.8 in P9 and 18.6 in P11.
- **Band totals for x 0–110, y 395–480:**
  - Horizontal gradient is 7.8, against 7.5 in P9, 9.8 in P11, 3.4 in the frame and 9.8 in r2. It is 0.3 over the ≤7.5 target, which is not visible.
  - Brightness is 38.8 against 38.0 in the frame.
  - Dark share is 63% against 68% in the frame (r2: 50%).
- **Pillar above the stool (x 0–120, y 285–352): plaster with ledge line, fine.** Horizontal gradient for y 290–395 is 10.2, against 10.5 in P9.
- **Feather edges:**
  - Right edge, x ~120–150: no ghosting, double lines or seam. The jumps at x 145–148 (23.5 against 11.6 in the frame) are the stool's right legs and rungs and the table edge, which are real ink.
  - Top edge, y ~270–290: clean. The ivy tendril and windowsill line continue unbroken.
  - Bottom edge, y ~560–580: clean. Row steps are 7.9–9.3, against 8.3–10.0 in the frame, and the floorboards and table corner continue unbroken.
- Rest of the walls: plaster, no stone, brick or boards. Ivy at top-left only ✔
- **Stool (x 43–160, y 359–528):** pottery wheel, four legs and rungs are intact and singly inked. No doubled outlines (stool.jpg) ✔

## 2. Brightness, 12-cell grid (comic / frame, delta; luma 0–255)
| row | col 1 | col 2 | col 3 | col 4 |
|---|---|---|---|---|
| top | 103.4/102.5 (+0.8) | 55.8/53.3 (+2.5) | 42.9/40.7 (+2.2) | 66.1/64.3 (+1.8) |
| mid | 77.5/77.0 (+0.6) | 95.1/95.2 (−0.1) | 79.4/77.4 (+2.1) | 73.1/72.4 (+0.8) |
| bottom | 87.8/86.5 (+1.3) | 89.7/88.7 (+1.0) | 106.4/107.4 (−1.0) | 61.0/62.1 (−1.1) |

All 12 cells are within 5 (the largest gap is +2.5). Mid-left improved from +1.6 to +0.6, and bottom-left from +1.7 to +1.3.

## 3. Content: no issues
- LANGUAGE MODELS sign on the back table, spelled exactly ✔
- Bare clear bulb with a filament on a brass base, on the computer ✔
- Fork diagram on the green screen ✔
- Paper card with fork + orange ring + green pencil, same place ✔
- "WORDS" and "1, 2, 3…" lettering, exact text, same places ✔
- Sailboat drawings on the right wall ✔
- Ivy top-left only. Plaster walls with no stone, brick or boards ✔
- Open book, brush jar, bowl, cloth, stool with pottery wheel (legs intact, no doubled outlines), back stool, shelves of pots, side shelves, drawer cabinet, windowsill pots and plant: all present and in place. Nothing added, moved or missing ✔

## 4. Style vs P9/P11
Ink weight, cel shading and the amber palette match both neighbours. In flip_pillar_p9_p10_p11_frame.jpg the lower-left pillar now sits between its neighbours:
- P9: plaster with a few clean cracks
- P10: plaster with grain, a soft shadow and a few thin cracks
- P11: plaster with heavier crack hatching

There is no blur band, seam or board look, and the flip P9→P10→P11 shows no break in the pillar or the top-left corner.

## Fixes needed
None. Optional and not visible: the x 0–110, y 395–480 horizontal gradient is 7.8, 0.3 above P9's 7.5. Column steps at x 36–42 are 6–8, against the r2 target of ≤5. Neither shows side by side.
