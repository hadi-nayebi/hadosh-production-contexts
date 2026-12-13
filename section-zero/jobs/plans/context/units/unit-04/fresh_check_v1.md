# Unit 4 storyboard v1: fresh-worker panel check

Checked 2026-12-12 ~22:40 EST by a fresh worker that did not build the PDF. I put each frame and its comic panel side by side at full 1280 px (made with PIL, kept in /tmp only) and zoomed into arrows, tags, the snapshot card and the hub. I sampled arrow colours by pixel. I read the balloons from the 100 dpi page renders (/tmp/u04/fc) and from new 200 dpi renders of pages 3–6.
Inputs: groundtruth/v1/p01–p18.jpg (+ p08_peak.jpg as a reference only), panels_v1/p01–p18.jpg, unit-04-storyboard-v1.pdf (pages 2–10), desc_v1.json, TRANSCRIPT_LOCKED.md.

Identity checks:
- p08.jpg equals raw/08380.png (279.33 s). The max difference is 9 grey levels, which is JPEG noise.
- Frames p11 and p12 have the same md5. So do frames p14, p15 and p16.
- Frames p13 and p18 differ from p10 only in the placeholder caption and skeleton-tag box (42,39)–(1079,417). Frame p17 differs from p14 in the caption area AND in a new hub marker (see P17).
- Comic panels p10/p13/p18 are one file, p14–p17 are one file, and p11/p12 are one file. This matches the declared reuse.

## Comic panel vs frame

