# Unit 4 storyboard v2 (balloons re-placed again): fresh-worker re-check v5

Checked Sun 2026-12-13 ~00:00–00:25 EST by a fresh subagent. I did not build the PDF and did not do the v1–v4 checks. v4 was used only as the list of things to re-test.
Method: each groundtruth/v1 frame was put next to its panels_v2 panel at the same size (PIL montage, /tmp/fc7/cmp*.jpg) and viewed. Balloons were read from /tmp/u04/fc6 (100 dpi) and from my own 200 dpi render of PDF pages 2–10 (pdftoppm, /tmp/fc7/h-*.png). Every close spot was zoomed (×3–×6 nearest-neighbour) and measured with pixel row/column profiles on the 200 dpi pages: last pixel of the tag fill / tag edge / stem, then the first dark pixel of the balloon outline. The gap is given as clear pixels at 100 dpi (clear pixels at 200 dpi ÷ 2). Touching = ≤2 px at 100 dpi. Nothing was edited. No commits, no messages.
File state: panels_v2/* 22:55 EST (unchanged since v3/v4, same md5s; reuse p10=p13=p18, p14=p15=p16, p11=p12). PDF 23:58 EST, fc6 renders 23:58–23:59 EST.

## Comic panel vs frame

| panel | verdict | issues |
|---|---|---|
| P1 | CONFIRMED | "History", "Size", "[6, 2]", both boats, bent arrow, book and cards match. |
| P2 | CONFIRMED | Grid, "[6, 2, 0]", boats, stem, book and soft background match. |
| P3 | CONFIRMED | "[6, 2, 3]", "SPEED↑", grid, bent arrow, stem and boats match. |
| P4 | CONFIRMED | Dashed drop lines, ring, "SPEED↑", raised speedboat and houseboat match. |
| P5 | CONFIRMED | Drop lines, ring and "SPEED↑" match. |
| P6 | CONFIRMED | Both drop lines, dots and "SPEED↑" match. |
| P7 | CONFIRMED | All 12 tags, green coracle arrow, orange speedboat arrow match (known slight green hue shift, look only). |
| P8 | CONFIRMED | Snapshot card, orange/gold arrows and 13 tags incl. "cutter" match. |
| P9 | CONFIRMED | Thumbnail card, 13 tags, line ending under "cutter" match. |
| P10 | CONFIRMED | Faded tags, bold shaft, green houseboat/cutter tags match. |
| P11 | CONFIRMED | Black frame, caption area blacked out, grey skeleton tag kept (convention). |
| P12 | CONFIRMED | Same as P11. |
| P13 | CONFIRMED | Reuse of P10; placeholder caption omitted on purpose. |
| P14 | CONFIRMED | Green houseboat/cutter tags and "[ size, history, speed ]" match. |
| P15 | CONFIRMED | Same image/frame as P14. |
| P16 | CONFIRMED | Same image/frame as P14. |
| P17 | CONFIRMED | Thin vertical test line and right-angle mark above the hub present; caption omitted on purpose. |
| P18 | CONFIRMED | Reuse of P10; caption omitted on purpose. |

## Balloons and collage pages

**Words.** Every balloon matches TRANSCRIPT_LOCKED.md word for word (B036 s2–B048), plus the declared hinge-in "You guessed it again." on P1. Splits: B043 P11/P12, B044 two balloons on P13, B045 P14 (2) / P15 (1), B047 two balloons on P17. No panel has more than 2 balloons.

**Reading order.** Correct everywhere. P13: "But the houseboat…" (top-right, starts y≈73 at 100 dpi) above "Where does that purpose show up?" (left, starts y≈122). P14: "Move it this way…" (top-right, y≈73) above "This way changes its history." (left, y≈122). P17: "Where could its arrow go?" above "There's no direction…".

**Fixed since v4 (re-measured):**
- P13, P14, P17 vs the faded "carrack" tag: the v4 contacts are gone. P17's bottom balloon now clears carrack by about 4 px (storyboard) / about 5 px (page 10 large). P13/P14 right-hand balloons no longer sit above carrack.
- P8 stem on the storyboard improved from about 1 px to about 2 px, but this is still at the touching limit (see 1).
- Clear (measured): P7 stem foot ≈3.8 px, P9 stem ≈3.3 px, P18 stem ≈4.3 px, P16 readout ≈5 px, P11/P12 skeleton tag ≈20 px, P3 speedboat ≈18 px, P1–P6 clear of boats/readouts/arrows. Near the limit but clear (2.5 px): P14 right balloon vs trireme, P15 vs trireme, P17 top vs trireme, page 9 P13 large right balloon vs galleon.

**Remaining issues** (new placements created most of these: the left-hand balloons on P13/P14 were moved straight under the faded "runabout" tag):

Storyboard pages:
1. Page 3, P8 "Let's keep a picture of this pattern, too.": cutter stem ends y=1331, outline at y=1336 (x≈1606, 200 dpi) → about 2 px at 100 dpi. At the limit, so still touching.
2. Page 4, P10 "Look at the houseboat and the cutter.": the balloon's lower-left edge is next to the top-right corner of the faded "galleon" tag. Tag edge x=2024, outline x=2029 at y=365; tag top y≈361, outline (2028, 363) → about 2 px. Touching (new; not in v4).
3. Page 5, P13 "Where does that purpose show up?" (left): the top scallops touch the bottom of the faded "runabout" tag. At x=250 (200 dpi) the tag fill runs to y=238, outline starts y=240 → about 0–0.5 px, overlapping in x over roughly x 164–280. New.
4. Page 5, P13 "But the houseboat was designed to be a home." (right): the left/bottom edge touches the faded "galleon" tag (tag edge x=914, outline x=918 at y=380 → about 1.5 px) and the faded "carrack" tag (outline ends y=411, tag starts y=415 at x=940 → about 1.5 px). New.
5. Page 5, P14 "This way changes its history." (left): the top scallops touch the bottom of the faded "runabout" tag (at x=1285, tag fill to y=238, outline from y=240 → about 0 px). New.

Collage pages (checked at 200 dpi; inset panels are scaled to ≈0.67, so storyboard gaps shrink there):
6. Page 8, P8 inset: the cutter stem ends y=840, outline begins y=842 diagonally next to it → about 0.5 px.
7. Page 8, P10 inset: balloon vs faded "galleon" tag corner, about 1 px.
8. Page 9, P13 large: "Where does that purpose show up?" touches the "runabout" tag (tag fill to y=231–233, outline y=234 at x=300) → 0 px.
9. Page 9, P13 large: "But the houseboat…" vs the "carrack" tag: outline ends y=466, tag starts y=471 at x=1252 → about 2 px. Touching. (Galleon is about 2.5 px, clear.)
10. Page 9, P14 inset: "This way changes its history." touches the "runabout" tag (tag fill to y=1026–1027, outline y=1028) → 0 px.
11. Page 9, P14 inset: "Move it this way, and its size changes." vs the "trireme" tag: tag edge x=622, outline x=626 at y=1030 → about 1.5 px.
12. Page 9, P15 inset: "Lift it, and its speed changes." vs the "trireme" tag: tag edge x=1361, outline x=1365 at y=1030 → about 1.5 px.
13. Page 10, P18 inset: the cutter stem ends y=840, outline y=845 (x≈356) → about 2 px. At the limit, so touching.

Threshold cases (exactly about 2 px): items 1, 2, 9 and 13. The rest are clear contacts (0–1.5 px).

**Collage number tags:** none covers a tag, arrow, boat, readout, card or text. "7 · B039", "16 · B046" and "18 · B048" sit on the window background. "2 · B036", "9 · B041", "10", "13", "14", "15" and "17" overlap only the tray rim, the table or the wood (not counted).

**Smallest fix:**
- P13/P14 left balloons: move them down about 4 px (or off to the left of the runabout tag). They sit directly under it.
- P13 right balloon: move it up or right by about 3 px, clear of galleon and carrack. P10 balloon: right/up about 2 px.
- P8/P18 bottom balloons: move down about 2–3 px more. On the collage insets, keep at least about 3 px at the inset scale. The simplest rule is to require ≥4 px at 100 dpi on the storyboard so that the ≈0.67 insets still clear 2 px. This also fixes P14 right and P15 vs trireme on page 9.

COUNT: CONFIRMED=18 OFF=0 MISSING=0 NEW=0 of 18; COLLAGE_ISSUES=13
