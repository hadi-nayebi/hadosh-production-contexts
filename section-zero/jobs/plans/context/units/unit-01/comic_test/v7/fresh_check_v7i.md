# Fresh check v7i — P10 (asp_v7h/p10.jpg vs groundtruth/v1/p10.jpg)

Checked 2026-12-12 ~16:40 EST by a fresh read-only worker. Both images resized to 1280x720 (Lanczos). Nothing was edited except this report and the crops in `check_i/`.

## Verdict: **LOOK** (0 content issues, 0 seams; 2 look issues)

### (1) Seams / patches / doubled edges / blur / halo / misalignment — PASS
- Phase correlation shift: (0, 0), so it is aligned.
- Mean abs diff vs frame: 5.0 (`check_i/absdiff_x3.png`). No block, patch or seam structure.
- Column/row edge-energy excess vs frame: median 0.37 / 0.57. The only peaks are the outermost 1-px border (col 0, col 1279, row 0: about 4–7 L darker/brighter). That is resize/ink ringing at the image border, not an internal seam. Interior peaks are ≤2.5 and sit on real object edges (cols 589/713/756, rows 674–698 = table front edge).
- No doubled edges or halos were visible in the crops (`topleft.png`, `screen.png`, `midleft.png`, `right.png`).

### (2) Per-region brightness (≤5) and detail (≥0.9x) on a 3x4 grid — brightness PASS, detail marginal FAIL
| region | comic L | frame L | Δ | detail ratio |
|---|---|---|---|---|
| R0C0 | 102.8 | 102.5 | +0.3 | **0.88** |
| R0C1 | 53.6 | 53.3 | +0.3 | 0.92 |
| R0C2 | 40.9 | 40.7 | +0.2 | 1.00 |
| R0C3 | 64.6 | 64.3 | +0.3 | 0.92 |
| R1C0 | 77.0 | 77.0 | +0.1 | **0.87** |
| R1C1 | 95.2 | 95.2 | +0.0 | 0.97 |
| R1C2 | 77.3 | 77.4 | -0.0 | 1.03 |
| R1C3 | 72.6 | 72.4 | +0.2 | 0.91 |
| R2C0 | 86.7 | 86.5 | +0.2 | 0.90 |
| R2C1 | 88.7 | 88.7 | -0.0 | 0.99 |
| R2C2 | 107.5 | 107.4 | +0.1 | 1.08 |
| R2C3 | 62.2 | 62.1 | +0.1 | 0.99 |
- Brightness: every Δ ≤0.3 (global 77.4 vs 77.3).
- Detail (mean Laplacian ratio): two left-column cells are just under the bar. R0C0 (window/ivy) is 0.88 and R1C0 (left wall/window/stool) is 0.87. The posterize step smooths the window panes, the forest and the wall texture slightly (`topleft.png`). This is the first look issue (minor).

### (3) Content — PASS (0 issues)
- Bare clear bulb on brass base, lit, sitting on the computer: present, same as the frame.
- LANGUAGE MODELS sign on the back table: present, same lettering.
- Screen shows the green fork diagram, with no orange ring: correct.
- Card shows the fork with the orange ring, plus the pencil: correct.
- WORDS and "1, 2, 3…": present, same positions.
- Plaster walls with no stone/brick. Ivy only in the top-left corner. The framed sailboat drawings on the right wall match the frame (same crop as the frame; nothing added or missing).
- No objects were added or removed (see the stacked comparison `stack.jpg`).

### (4) Style consistency with P9/P11 — **LOOK issue**
- `neighbours_p09_p10_p11.jpg` and `neighbours_zoom_right.jpg`: P9 and P11 have bold dark ink outlines around the computer, keyboard, card, shelves and jars, and a muted cel/sepia palette. P10 has soft photographic edges, no visible outline ink, and a warmer, more saturated orange.
- Measured on 640x360:
  - Strong-edge fraction (|dx|>40): P9 0.076, **P10 0.050**, P11 0.072. The frame itself is 0.043, so P10 adds only about +16% ink over the raw frame, while its neighbours carry about +70%.
  - Mean saturation: P9 156, **P10 168**, P11 162. The frame is 170, so P10 is still at photo saturation.
- Flipping P9 → P10 → P11, P10 clearly reads as an unstyled or lightly filtered photo between two inked comic panels. It counts as a LOOK issue under the task's rule.

## Fix suggestion (not applied)
Re-style P10 with the same ink strength and palette as P9/P11. Target strong-edge fraction ≈0.07 and saturation ≈155–162, keeping brightness matched (±5 per cell). Keep left-column detail ≥0.9 (lighter posterize in R0C0/R1C0). Then re-check.
