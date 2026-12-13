P9: CONFIRMED
PAGE 3: CONFIRMED

Fresh strict re-check 7 (v3), 2026-12-13 ~03:35 EST. Read-only apart from this file. All coordinates are in the 1280x720 panel space unless marked "collage px".

## P9 (panels_v3/p09.jpg vs groundtruth/v1/p09.jpg)
- **Old ruler line at y≈361–365 is gone.** Mean luminance per row, panel, x 0–240: y355–371 is 95–99 with no dark dip (the frame runs 81–98 there). Panel, x 1187–1280: y355–371 is 76–79, flat with no dip. There is no dark band.
- **Whole-wood scan.** Searched the area outside x270–1128 / y50–682 for dark runs (>25 below a 15 px median) that are not in the frame. **No vertical runs.** The horizontal components are the stylised wood grain: mean thickness 1.2–2.5 px, slopes −0.19 to +0.09, curvature/residual up to 18 px. At 2x zoom (x0–280, y290–380 and y500–620, plus the right strip x1120–1280) they are wavy strokes with tapered ends. None is a flat, constant-thickness ruler line like the old one. Caveat: several strokes run long (about 150–260 px across the whole left strip, for example y≈512 x30–250, y≈305 x0–232, y≈595 x0–263). They are slightly curved and tapered, but longer than "short". I judge them within the allowed grain styling. Flag this if the bar for "short" is strict.
- **Inside the tray (x280–1118, y60–672) matches the frame.** Grey-level |diff| mean 1.14, 99th percentile 4.0, 0 px >60. RGB max-channel diff max 21, 0 px >30, no blobs of 4 px or more. That means no specks, halos, blotches or smeared letters.

## Page 3 (check_v3/collage-03.png, 1754x1240, P6–P10)
- **Regression diff inside the tray (x280–1118, y60–672), panels_v3 vs frames:**
  - P6: mean 1.25, max 17, 0 px >30
  - P7: mean 1.25, max 17, 0 px >30
  - P8: mean 1.23, max 63, 3 isolated px >30, no blob of 4 px or more
  - P9: mean 1.14, max 21, 0 px >30
  - P10: mean 1.10, max 44, 3 isolated px >30, no blob of 4 px or more
  - Result: no regression.
- **Each panel in the collage was matched back to its panels_v3 source** (median |diff| 1–2 grey levels). Panel placement in collage px: P6 (59,75,w535), P7 (61,389,w532), P8 (606,75,w1090), P9 (59,722,w810), P10 (885,722,w811). The only overlays found were one balloon and one tag strip per panel.
- **Balloon count:** 1 per panel (≤2 OK).
- **Balloon words match MAP.md exactly** (read visually at 1100 px):
  - P6 "But suppose you only had the numbers."
  - P7 "What could they tell you about the meanings of the words?"
  - P8 "Look at four and eight. Eight is twice four."
  - P9 "Was there anything in the word galleon that meant twice a yacht?"
  - P10 "Watch what happens if we trade two labels."
  - This was not OCR-verified character by character.
- **Balloon boxes stay clear of the key picture:**
  - P6 x32–811 y18–137, P7 x27–907 y15–195: both over the empty top of the tray, above the axis (numbers sit at about y≈505).
  - P8 x29–859 y14–195: over the top-left of the tray, clear of the hinged rod and axis.
  - P9 x31–888 y14–195: clear of the galleon (x≈909–1061, top ≈y189) and the yacht.
  - P10 x27–709 y14–195: the galleon's left edge is at x≈713, so the gap is only about 4 px at the balloon's right scallop (checked at 1.5x zoom: it does not touch). Tight but not covering.
- **Tag strips are readable** and sit at the bottom-left over the tray's lower rim and wood only:
  - P6 x22–1036 y646–701
  - P7 x17–1037 y650–706
  - P8 x10–509 y686–714
  - P9 x11–684 y673–711
  - P10 x12–699 y673–711
  - None covers boats, tags, the axis or discs.
- **Style note (not a fault):** the wood grain differs between panels. P9 uses long, smooth, wavy cel strokes. P6, P7 and P10 use shorter, squiggly strokes. Both fall within the allowed softened-cel styling. They could be unified later for consistency.
