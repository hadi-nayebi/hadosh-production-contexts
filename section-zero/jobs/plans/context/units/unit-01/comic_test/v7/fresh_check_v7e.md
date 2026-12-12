# Fresh check v7e — P10 (comic_test/asp_v7h/p10.jpg vs groundtruth/v1/p10.jpg)

Checked 2026-12-12 16:2x EST by a fresh read-only worker. Both images resized to 1280x720 (comic source 2048x1152, LANCZOS). Crops: `comic_test/v7/check_e/`.

## Verdict: LOOK (0 content, 1 look)

## Previous findings
1. **Upper-left darkening: FIXED. Haze/softness: only PARTLY fixed.**
   - Luma mean in x0-220 y0-330: GT 92.5, comic 89.2 → −3.3 (was −7 to −10). RGB GT [129.9 95.6 52.0] vs comic [126.0 92.1 49.4]. Brightness drift is gone.
   - Still softer and flatter than GT, and against the trend of the rest of the panel:
     | region | high-freq detail ratio comic/GT | contrast (sd) ratio | mean diff |
     |---|---|---|---|
     | UL x0-220 y0-330 | **0.74** | **0.93** | −3.5 |
     | shelves | 1.73 | 1.14 | +1.3 |
     | right pots | 1.80 | 1.14 | +0.5 |
     | table | 1.50 | 1.03 | −0.7 |
     | cabinet | 1.88 | 1.12 | +1.6 |
     | whole frame | 1.43 | 1.01 | −0.7 |
   - Everywhere else the comic gains detail and contrast (ink); the UL window loses about 26% detail and 7% contrast. `panes_zoom.jpg` shows the panes and the foliage behind them blurred and foggy next to GT's crisp mullions and leaves. `left_1to1.jpg` (1:1): side by side the left window reads softer and slightly foggy. That's mild, but a viewer comparing the two would notice it. The speckled panes from the last check are gone.
2. **Plank-like strokes below the sill (x125-195, y345-415): FIXED.** `below_sill.jpg`: plain plaster wall behind the stool/brush jar, no dark strokes. Mean 63.7 vs GT 66.7 (−3.0).

## New / seam check
- **Seam where the left region meets the inked rest (x≈200-220, y0-240):** a blurred-diff column runs −12 to −17 darker than GT along the right frame of the left window and the left edge of the pillar (columns either side are about −2 to −8). `boundary_x200_260.jpg` and `src2048_pillar_edge.jpg` (native source) show a ragged, speckled dark fringe along the pillar's left edge and a dotted halo around the back grey vase on the sill. GT edges there are clean. It's barely visible at 1:1 and clear at 2-4x zoom. Together with the softness above it, this is where the uninked left area meets the inked area.
- No doubled objects, misalignment, missing or added objects found. Window mullions, sill, vases, plant, bowl, stool, brush jar and second window all line up with GT (`seam_band.jpg`, `left_1to1.jpg`).

## Content confirmations (all OK)
- Bare clear bulb on a brass/copper screw base, lit, on top of the computer: yes (`computer_bulb.jpg`). The comic glow is less strong than GT but the bulb reads as lit (filament and highlight). Accepted as cel style.
- LANGUAGE MODELS sign: yes.
- Fork diagram on the green screen: yes (one line splitting in two, nodes).
- Plaster walls, no stone or brick: yes.
- Ivy only in the top-left corner, none on the pillar between the windows: yes, in both.

## What to fix to reach CONFIRMED
Sharpen/re-derive the UL window (x0-220, y0-330) from the GT frame so its detail ratio is ≥1.0 (match the panel's ink treatment lightly, or at least not softer than GT). Clean the speckle fringe along the pillar edge (x≈200-220, y0-240) and the halo around the back sill vase, so the boundary between the left region and the inked rest has no dotted or ragged line.
