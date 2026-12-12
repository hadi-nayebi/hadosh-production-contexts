# Fresh check v9 — P10 comic (comic_test/asp_v9/p10.jpg) vs ground truth (groundtruth/v1/p10.jpg)

Checked 2026-12-12 ~16:55 EST by a fresh read-only worker. Both images compared at 1280x720 (comic downscaled from 2048x1152, Lanczos). Best-fit offset dx=+2, dy=0 (allowed).
Crops are in `comic_test/v9/check/`: side.jpg, ll_native.jpg (x0–130 y290–565, native 2048 crop ×2 beside frame), ll_zoom3x.jpg, flip_pillar.jpg (P9 | P10 | P11, same pillar crop), ul_wall.jpg, flip_tl.jpg, flip_p9_p10_p11.jpg, q_tl/q_tr/q_bl/q_br.jpg (quadrant pairs).

## VERDICT: LOOK (0 content, 1 look)

## 1. Walls
- **Upper-left wall and window (x 0–320, y 0–250): fixed (old LOOK-2 closed).** Panes, mullions and ivy are now crisply inked, with no haze. Sharpness (mean abs gradient, x+y) is 21.1, against 20.7 in P9 and 19.4 in P11 for the same corner. The frame scores 12.9 because it is a soft render. The top-left brightness cell is now 103.3 against 102.5 in the frame (+0.8). In the flip (flip_tl.jpg) P10's corner matches its neighbours.
- **Lower-left pillar face (x 0–110, y 290–565): NOT fixed. The old LOOK-1 is still there and has spread lower.** At native size (ll_native.jpg, flip_pillar.jpg):
  - y 290–395: a horizontal ledge line plus thin dark vertical strokes at about x 25–50. Horizontal-gradient energy is 12.5 here, against 8.4 in the frame and 9.7 in the old v7h comic, so this band is no smoother than before.
  - y 395–480, x 15–60: a dense cluster of dark vertical hatch strokes next to the stool. Gradient is 11.8, against 3.4 in the frame, 7.5 in P9, 9.9 in P11 and 5.0 in v7h.
  - y 450–530, x 5–55: scribbled crack-like squiggles.
  - The frame shows plain, soft-shadowed plaster at this spot. The share of dark pixels (luma <45) for y 395–480 is 44% in the comic against 68% in the frame, so the comic paints scratchy strokes on a lighter wall where the frame has a smooth shadow.
  - Side by side, it reads as rough boards or scratched wood, not plaster. P11 has milder hatching in the same place, but P10's is denser than both neighbours.
  → **LOOK-1**
- Rest of the walls: plaster everywhere, no stone, brick or boards. Ivy only at top-left ✔

## 2. Brightness, 12-cell grid (comic / frame, delta; luma 0–255)
| row | col 1 | col 2 | col 3 | col 4 |
|---|---|---|---|---|
| top | 103.3/102.5 (+0.8) | 55.6/53.3 (+2.3) | 42.7/40.7 (+2.1) | 65.9/64.3 (+1.6) |
| mid | 78.7/77.0 (+1.7) | 95.0/95.2 (−0.1) | 79.3/77.4 (+2.0) | 73.0/72.4 (+0.6) |
| bottom | 88.3/86.5 (+1.8) | 89.6/88.7 (+0.9) | 106.4/107.4 (−1.0) | 60.9/62.1 (−1.2) |

All 12 cells are within 5 (the largest gap is +2.3).

## 3. Content: no issues
- Bare clear bulb with a filament on a brass base, sitting on the computer. No shade, no rays ✔
- LANGUAGE MODELS sign on the back table, spelled exactly ✔
- Fork diagram on the green screen, with no orange ring on the screen ✔
- Paper card with fork + orange ring + green pencil, same place ✔
- "WORDS" and "1, 2, 3…" lettering, exact text, same places ✔
- Sailboat drawings on the right wall ✔
- Open book, brush jar, bowl, cloth, stool with pottery wheel (left), back stool, shelves of pots, side shelves, drawer cabinet, windowsill pots and plant: all present and in place. Nothing added, moved or missing ✔

## 4. Style vs P9/P11
Ink line weight, cel shading and the warm amber palette match both neighbours across the desk, props, back shelves, right wall and the top-left window. In the flip (flip_p9_p10_p11.jpg) the only step is the lower-left pillar (flip_pillar.jpg). P9 is smooth there, P11 has light hatching, and P10 has the heaviest strokes of the three (LOOK-1).

## Fixes needed
1. **LOOK-1:** Smooth the pillar face at x 0–110, y 290–530 (1280 scale) into plain plaster with a soft shadow, like the frame. Remove the dense vertical hatch at about x 15–60, y 395–480 and the squiggles at x 5–55, y 450–530. Keep at most the single ledge line where the frame has a wall step (around y 290–300). Darken the lower band to match the frame's shadow (dark share ~68% at y 395–480). The target is horizontal-gradient energy at or below P9's (~7.5) in y 395–480. Leave everything else unchanged.
