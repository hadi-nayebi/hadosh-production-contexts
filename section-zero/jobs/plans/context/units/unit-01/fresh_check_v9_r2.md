# Fresh check v9 r2: P10 comic (comic_test/asp_v9/p10.jpg, 21:55, after pillar_v9.py) vs ground truth (groundtruth/v1/p10.jpg)

Checked 2026-12-12 ~16:58 EST by a fresh read-only worker. Both images were compared at 1280x720, with the comic downscaled from 2048x1152 using Lanczos. Previous round: fresh_check_v9_r1.md (LOOK-1, the scratchy left pillar).
Crops are in `comic_test/v9/check2/`:
- pillar_native_vs_frame.jpg: native 2048 crop of x0–160 y280–570, beside the frame
- pillar_zoom3x.jpg
- flip_pillar_p9_p10_p11.jpg
- flip_tl_p9_p10_p11_frame.jpg
- flip_p9_p10_p11.jpg
- side.jpg
- stool.jpg

## VERDICT: LOOK (0 content, 2 look)

## 1. Walls
- **Upper-left wall and window (x 0–320, y 0–250): still fine.** Sharpness (sum of mean abs x and y gradient) is 42.1, against 41.3 in P9, 38.8 in P11 and 25.8 in the frame, which is a soft render. No haze. The top-left brightness cell is +0.8.
- **Pillar above the stool (x 0–120, y 285–352): acceptable.** It is plaster with the ledge line and a few light crack lines. Horizontal gradient for y 290–395 is 10.8, against 10.5 in P9 and 13.8 in P11. In the flip it does not read as boards.
- **Pillar beside the stool (x 0–38, y 352–565): NEW look issue, an airbrushed blur patch.** pillar_v9.py smoothed only x<38 in this band, and the result is an inkless, smeared brown vertical band.
  - Its gradient is 2.7, against 4.6 in the frame and 7.0 in P9, so it is smoother than the photoreal frame and far smoother than the comic around it.
  - At the bottom, x 0–30 y 520–565, there is a soft dark blob.
  - At 3x, and in the P9→P10→P11 flip, it reads as a visible blur/airbrush patch on an inked comic panel.
  → **LOOK-2**
- **Seam plus leftover strokes (x 38–60, y 395–520): LOOK-1 only partly fixed.** The patch ends in a hard seam at about x 38–44.
  - Column-to-column step at the seam: 10–18 in the comic, against about 2 in the frame at the same columns.
  - Between the seam and the stool's front-left leg (x 38–60), the dense dark vertical hatch strokes are still there. Gradient there is 24.1, against 5.9 in the frame and 14.2 in P9.
  - So the board/scratched-wood strokes from r1 survive in a narrower strip, now framed by a smooth band on their left, which makes the step more noticeable.
  → **LOOK-1 (remaining)**
- Band totals for x 0–110, y 395–480: horizontal gradient is 9.8, against 7.5 in P9, 3.4 in the frame and 11.8 in r1. The r1 target was ≤7.5, so it is not met. Brightness there is 42.9 against 38.0 in the frame, and the dark share is 50% against 68%. That is closer than r1 (44%), but still a little light.
- Rest of the walls: plaster, no stone, brick or boards. Ivy at top-left only ✔
- **Stool (x 43–160, y 359–528):** all four legs and the rungs are intact and inked. Smoothing did not smear them (stool.jpg) ✔

## 2. Brightness, 12-cell grid (comic / frame, delta; luma 0–255)
| row | col 1 | col 2 | col 3 | col 4 |
|---|---|---|---|---|
| top | 103.4/102.5 (+0.8) | 55.8/53.3 (+2.5) | 42.9/40.7 (+2.2) | 66.1/64.3 (+1.8) |
| mid | 78.5/77.0 (+1.6) | 95.1/95.2 (−0.1) | 79.4/77.4 (+2.1) | 73.1/72.4 (+0.8) |
| bottom | 88.3/86.5 (+1.7) | 89.7/88.7 (+1.0) | 106.4/107.4 (−1.0) | 61.0/62.1 (−1.1) |

All 12 cells are within 5 (the largest gap is +2.5).

## 3. Content: no issues
- LANGUAGE MODELS sign on the back table, spelled exactly ✔
- Bare clear bulb with a filament on a brass base, on the computer ✔
- Fork diagram on the green screen ✔
- Paper card with fork + orange ring + green pencil, same place ✔
- "WORDS" and "1, 2, 3…" lettering, exact text, same places ✔
- Sailboat drawings on the right wall ✔
- Open book, brush jar, bowl, cloth, stool with pottery wheel (legs intact), back stool, shelves of pots, side shelves, drawer cabinet, windowsill pots and plant: all present and in place. Nothing added, moved or missing ✔

## 4. Style vs P9/P11
Ink weight, cel shading and the amber palette match both neighbours everywhere except the lower-left pillar. In flip_pillar_p9_p10_p11.jpg:
- P9 is a lightly textured, inked plaster wall.
- P11 has hatching.
- P10 is now a third, different treatment: an inkless blur band (x 0–38), then a hard seam, then dense hatch (x 38–60).

This break shows when you flip P9→P10→P11.

## Fixes needed
1. **LOOK-2:** Replace the airbrushed band at x 0–38, y 352–565 (1280 scale) with plaster that carries comic-level texture: a soft shadow plus faint sparse ink or grain, with gradient about 5–8 (between the frame's 4.6 and P9's 7.0), not a blur (currently 2.7). Remove the dark blob at x 0–30, y 520–565 or fold it into an even shadow.
2. **LOOK-1 (remaining):** Extend the cleanup right to the stool's front-left leg (about x 38–60, y 395–520) and remove the dense vertical hatch strokes there. Do not touch the leg's own ink line. Feather the edge so there is no seam: column step at x 36–46 should be ≤5, against 10–18 now. Target horizontal gradient for x 0–110, y 395–480 is ≤7.5, and the dark share should move toward the frame's 68%. Leave everything else unchanged.
