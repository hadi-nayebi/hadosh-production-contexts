PANELS CONFIRMED 19/26
COLLAGE PAGES CONFIRMED 0/5
PANELS SEEN ONCE: yes

Fresh strict re-check 5, Unit 2 v3. Run 2026-12-13 ~02:40 EST by a fresh subagent, read-only. Coordinates are in 1280x720 panel space unless marked "collage".

Method: I diffed every panel_v3 against its groundtruth frame with numpy (max channel diff per pixel). I clustered the pixels with diff >20 inside the rim box (x 275–1120, y 60–675). I scanned the wood for long straight dark runs (L<60, ≥90 px). I checked every cluster and every flagged area visually at 3x–8x. I read each collage page at full size and zoomed into the tight spots: tag strips, the P10 balloon beside the galleon, the P23 lower balloon beside the slider, and the P25 balloon beside the era tag.

Global findings:
- Inside the tray (x 290–1105, y 75–660), every panel stays within max channel diff 40 of its frame, and almost everywhere within 20. Axis, gold ruler, discs, word tags, boats, clips and sliders match the frame. Letters are sharp, with no smears. No specks, halos, floating outlines or extra rectangles appear. No ink outlines or rim dashes are present inside the tray either; those are allowed, so their absence is not a fault.
- Previous-round faults, re-measured:
  - The solid 2 px rectangle at x 285–286/1108–1109, y 70–71/663–664 is GONE on P2–P26. Those rows and columns match the frame to within 1 level, and the rounded rim corners are intact.
  - P10 mast: diff ≤8 in 776–799,66–76. No rim line crosses the mast and there is no white zig-zag.
  - P12: diff ≤3 in 901–1000,252–262. No floating outline.
  - P23 'galleon' (image p22): diff ≤7 in 926–999,372–389. The word is sharp.
  - P1: the whole panel is within diff 19 of the frame. There is no line off the tray (397–1033,y≈305, diff ≤10), no loop on the right rim (1015–1030,380–460, diff ≤11), and no rim ink. The book pages (60–285,340–395, diff ≤19) and the keyboard look exactly as in the frame.
- Judgement call to flag, NOT counted as a fault: on P2–P26 the tray's outer edge carries a dark contour about 3–4 px wide, for example top edge y≈45–48 at x 700 (panel L≈85–103 where the frame's light lip is ≈142), and left edge x≈265–268. The frame has no such dark line; it has only a soft shadow on the wood side. The contour follows the rounded tray exactly, cuts no corner and never runs off onto the wood. It sits on the outer lip of the tray, so it is outside the listed allowed outline (objects, cards and tags inside the tray). I treated it as the tray's ink outline. If the parent rules it is not allowed, all of P2–P26 flip to OFF at those edges.

## Panels
- P1 (p01): CONFIRMED. Matches the frame everywhere (max diff 19). All previous P1 faults are gone.
- P2 (p02): CONFIRMED.
- P3 (p03): CONFIRMED.
- P4 (p04): OFF.
  - Solid near-black straight line (L≈11) across the wood at y 621–623, x 0–263 and x 1133–1279. It runs right up to the tray edge on both sides at the same y. The frame has no line there; the frame's wood at that y is identical to P5's, and P5's panel has no line.
  - Second straight dark line at y 90–92, x 145–264 and x 1132–1279, also meeting the tray edge on both sides. It is not in the frame.
- P5 (p05): CONFIRMED.
- P6 (p06): CONFIRMED.
- P7 (p07): CONFIRMED. Same frame and panel image as P6, with its own balloon.
- P8 (p08): CONFIRMED.
- P9 (p09): OFF.
  - Straight dark line at y 209–211, x 129–260 and x 1131–1279, meeting the tray edge on both sides.
  - Line at y 621–622, x 65–244 and x 1133–1258.
  - Neither line is in the frame.