| panel | verdict | issues |
|---|---|---|
| P1 | CONFIRMED | Look notes only: the tray rim is inked as two concentric bands (the frame has one rim plus a soft inner lip), and the out-of-focus table top gets ink grain lines. Objects, labels ("History", "Size", "[6, 2]"), boats, book and cards all match. |
| P2 | CONFIRMED | The blue grid, "[6, 2, 0]", the boats, the stem and the soft window background match. |
| P3 | CONFIRMED | Minor: a dark band is drawn under the tray's front rim. "[6, 2, 3]", "SPEED↑", the grid, the bent arrow and the boats match. |
| P4 | OFF (content + look) | The orange **dashed** drop line from the speedboat to the tray ring is redrawn as a dark **chain-link** line. The comic adds a brown cast-shadow ellipse under the hovering speedboat that the frame does not have. The speedboat hull is pale cream with a thin brown stripe; in the frame it is red-brown/maroon. |
| P5 | OFF (look) | The blurred background is partly sharpened: the window mullions get black ink outlines, and the yellow-green foliage in the left window is gone (it becomes flat window panes). The speedboat hull is lighter than the frame's maroon. |
| P6 | CONFIRMED | The book gets inked page lines (style). Both drop lines (orange dashed and teal), the dots, "SPEED↑" and the boats match. |
| P7 | OFF (look) | Arrow colour: the frame's arrows are dark blue-teal, ≈(26,73,73). The comic's are green-teal, ≈(24,78,57) to (38,110,90). The frame's one distinct **bright green** arrow down to coracle, ≈(31,115,67), becomes the same teal as the rest, so it no longer stands out. All 12 tags are present, spelled correctly and placed correctly (the frame has 12: no cutter yet). |
| P8 | OFF (content) | **Invented grid on the tray surface.** The frame's tray at 279.33 s is plain; only the snapshot card shows a gridded tray. **Snapshot card degraded:** the card's houseboat is missing, its labels are illegible blurs (the frame's card has readable runabout…cutter), the card's arrows are thick dark blobs, and its orange arrow is lost. The 13 main tags are correct and appear once each. |
| P9 | OFF (content) | **Invented arrowhead + cast shadow** on the tray below the "cutter" tag (≈x495, y580). In the frame the thin teal line just ends there, with no head and no shadow. The thumbnail card is OK. 13 tags are correct. |
| P10 | CONFIRMED | Faded tags, the bold shaft, the longship/galleon highlight arrows, and the green houseboat/cutter tags all match. 13 tags are correct. |
| P11 | CONFIRMED | Real black frame. The caption area is blacked out and the grey skeleton tag is kept. |
| P12 | CONFIRMED | Same as P11 (same frame). |
| P13 | CONFIRMED | Reuse of P10. The frame equals p10 apart from the placeholder caption/tag. |
| P14 | OFF (content + look) | The houseboat and cutter tags are **saturated bright green with a pink/magenta glow**. In the frame they are pale muted green with no glow. The comic adds a **large arrowhead** at the bottom of the bold shaft, pointing into the cutter tag; in the frame the shaft has a rounded end near coracle and no head. "[ size, history, speed ]" is correct. |
| P15 | OFF (content + look) | Same image and frame as P14, so the same issues. |
| P16 | OFF (content + look) | Same image and frame as P14, so the same issues. |
| P17 | MISSING (+ P14 issues) | The frame has a new element at the hub: a **thin vertical line rising above the hub with right-angle (perpendicular) markers** (≈x497–515, y155–235). This is the "no direction left" test and is absent from the reused P14 comic. It also carries P14's glow, bright-tag and arrowhead issues. |
| P18 | CONFIRMED | Reuse of P10. The frame equals p10 apart from the placeholder caption/tag. |

Tags: where the frame has 13 (P8–P10, P13–P18), the comic has all 13 exactly once, all spelled correctly: speedboat, runabout, hovercraft, yacht, trireme, longship, galleon, carrack, kayak, canoe, coracle, houseboat, cutter. "houseboa" is cut off by the overlapping cutter tag in both frame and comic, so that is not a defect. P7 has 12 in both. Other text is correct too: "[6, 2]", "[6, 2, 0]", "[6, 2, 3]", "SPEED↑", "History", "Size", "[ size, history, speed ]".

Arrow hue (look note, not counted separately): the blue-teal → green-teal shift seen in P7 is also present in P8 and P9, ≈(30,77,62) to (46,101,83) vs the frame's (25,72,76). In P10 and later the shift is small.

## Balloons and collage pages

Transcript: the balloon words equal TRANSCRIPT_LOCKED.md exactly. desc_v1.json balloon_text for P2–P18 joins to the locked B036 s2–B048 text with an exact string match, and the lettered balloons on pages 2–10 read the same. P4 and P6 put two sentences in one balloon, as intended. P1's "You guessed it again." is the declared Unit 3 hinge-in, not a duplicate. No panel has more than 2 balloons. Cosmetic only: the "up?" in "Where does that purpose show up?" is lettered in a slanted glyph (pages 5 and 9).

Issues (balloon touching or covering content):
1. Page 3, P8: the balloon's left scallop touches or just overlaps the right edge of the "trireme" tag.
2. Page 5, P13: the balloon "But the houseboat was designed to be a home." covers the faded runabout/kayak arrow shafts left of the hub, and touches the bottom of the "runabout" tag and the top of the "kayak" tag.
3. Page 5, P14: the second balloon "This way changes its history." covers the right end of the "carrack" tag (reads "carrac").
4. Page 5, P15: the balloon "Lift it, and its speed changes." clips the right end of the "hovercraft" tag.
5. Page 6, P17: the balloon "Where could its arrow go?" clips the right end of the "hovercraft" tag.
6. Page 8 (collage 2/4), P8 inset: the same contact with the "trireme" tag as in item 1.
7. Page 9 (collage 3/4), P13 large: the same as item 2. The balloon sits over the faded arrow shafts and touches the runabout and kayak tags.
8. Page 9, P14 inset: the same as item 3. "carrack" is covered.
9. Page 9, P15 inset: the same as item 4. "hovercraft" is clipped.
10. Page 10 (collage 4/4), P17 large: the same as item 5. "hovercraft" is clipped.

Not counted (OK):
- The collage panel-number tags ("2 · B036 · 251.4 s …") all sit on the table or on the black card and cover no content.
- The P7, P16, P17 (lower balloon) and P18 balloons sit on the tray front/right end or background, and come close to "carrack" without overlapping it.
- The P11/P12 balloons are on black.

## Smallest fix list for v2
1. P4: put back the orange dashed drop line, remove the speedboat shadow, and restore the red-brown hull.
2. P5: keep the window background soft (no ink on the mullions) and keep the foliage.
3. P7–P9: restore the dark blue-teal arrow hue. In P7, keep the coracle-bound arrow bright green.
4. P8: remove the tray grid and redraw the snapshot card from the frame (houseboat, readable labels, orange arrow).
5. P9: remove the arrowhead and shadow under the cutter.
6. P14–P17: pale tags with no glow, and no arrowhead on the shaft. P17: draw its own comic with the vertical line and right-angle markers at the hub.
7. Balloons: move the P13 upper-left balloon off the arrows and tags, the P14 second balloon off "carrack", and the P15 and P17 top balloons off "hovercraft". Give P8's balloon a few px of clearance from "trireme". The collage pages use the same placements, so the same moves fix them.

COUNT: CONFIRMED=9 OFF=8 MISSING=1 NEW=0 of 18; COLLAGE_ISSUES=10
