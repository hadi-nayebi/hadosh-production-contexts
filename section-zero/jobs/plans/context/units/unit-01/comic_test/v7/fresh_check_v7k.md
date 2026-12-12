# Fresh check v7k — P10 comic (asp_v7h/p10.jpg) vs ground truth (groundtruth/v1/p10.jpg)

Checked 2026-12-12 ~16:45 EST by a fresh read-only worker. Both images compared at 1280x720 (comic downscaled from 2048x1152). The comic sits 3 px left of the frame (best-fit dx=-3, dy=0), which is allowed.
Crops are in `check_k/`: side.jpg, ll_wall.jpg, ll_zoom3x.jpg, ll_native.jpg, ul_wall.jpg, flip_p9_p10_p11.jpg.

## VERDICT: LOOK (0 content, 2 look)

## 1. Walls
- **Lower-left wall (x 0–130, y 290–565): only partly fixed.** Below the wall step (about y 395–565) it reads as smooth plaster with soft shading. I found no hard seam or blur rectangle there: row and column jumps at the patch borders x=130 and y=290 match the rest of the image (12–15 and 5–6). **But from y 290 to about y 395, the pillar face still carries vertical dark scratch strokes with a horizontal ledge line.** At native size (ll_native.jpg, ll_zoom3x.jpg) these read as weathered boards or wood grain. The frame shows the same spot as faint plaster cracks. A viewer would notice this side by side. → **LOOK-1**
- **Upper-left wall and window (x 0–320, y 0–250): hazier and darker than the frame and than P9/P11.** In the left window the panes are washed out and blotchy, and the ivy is soft. Sharpness (mean gradient) there is 22.8, against 27.8 in the frame and 41.2 / 39.2 in the same corner of P9 / P11. Flipping P9→P10→P11 (flip_p9_p10_p11.jpg), P10's top-left corner clearly looks foggy next to its crisply inked neighbours. → **LOOK-2** (also covers the brightness miss below)

## 2. Brightness, 12-cell grid (comic / frame, delta; luma 0–255)
| row | col 1 | col 2 | col 3 | col 4 |
|---|---|---|---|---|
| top | 91.0/102.5 **(−11.5)** | 51.8/53.3 (−1.6) | 41.6/40.7 (+1.0) | 65.5/64.3 (+1.3) |
| mid | 73.0/77.0 (−3.9) | 93.6/95.2 (−1.6) | 77.9/77.4 (+0.5) | 72.5/72.4 (+0.1) |
| bottom | 87.6/86.5 (+1.1) | 89.8/88.7 (+1.1) | 107.0/107.4 (−0.4) | 61.0/62.1 (−1.1) |

11 of 12 cells are within 5. The top-left cell is 11.5 darker, which is the same window region as LOOK-2.

## 3. Content: no issues
- Bare clear bulb on a brass base, lit, sitting on the computer ✔
- LANGUAGE MODELS sign on the back table ✔
- Fork diagram on the green screen, with no orange ring on the screen ✔
- Paper card with fork + orange ring + green pencil ✔
- WORDS and "1, 2, 3…" lettering in the same places ✔
- Plaster walls, no stone or brick ✔
- Ivy only at top-left ✔
- Sailboat drawings on the right wall ✔
- Book, brush jar, bowl, cloth, stool with pottery wheel, shelves of pots: all present, nothing added or missing ✔

## 4. Style vs P9/P11
Ink outlines and cel shading match the neighbours on the desk, the props and the right side. The only place that breaks the flip is the soft, foggy top-left window (LOOK-2).

## Fixes needed
1. Smooth the remaining vertical board-like strokes on the left pillar face, about x 0–110, y 290–395 (1280 scale). Keep the ledge line only where the frame has a step.
2. Re-restyle or sharpen the top-left window and ivy (x 0–320, y 0–250) to the crisp inked level of P9/P11, and raise its brightness by about 10 to match the frame.