- P10 (p10): CONFIRMED. The only differences are a faint grey contour around the mast tip at 773–790,57–66 (diff ≤52; it reads as an object outline, with no crossing line) and the rim-edge contour noted above.
- P11 (p11): CONFIRMED.
- P12 (p12): CONFIRMED.
- P13 (p13): CONFIRMED.
- P14 (p14): OFF. Straight near-black line at y 621–622, x 0–233, on the wood up to near the tray edge. It is not in the frame.
- P15 (p15): CONFIRMED.
- P16 (p16): OFF.
  - Straight near-black line (L≈11) at y 621–622, x 0–263 and x 1132–1279, meeting the tray on both sides. It is not in the frame.
  - Also a long straight dark run at y 514–515, x 0–176.
- P17 (p17): CONFIRMED. The 'c. 1600' tag sits about 1–2 px left of the frame's position (diff ≤40 along 653–871,93–142). The glyphs are sharp and the shift is not visible at panel scale.
- P18 (p18): CONFIRMED.
- P19 (p19): CONFIRMED.
- P20 (p20a, v2 frame): CONFIRMED. Isolated single-pixel diffs ≤26 only.
- P21 (p20): CONFIRMED.
- P22 (p21a, v2 frame): CONFIRMED. Isolated single-pixel diffs ≤26 only.
- P23 (p22): CONFIRMED.
- P24 (p23): OFF.
  - The oak-leaf card on the wood at bottom-left has wrong colours and blotches. The frame's even mid-green leaf with light veins is redrawn as a dark-green leaf with blotchy light patches, about x 2–120, y 357–505 (diff >60 on 1,675 px, bounding box x 2–112, y 361–503).
  - The key card beside it (about x 165–225, y 335–500) is softer than in the frame.
- P25 (p24): OFF. Same blotchy, recoloured leaf card: diff >60 on 1,695 px, bounding box x 0–112, y 300–519.
- P26 (p25): OFF. Same blotchy, recoloured leaf card: diff >60 on 1,670 px, bounding box x 37–112, y 361–479.

## Collage pages
- Page 2 (collage-02, P1–P5): OFF, only because P4 is OFF. The y≈621 seam is visible on the wood, at collage about y 1116, x 62–230 and 780–870.
  - Balloons match MAP word for word, with 1 per panel.
  - No balloon covers the key picture, and the tag strips are readable. The P4 strip sits on the felt above the boats, at collage 157–582 × 853–870, and does not touch the boats, tags, axis or discs.
- Page 3 (collage-03, P6–P10): OFF, only because P9 is OFF. Its lines appear on the wood at collage about y 852 and y 1116.
  - Balloons match MAP, with 1 per panel.
  - The P10 balloon ends about 3 px left of the galleon and does not cover it.
  - Strips are readable.
- Page 4 (collage-04, P11–P15): OFF, because P14 is OFF. Its line is on the wood at collage about y 1116, x 62–210.
  - Balloon words match MAP exactly.
  - P11 and P15 each hold both MAP sentences in ONE balloon. MAP's " / " is honoured as a line split, not as two balloons. This is within ≤2 balloons; flag it if two balloons were intended.
  - The P15 strip is smaller but readable at 150 dpi.
- Page 5 (collage-05, P16–P20): OFF, because P16 is OFF. Its line is visible at collage about y 279 in the P16 cell.
  - Balloons match MAP, with 1 per panel.
  - Era tags, boats and sliders are not covered, and strips are readable.
- Page 6 (collage-06, P21–P26): OFF, because P24, P25 and P26 are OFF. The dark blotchy leaf is plainly visible on the card at collage about (75–110, 870–935), (625–660, 870–935) and (1172–1210, 870–935).
  - Balloon words match MAP.
  - P23 has 2 balloons. The lower balloon's top edge (collage y≈548) clears the slider board (bottom about y 542), and the upper balloon does not touch the era tag.
  - The P25 balloon clears the 'c. 1600' tag.
  - Strips are readable and sit on the rim and wood.

## Panel coverage
Page 2 = P1–P5, page 3 = P6–P10, page 4 = P11–P15, page 5 = P16–P20, page 6 = P21–P26. Each of P1–P26 appears exactly once.
