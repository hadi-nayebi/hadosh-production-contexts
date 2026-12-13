# Unit 4 storyboard v2 (balloons re-placed): fresh-worker re-check v4

Checked Sat 2026-12-12 ~23:38–23:55 EST by a fresh subagent. I did not build the PDF and did not do the v1–v3 checks. v3 was used only as the list of things to re-test.
Method: each groundtruth/v1 frame was put next to its panels_v2 panel at the same size (PIL, scratch in /tmp/fc6) and viewed. Balloons were read from /tmp/u04/fc5 (100 dpi) and from my own 200 dpi render of PDF pages 2–10 (pdftoppm, /tmp/fc6/h-*.png). Every close spot was measured in pixels: I classified rows/columns of the 200 dpi pages (dark outline / green stem / tag fill) to find where the stem or tag ends and where the balloon outline starts. Gaps are given at 100 dpi (200 dpi ÷ 2). Touching = ≤2 px at 100 dpi. Nothing was edited. No commits, no messages.
File state: panels_v2/* 22:55 EST (unchanged since v3). PDF and fc5 renders 23:36 EST. Reuse identities (md5): panels p10=p13=p18, p14=p15=p16, p11=p12, as declared.

## Comic panel vs frame

| panel | verdict | issues |
|---|---|---|
| P1 | CONFIRMED | "History", "Size", "[6, 2]", both boats, bent arrow, book and cards match. |
| P2 | CONFIRMED | Grid, "[6, 2, 0]", boats, stem and soft background match. |
| P3 | CONFIRMED | "[6, 2, 3]", "SPEED↑", grid, bent arrow, stem and boats match. |
| P4 | CONFIRMED | Dashed orange and teal drop lines, ring, "SPEED↑" and the speedboat match. |
| P5 | CONFIRMED | Drop lines, ring and "SPEED↑" match. |
| P6 | CONFIRMED | Both drop lines, both dots and "SPEED↑" match. The speedboat hull is a bit darker (look only). |
| P7 | CONFIRMED | All 12 tags, the bright green coracle arrow and the orange speedboat arrow match. The long arrows have the known slight green hue shift (look note, as in v3). |
| P8 | CONFIRMED | The snapshot card, the orange/gold arrows and all 13 tags match. |
| P9 | CONFIRMED | The thumbnail card, the 13 tags and the line ending under "cutter" match. |
| P10 | CONFIRMED | Faded tags, bold shaft, and the green houseboat/cutter tags match. |
| P11 | CONFIRMED | Black frame. The caption area is blacked out and the grey skeleton tag is kept (convention). |
| P12 | CONFIRMED | Same as P11. |
| P13 | CONFIRMED | Reuse of P10. The placeholder caption is left out on purpose. |
| P14 | CONFIRMED | Green houseboat/cutter tags and "[ size, history, speed ]" match. |
| P15 | CONFIRMED | Same image and frame as P14. |
| P16 | CONFIRMED | Same image and frame as P14. |
| P17 | CONFIRMED | The thin vertical test line and the right-angle mark above the hub are there. The caption is left out on purpose. |
| P18 | CONFIRMED | Reuse of P10. The caption is left out on purpose. |

## Balloons and collage pages

**Words.** Every balloon matches TRANSCRIPT_LOCKED.md word for word (B036 s2–B048), plus the declared hinge-in "You guessed it again." on P1. B039 is now one balloon on P7 instead of two, still verbatim. B043 is split P11/P12, B044 is two balloons on P13, B045 is split P14 (2) / P15 (1), and B047 is two balloons on P17. No panel has more than 2 balloons.

**Fixed since v3 (re-measured):**
- Stem feet on P7, P9, P10, P13, P18 now have a visible gap: about 4 px on P7 and 3.5–4 px on P9, P10, P13 and P18.
- P16's balloon clears the handwritten readout by about 4 px.
- P11 and P12: the balloons clear the grey skeleton tag by about 19–20 px.
- Reading order on P13 and P17 is fixed. The first sentence is now the higher balloon ("But the houseboat…" above "Where does that purpose show up?", "Where could its arrow go?" above "There's no direction…"). P14 is also correct.
- P15 "Lift it…" clears the trireme tag by about 3.4 px. P17's top balloon clears trireme by about 2.8 px.
- P1–P6 balloons are clear of boats, readouts, arrows and the grid.

**Remaining issues:**

Storyboard pages:
1. Page 3, P8 "Let's keep a picture of this pattern, too.": the cutter stem touches the balloon. On the 200 dpi page the stem ends at y=1331 and the balloon outline starts at y=1334, a gap of about 1 px at 100 dpi. The other bottom balloons were moved down, but this one was not moved far enough.
2. Page 5, P13 "But the houseboat was designed to be a home.": the balloon's top scallops sit directly under the faded "carrack" tag. The tag box ends at y=462 and the outline starts at y=463–464 (200 dpi), about 0–1 px at 100 dpi, overlapping in x over most of the tag.
3. Page 5, P14 "This way changes its history.": same contact with the "carrack" tag (tag edge y=462, outline y=463–464, about 0–1 px).
4. Page 6, P17 "There's no direction left in this room that's perpendicular to all three.": same contact with the "carrack" tag (about 0–1 px).

Collage pages (same placements, same defects, checked at 200 dpi):
5. Page 8, P8 inset: the stem touches the balloon (stem ends y=839, outline y=842 at 200 dpi, about 1 px at 100 dpi).
6. Page 9, P13 large: the "But the houseboat…" balloon touches the "carrack" tag (about 1.5 px).
7. Page 9, P14 inset: the "This way…" balloon touches the "carrack" tag.
8. Page 10, P17 large: the "There's no direction…" balloon touches the "carrack" tag (about 1.5 px).

**Collage number tags:** none covers a tag, arrow, boat, readout, card or text. "7 · B039", "16 · B046" and "18 · B048" sit on the window background. Minor, not counted: "2 · B036", "13 · B044 … skeleton", "14", "15" and "17 · B047" overlap only the tray rim or the table edge.

**Smallest fix:**
- Nudge the P8 balloon down about 3–4 px at 100 dpi.
- Nudge the right-hand balloons on P13, P14 and P17 down (or left/right off the tag) by about 3–4 px, so there is a visible gap under the faded "carrack" tag.
- The collage pages reuse these placements, so the same nudges fix them.

COUNT: CONFIRMED=18 OFF=0 MISSING=0 NEW=0 of 18; COLLAGE_ISSUES=8
