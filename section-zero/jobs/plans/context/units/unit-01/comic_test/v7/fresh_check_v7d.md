# Fresh check v7d — asp_v7h p10 + p14 vs groundtruth/v1 (2026-12-12 16:20 EST)

Fresh read-only checker. Both images were resized to 1280x720 (LANCZOS). I ignored the intended comic ink outlines and cel shading.
Crops are in `comic_test/v7/check_d/`. In each side-by-side, the frame is on the LEFT and the comic on the RIGHT.

## p10 — LOOK (0 content, 2 look)

What the earlier check flagged:
1. **Plank strokes on the lower-left wall (x 0–130, y 300–560): mostly gone, but some remain.** The wall left of the stool is plain plaster now. A small group of dark hatch/plank strokes is still on the wall below the sill, just right of the stool's top and behind its legs, at about **x 125–195, y 345–415**. The frame shows smooth shadowed plaster there. In `p10_sillgap_zoom.jpg` they are clearly visible, and they are faintly visible in `p10_sbs.jpg`. Region mean: frame 94.0, comic 91.2.
2. **Upper-left wall/window: NOT fixed. It has become a haze/blur patch.** The ivy and the left window (about x 0–200, y 0–330) look foggy and washed out. The ivy is a ghosted translucent smear (still present, not missing), and the panes carry dotted halftone speckle. A viewer notices this side by side as a soft, washed-out corner. Evidence:
   - 320x180 block (0,0): **−10.2** brightness against the frame. Every other block is within ±2.
   - Block (0,180): −7.1.
   - ivy_zoom (0,0,220,200): frame mean/std 102.7/57.5, comic 92.5/45.8, so the corner lost both contrast and brightness.
   - Crops: `p10_leftwall_up.jpg`, `p10_ivy_zoom.jpg`.

Required items:
- Bare clear bulb on a brass screw base and foot, sitting on the computer and lit (warm filament, mild glow): **OK**. The glow halo is weaker than the frame's, which is acceptable for comic style (`p10_computer.jpg`).
- LANGUAGE MODELS sign: **OK**.
- Fork diagram on the green screen: **OK**.
- Walls are plaster, with no stone or brick: **OK**.
- Pillar between the windows is plain plaster with no ivy: **OK**.
- No objects added or missing. These are all present: pots, shelves, stools, book, 1, 2, 3…, WORDS, cloth, paper with the fork sketch, pencil, keyboard.
- Overall brightness: frame 77.3, comic 76.2.

Fix needed: redo the top-left corner (ivy and left window, x 0–220, y 0–330) at the frame's sharpness and brightness, then smooth the leftover strokes at x 125–195, y 345–415 into plain shadowed plaster.

## p14 — CONFIRMED (0 content, 0 look)

- **White/cream flecks across the tray: gone from the tray floor.** About 15–20 one-to-two-pixel specks remain along the inner top wall of the tray (y ≈ 350–360, x 450–1000). They show only in the 4x zoom `p14_topwall_zoom.jpg` and are not visible at 1x side by side, so I did not count them.
- Far table's wooden front at the top: **visible**. Strip mean (y 0–45): frame 64.4, comic 59.6, so Δ −4.8, inside the ~5 limit but close to it.
- Brightness:
  - Whole image: frame 106.8, comic 106.9.
  - All 16 blocks are within ±3.2.
  - Tray interior RGB: frame (186.7, 175.2, 153.3), comic (188.3, 176.4, 153.9).
  - Tray rim RGB: frame (148.5, 156.6, 131.7), comic (145.1, 153.0, 129.7).
  - Left sunlit tabletop mean: 99.5 in both.
- Objects: book, tray, computer edge and keyboard are all present, with nothing added. The tray reads a little deeper because of the inked inner-wall lines. That is comic style, not a content change.
- Crops: `p14_sbs.jpg`, `p14_tray2.jpg`, `p14_topleft.jpg`.
