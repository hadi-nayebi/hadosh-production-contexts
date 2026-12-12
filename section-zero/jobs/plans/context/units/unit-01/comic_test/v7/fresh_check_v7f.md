# Fresh check v7f — P10 (comic_test/asp_v7h/p10.jpg vs groundtruth/v1/p10.jpg)

Checked 2026-12-12 ~16:25 EST by a fresh read-only worker. Both images at 1280x720 (comic resized from 2048x1152 with LANCZOS).
Crops are in `comic_test/v7/check_f/`: side_full.jpg, ul.png, seam.png, pillar_edge.png, vases.png, second_window.png, blend (blend.png), diff_x3.jpg.

## Verdict: **LOOK** (0 content, 3 look)

## What passed
- **Upper-left window and ivy (x 0–220, y 0–330):** now sharper than the frame (detail 1.17x, was 0.74x). Leaves, glazing bars and plaster read cleanly (ul.png). Brightness 95.6 vs 100.9 (−5.3), right at the limit.
- **Left window frame and old seam at x ~200–220:** no dotted dark seam on the left window jamb any more (seam.png, left half).
- **Front sill vases (x ~180–250, y ~180–250):** front vase is clean. Back vase: only a faint lighter rim on its right side. Not a halo a viewer would notice (vases.png).
- **Content:** bare clear bulb lit on its brass base on top of the computer ✔; LANGUAGE MODELS sign ✔; fork diagram on the green screen ✔; plaster walls, no stone or brick ✔; ivy only in the top-left corner ✔. WORDS, 1,2,3…, book, paper with dashed fork and pencil, cloth, brush jar, bowl, stools and shelves are all there. Nothing added or missing.
- **Global brightness:** a 4x4 grid stays within ±2 everywhere except the top-left column (−6.1, −4.7 in rows 1–2). Center, right and bottom match (≤1 apart).

## Look defects (visible side by side)
1. **Dotted/ragged edge on the pillar between the windows, at x ≈ 248–262, y 0–210.** This is the new blend boundary. The left edge of the shadowed pillar is a jagged, dotted, smeared stripe instead of the frame's clean vertical edge (pillar_edge.png, seam.png). Gradient profile: at x 252–280, comic 1.6–8.2 vs frame 4.2–12.3, so the pillar face is smoothed flat and its edge is a speckled smear.
2. **Pillar face (x 245–285, y 0–200) is too dark and too soft:** mean 69.6 vs 79.8 (**−10.2**), detail **0.65x**. The frame's plaster streaks and knot marks are mostly gone.
3. **Second window and its sill (x ~285–345, y 0–170) are blurry and smeared:** mean 111.2 vs 125.7 (**−14.5**), detail **0.84x**. The glazing bars show stair-step/dotted edges, and the two small pots on that sill are mushy, with a smeared light patch to their right (second_window.png). This is just right of the area that was rebuilt (x 0–268), so it was not touched.

Crossing the blend line produces no doubled edges or misalignment. Geometry matches the frame.

## Fix to make
Move the rebuild/blend boundary right to about x 300–350, so the whole pillar and the second window come from the frame. Feather the blend over the plain plaster of the right-hand wall face, not over the pillar edge. Then match the brightness of x 245–345 to the frame (+10 to +14). Re-check: pillar detail ≥0.9x, Δmean ≤5, no jagged edge in x 240–300.
