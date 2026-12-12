# Fresh check: p10 asp_v7h compared with groundtruth/v1/p10 (strict, read-only)

Checked 2026-12-12 16:3x EST. Both images resized to 1280×720. The comic is shifted +4 px so it lines up with the frame, and every metric uses that alignment. Detail ratio is the mean absolute gradient, comic divided by frame. Lum is the mean grey level. Crops are in `check_h/`.

## Verdict: LOOK (0 content, 1 look)

The v7h rebuild changed only x 0–428 (the diff against v7g has zero changed pixels at x ≥ 480). It **fixed the previous fault**: the back stool feet and the floor band at y 305–352. The new block's **right edge at x ≈ 404–430** now shows the same kind of seam, running vertically.

## Fixed since v7g (pass)
- **Back stool**: four clean legs and a clean cross-brace. There are no doubled outlines and no ink scratches at the feet, and the back-left leg is present (`z_stool_feet.jpg`, `z_seam.jpg`).
- Floor band x 265–420, y 280–352 (10–25 px rows):

| x | y | lum comic/frame | Δ | detail |
|---|---|---|---|---|
| 180–265 | 280–352 | 54.8/54.4 … 62.9/62.6 | +0.2…+0.5 | 1.26–1.45 |
| 265–340 | 280–352 | 35.0/34.9 … 33.7/31.4 | +0.1…+2.3 | 1.41–1.55 |
| 340–420 | 280–352 | 34.5/35.6 … 68.2/67.0 | −1.2…+1.2 | 1.23–1.34 |

- The low-left block (x 0–268, y 300–570) passes: there is no edge at x = 268 or at y = 300.
- **Table back edge** is clean along x 300–1250. At y 352 it is darker (81.5 vs 92.0) because of the comic's intended ink outline on the table edge. There is no doubling and no blur.
- **Sill vases** have no halo (`z_sill_vases_stools.jpg`).

## The one LOOK fault: right edge of the rebuilt block, x ≈ 404–430, y ≈ 200–350
- **Soft feather strip x 404–420.** Detail is 0.57–0.68 over y 280–340, with lum −3.5 to −4.5. Higher up (y 200–260) detail is 0.66–0.86. The back stool's rear-right leg and diagonal brace are smeared and ghosted here, while the frame shows them crisp (`z_feather_6x.jpg`, `z_x400_420_feather.jpg`).
- **Smooth floor turns into scratched floor at x ≈ 425.** Left of it, the floor boards are smooth and photo-like (the rebuild). Right of it, the old comic's black ink-scratched boards start straight away, on a floor that is continuous in the frame with no natural edge there. Floor x 420–460, y 305–330 is **lum 99.5 vs 108.7 (Δ −9.2, over the 5 limit)**. Column means for x 410–460 are Δ −4.3 to −6.1. The sun patch itself matches (145.9 vs 147.7), so the darkening comes from the ink scratches between boards (`z_x420_seam.jpg`, `z_seam.jpg` right side). Viewed side by side, it is the same smooth-to-scratched switch that v7g had, now vertical.
- **Fix suggestion:** extend the frame rebuild right to the sign-table leg / cabinet base (about x 470–480) for y 280–352, or put the feather on boards that are already plain. Keep detail ≥ 0.9 in the feather.

## Minor note (not counted; unchanged since v7g and passed before)
- **Paper card.** The paper is slightly blotchy/mottled and the fork stroke is softer than in the frame. Paper is detail 0.86, Δ −5.3; pencil is 0.77, Δ −5.4 (`z_paper_pencil.jpg`). At 1× it reads as a little soft. Retouch it only if the panel is being touched anyway.
- Table surface lower right is detail 0.59 and the table middle is 0.76. This is smoother cel-shaded wood, which is intended comic stylisation and is ignored.

## Content (all pass)
- **Bulb**: a bare clear bulb with a visible filament, a brass coil collar and a pale base. It sits lit on top of the computer (`z_computer_bulb.jpg`); its glow is a little weaker than the frame's, which is acceptable.
- **Sign** reads LANGUAGE MODELS.
- **Screen** shows the fork diagram with a small node dot at the junction and no orange ring. The paper shows the dashed fork with the orange ring, as in the frame.
- **Walls** are plaster, with no stone or brick. **Ivy** is in the top-left corner only; top right is a potted plant on the shelf in both images.
- **Nothing added or missing**: pots, shelves, both stools, cabinet, book, 1, 2, 3…, WORDS, cloth, brush jar, bowl, lidded jar, paper, pencil and keyboard are all present.

## Crops (check_h/)
side_full.jpg, z_seam.jpg, z_block.jpg, z_left.jpg, z_right_top.jpg, z_table.jpg, z_x420_seam.jpg, z_stool_feet.jpg, z_x400_420_feather.jpg, z_feather_6x.jpg, z_paper_pencil.jpg, z_computer_bulb.jpg, z_sill_vases_stools.jpg
