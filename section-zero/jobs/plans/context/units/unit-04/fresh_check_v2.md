# Unit 4 storyboard v2: fresh-worker panel check

Checked 2026-12-12 ~22:55 EST by a fresh worker that did not build the PDF and did not do the v1 check. I put each frame above its comic panel at full width (PIL, /tmp only), zoomed into the drop lines, the hub, the snapshot card, the tags and the bracket, and averaged arrow-fill colours over fixed boxes. I read the balloons from my own renders of the PDF: pages 2–10 at 100 dpi and 200 dpi (/tmp/fc3, /tmp/fc4), with zoomed crops of every balloon that comes near content.
Inputs: groundtruth/v1/p01–p18.jpg (p08_peak.jpg not used as a panel), panels_v2/p01–p18.jpg, unit-04-storyboard-v2.pdf (18 pages), desc_v1.json, TRANSCRIPT_LOCKED.md, fresh_check_v1.md. I re-checked every v1 issue on the pixels; I did not take v1's word for any of them.

Identity checks (md5):
- Frames: p11 = p12; p14 = p15 = p16.
- Panels: p10 = p13 = p18; p14 = p15 = p16; p11 = p12. P8 and P9 are different files.
- These match the declared reuse.

## Comic panel vs frame

| panel | verdict | issues |
|---|---|---|
| P1 | CONFIRMED | Style only (the rim is inked as a double band, the table gets grain lines). "History", "Size", "[6, 2]", both boats, the bent arrow, the book and the cards all match. |
| P2 | CONFIRMED | The blue grid, "[6, 2, 0]", the boats, the stem and the soft window background match. |
| P3 | CONFIRMED | "[6, 2, 3]", "SPEED↑", the grid, the bent arrow, the stem and both boats match. Minor: the top speedboat hull is a little lighter brown than the frame's maroon. |
| P4 | CONFIRMED | v1 issues fixed: the orange **dashed** drop line from the speedboat to the ring is back, the hull is maroon (from a frame patch), and the shadow is gone. The teal drop line, the dots, "SPEED↑" and the houseboat match. |
| P5 | CONFIRMED | v1 issues fixed: the background is soft again (no inked mullions) and the yellow-green foliage in the left window is back; the speedboat is maroon. The drop lines, the ring and "SPEED↑" match. |
| P6 | CONFIRMED | Both drop lines (orange dashed and teal), both dots, "SPEED↑" and the boats match. Minor: the speedboat hull is a little lighter than in the frame. |
| P7 | OFF (look) | Not fixed from v1. In the frame, the short arrow from the hub down to coracle is a distinct **bright green**, avg ≈(37,113,64), against the dark blue-teal of the others, ≈(28,72,73). In the comic all arrows are one lighter green-teal, ≈(41,101,86) right of the hub, and the coracle arrow ≈(38,100,74) is about the same hue as the rest, so it no longer stands out. All 12 tags are present and correctly placed and spelled (the frame has 12; no cutter yet). |
| P8 | CONFIRMED | v1 issues fixed: the tray is plain (no invented grid). The snapshot card is the frame's own pixels: houseboat present, labels readable (runabout … cutter), orange arrow present. The orange speedboat arrow, the gold vertical arrow to coracle and all 13 tags (each once) match. Look note: the arrows have the same green-teal hue shift as P7 (≈(35,84,69) vs the frame's (28,72,73)), but no distinct element is lost. |
| P9 | CONFIRMED | v1 issue fixed: there is no arrowhead or shadow under "cutter"; the thin line just ends, as in the frame. The thumbnail card matches. 13 tags are correct. Look note: same hue shift as P8. |
| P10 | CONFIRMED | Faded tags, the bold shaft, the dark longship/galleon arrows, and the green houseboat/cutter tags all match. 13 tags are correct. |
| P11 | CONFIRMED | Real black frame. The caption area is blacked out and the grey skeleton tag is kept. |
| P12 | CONFIRMED | Same as P11 (same frame). |
| P13 | CONFIRMED | Reuse of the P10 comic. The frame differs from p10 only in the placeholder caption, which is an intended omission. |
| P14 | CONFIRMED | v1 issues fixed: the houseboat and cutter tags are pale muted green with no glow, the shaft has no added arrowhead, and "[ size, history, speed ]" is the frame's own text (same position and letters). |
| P15 | CONFIRMED | Same image and frame as P14. |
| P16 | CONFIRMED | Same image and frame as P14. |
| P17 | CONFIRMED | v1 MISSING fixed: the thin vertical test line above the hub and the right-angle markers are present, at the same place and size as in the frame (zoomed at 3×). The caption is an intended omission. Other content is as in P14. |
| P18 | CONFIRMED | Reuse of the P10 comic. The frame differs from p10 only in the placeholder caption. |

