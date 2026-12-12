# Fresh check v7g — P10 (comic_test/asp_v7h/p10.jpg vs groundtruth/v1/p10.jpg)

Checker: fresh read-only subagent, 2026-12-12 ~16:30 EST. Both images resized to 1280x720 (LANCZOS). Crops: `comic_test/v7/check_g/`.

## Verdict: LOOK (0 content, 1 look)

## Alignment
Cross-correlation over 13 regions (left windows, pillar, sill, stool, cabinet, shelves, sign, computer, right wall, book, paper): the whole comic sits a uniform **4 px left** of the frame (dx −3…−5, dy 0). Uniform across the panel, so there is no internal misalignment at the rebuilt/inked boundary. All metrics below use the aligned comparison.

## Requested checks, x 180–460
| Region | Lum comic/frame | Δ | Detail ratio | Result |
|---|---|---|---|---|
| Window 1 (x64–215) | 121.7/121.6 | +0.1 | 1.30 | pass |
| Pillar (x249–285) | 71.9/71.2 | +0.7 | 1.49 | pass: sharp, no dotted seam (z_pillar_win2.jpg) |
| Window 2 (x289–345) | 118.3/118.5 | −0.2 | 1.30 | pass: sharp, not dark |
| Sill vases | 107.4/107.1 | +0.2 | 1.31 | pass: no halo (z4_sill_vases.jpg) |
| Wall/vase/stool (x344–375) | 42.3/42.1 | +0.2 | 1.34 | pass |
| Blend x375–420, y0–330 | 49.2/50.9 | −1.8 | 1.05 | pass: no seam, no doubled edge (z4_blend_top.jpg, z4_blend_bot.jpg); aligned column MAD smooth 3–9 |
| Cabinet x420–460 | 43.2/43.6 | −0.3 | 1.78 (ink) | pass |
| Low-left x0–268, y330–570 | 76.0/76.1 | −0.1 | 1.34 | pass; x=268 vertical boundary shows no edge spike |

## The one LOOK fault: bottom edge of the rebuilt block (y ≈ 305–352, x ≈ 265–420)
- **Doubled/ragged stool feet** (back stool, x ≈ 265–335, y ≈ 330–352): below the y≈330 boundary, the frame-rebuilt stool legs run into the old comic's black ink scribbles. The right leg gets a doubled dark outline, black scratch marks fan out around the feet, and the back-left leg disappears below the cross-brace. The frame shows four clean legs on a smooth floor. Evidence: `z6_stool_feet_ghost.jpg`, `z4_floor_band_y280_360.jpg`, `z3_lower_edge.jpg`.
- **Soft, darker feather band** just above it, in 10-px rows: x268–340 at y310–330 has detail 0.89 / 0.55 and lum −2.3 / −4.7; x340–420 has detail 0.78 / 0.48 and lum −3.5 / −5.9. Horizontal edge energy at y322–330 is 1.5–2.0, against 3.5–4.6 in the frame, so the floor boards blur there and then switch to heavily scratched comic boards below y≈335. Side by side, a viewer would see the smooth→scratched floor switch and the messy stool feet.
- Fix suggestion: extend the frame rebuild down to the table edge (y ≈ 352) for x 250–420, or put the feather on plain floor below the stool feet, and keep the feather band narrow so detail stays ≥0.9.

## Content (all pass)
- Bare clear bulb with visible filament, brass screw collar on a pale base, lit warm on the computer (`z3_bulb.jpg`). The comic's glow halo is weaker than the frame's, which is acceptable stylisation.
- Sign reads LANGUAGE MODELS. Fork diagram on the screen and the fork drawing on the paper both present.
- Walls are plaster (no stone or brick). Ivy is in the top-left corner only; top right is a potted plant on the shelf in both images.
- Nothing added or missing elsewhere, apart from the stool's back-left foot noted above.

## Crops
full_stack.jpg, z_180_460_top.jpg, z_180_460_mid.jpg, z_pillar_win2.jpg, z_blend.jpg, z4_blend_top.jpg, z4_blend_bot.jpg, z4_sill_vases.jpg, z3_lower_edge.jpg, z3_bulb.jpg, z4_floor_band_y280_360.jpg, z6_stool_feet_ghost.jpg