Tags: where the frame has 13 (P8–P10, P13–P18), the comic has all 13 exactly once and all spelled correctly: speedboat, runabout, hovercraft, yacht, trireme, longship, galleon, carrack, kayak, canoe, coracle, houseboat, cutter. "houseboa" is cut off by the cutter tag in both frame and comic, so that is not a defect. P7 has 12 in both. Other text is also correct: "[6, 2]", "[6, 2, 0]", "[6, 2, 3]", "SPEED↑", "History", "Size", "[ size, history, speed ]".

## Balloons and collage pages

Words: every balloon on pages 2–6 and 7–10 reads exactly the TRANSCRIPT_LOCKED.md text (B036 s2–B048), plus the declared Unit 3 hinge-in "You guessed it again." on P1. P4 and P6 put two sentences in one balloon, as intended. No panel has more than 2 balloons. Where a panel has 2, they read in transcript order (P13 left→right, P14 upper-right then lower-left, P17 top then bottom).

All five v1 balloon problems are fixed: P8 no longer touches "trireme", P13 no longer sits on the arrow shafts or the runabout/kayak tags, P14 is off "carrack", and P15 and P17 are off "hovercraft".

New issues (the balloons were moved to the tray front, and a few now touch content):
1. Page 3, P7: the balloon covers the bottom of the thin vertical stem, where it meets the tray (the stem is drawn through it faintly). The top scallops sit about 2 px under the "houseboat" tag.
2. Page 3, P8: the balloon covers the stem's foot on the tray below "cutter". Its top scallops are about 1–3 px from the cutter tag's bottom edge.
3. Page 4, P9: the balloon's top scallops **touch** the bottom of the "houseboa" and "cutter" tags and cover the stem's foot.
4. Page 5, P13: the left balloon's top scallops **touch** the bottom of the "houseboa" and "cutter" tags and cover the stem's foot.
5. Page 6, P18: the balloon's top scallops **touch** the bottom of the "houseboa" and "cutter" tags and cover the stem's foot.
6. Page 8 (collage 2/4), P7 large: same as item 1.
7. Page 8, P8 inset: same as item 2.
8. Page 9 (collage 3/4), P13 large: same as item 4. The balloon meets the bottom of the houseboat and cutter tags.
9. Page 10 (collage 4/4), P18 inset: same as item 5.
10. Page 8, P9 inset: same as item 3. The balloon touches the bottom of the houseboat and cutter tags.

Checked and OK: P1–P6, P10, P14 (both balloons are clear of "carrack" and the bracket), P15, P16 (the balloon is ~5 px under the bracket and does not cover it), P17 (the top balloon is clear of "trireme"; the lower one is ~10 px clear of "carrack"), and P11/P12 (on black). The collage number tags ("2 · B036 · 251.4 s …", "16 · B046 …", "18 · B048 …") sit on the table, the background or the black card and cover no content.

Smallest fix: move the bottom balloons on P7, P8, P9, P13 and P18 down or sideways by about 10–20 px (at panel scale), so that their tops clear the tag bottoms and the stem's foot on the tray. The collage pages reuse the same placements, so they get fixed with them. For P7, also restore the bright-green coracle arrow and the dark blue-teal arrow hue (a frame patch at the hub, as in P4/P5).

COUNT: CONFIRMED=17 OFF=1 MISSING=0 NEW=0 of 18; COLLAGE_ISSUES=10
