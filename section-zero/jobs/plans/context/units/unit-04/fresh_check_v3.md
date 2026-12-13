# Unit 4 storyboard v2 (after fixes): fresh-worker re-check v3

Checked Sat 2026-12-12 ~23:15–23:40 EST by a fresh subagent. I did not build the PDF and did not do the v1 or v2 checks. I read nothing into earlier verdicts; v2 was used only as the list of things to re-test.
Method: each groundtruth/v1 frame was stacked above its panels_v2 comic at the same size (PIL, /tmp/fc5 only) and viewed. P7 was zoomed (hub, coracle arrow, right-hand arrows) and its arrow colours were averaged over fixed pixel masks. The balloons were read from /tmp/u04/fc4 (100 dpi) and from my own 200 dpi render of PDF pages 2–10 (pdftoppm, /tmp/fc5/h-*.png). For each stem panel I scanned the stem column (frame x=500) on the 200 dpi pages to find where the stem ends and where the balloon outline starts. Nothing was edited. No commits, no messages.
File state: panels_v2/* modified 22:55 EST, after fresh_check_v2.md (22:54); PDF and page renders 23:12 EST. Reuse identities (md5): panels p10=p13=p18, p14=p15=p16, p11=p12; frames p11=p12, p14=p15=p16. These are the same as declared.

## Comic panel vs frame

| panel | verdict | issues |
|---|---|---|
| P1 | CONFIRMED | "History", "Size", "[6, 2]", both boats, the bent arrow, the book and the cards match. Inked rim is style. |
| P2 | CONFIRMED | Grid, "[6, 2, 0]", boats, stem and soft background match. |
| P3 | CONFIRMED | "[6, 2, 3]", "SPEED↑", grid, bent arrow, stem and boats match. |
| P4 | CONFIRMED | Orange dashed and teal drop lines, ring, dots, "SPEED↑" and the maroon speedboat match. |
| P5 | CONFIRMED | Soft background, drop lines, ring and "SPEED↑" match. |
| P6 | CONFIRMED | Both drop lines, both dots and "SPEED↑" match. Minor look: the speedboat hull reads darker/blacker than the frame's maroon at page size. |
| P7 | CONFIRMED | v2 OFF fixed. The coracle arrow is distinct bright green again: mask average (39,116,67) vs the frame's (36,116,67), with the same pixel count (1763 vs 1812). The hub area is dark blue-teal from the frame patch. All 12 tags are present, placed and spelled as in the frame. Residual look note: away from the hub, the long arrows to longship, galleon and carrack, and the runabout arrow, are still a bit greener and lighter than the frame: (25–29,71–75,56–59) vs (30–31,72–73,72–73), blue about 14 lower, with comic highlight streaks. P8 and P9 have the same hue shift and were accepted as a look note, so no distinct element is lost. |
| P8 | CONFIRMED | The snapshot card (frame pixels), the orange speedboat arrow, the gold/green vertical arrow to coracle and all 13 tags match. Look note: the same arrow hue shift, (32,78,63) vs (30,73,72). |
| P9 | CONFIRMED | The thumbnail card, the line ending under "cutter" with no arrowhead, and the 13 tags match. Same look note. |
| P10 | CONFIRMED | Faded tags, bold shaft, dark longship/galleon arrows and green houseboat/cutter tags match. |
| P11 | CONFIRMED | Real black frame. The caption area is blacked out and the grey skeleton tag is kept. |
| P12 | CONFIRMED | Same as P11. |
| P13 | CONFIRMED | Reuse of P10. The frame differs only in the placeholder caption, which is an intended omission. |
| P14 | CONFIRMED | Pale green houseboat/cutter tags, no extra arrowhead, and the frame's own "[ size, history, speed ]". |
| P15 | CONFIRMED | Same image and frame as P14. |
| P16 | CONFIRMED | Same image and frame as P14. |
| P17 | CONFIRMED | The thin vertical test line and the right-angle marks above the hub are present. The caption is an intended omission. |
| P18 | CONFIRMED | Reuse of P10. The frame differs only in the placeholder caption. |

## Balloons and collage pages

Words: every balloon matches TRANSCRIPT_LOCKED.md (B036 s2–B048) word for word, plus the declared hinge-in "You guessed it again." on P1. The intended splits are correct: P7 "What would our map look like if…" / "…we gave every vessel a number for speed?", P11/P12 for B043, P13 for B044, P14/P15 for B045, P17 for B047. No panel has more than 2 balloons.

The v2 tag contacts are fixed. On P7, P8, P9, P13 and P18 the balloon tops now clear the houseboat and cutter tags by about 15–35 px at 200 dpi. They are also clear of the bracket on P14, P16 and P17, of "carrack" on P17, and of the snapshot cards.

Remaining issues:

Stem foot. On the 200 dpi scan the comic stem ends at about panel-y 467–470; the free-standing P16 stem ends at 466. On these panels the balloon's top scallop outline starts at about 471–473, so the stem runs straight into the balloon edge. The stem is no longer covered, but it **touches** the balloon (0–3 px at 200 dpi) and you cannot see where the stem meets the tray.
1. Page 3, P7 (bottom balloon "…we gave every vessel…")
2. Page 3, P8 ("Let's keep a picture…")
3. Page 4, P9 ("Which two arrows…")
4. Page 4, P10 ("Look at the houseboat and the cutter."). This one is new; v2 passed it.
5. Page 5, P13 (left balloon "But the houseboat…")
6. Page 6, P18 ("Let's step inside the computer…")

Skeleton tag contact:
7. Page 4, P11: the balloon's left scallop sits directly against the ")" at the end of the grey on-screen skeleton tag "B043 · ARC-4 · skeleton (picture comes in later layers)" (about 0–2 px).
8. Page 4, P12: same.

Reading order. In each case the second sentence's balloon sits higher, on the right, than the first sentence's balloon at the bottom left, so a top-first reader reads them in the wrong order:
9. Page 5, P13: "Where does that purpose show up?" (top ≈ y237 at 100 dpi) sits above "But the houseboat was designed to be a home." (top ≈ y311). P7, which uses the same right-high/left-low layout, is correct only because its text order matches.
10. Page 6, P17: "There's no direction left in this room that's perpendicular to all three." (top ≈ y237) sits above "Where could its arrow go?" (top ≈ y322).

Collage pages (same placements, same defects):
11. Page 8, P7 large: stem foot touches the bottom balloon (as item 1).
12. Page 8, P8 inset: as item 2.
13. Page 8, P9 inset: as item 3.
14. Page 8, P10 inset: as item 4.
15. Page 9, P13 large: stem foot touches the left balloon (as item 5).
16. Page 9, P13 large: reading order (as item 9).
17. Page 9, P11 inset: the balloon touches the skeleton tag text (as item 7).
18. Page 9, P12 inset: as item 8.
19. Page 10, P17 large: reading order (as item 10).
20. Page 10, P18 inset: stem foot touches the balloon (as item 6).

Collage number tags: none of them covers a tag, an arrow, a boat, a readout, a card or text. The P16, P17 and P18 tags sit on the window background or the black card. Minor, not counted: the bottom tags "2 · B036 …" (page 7), "8 · B040 …", "9 · B041 …", "10 · B042 …" (page 8), "13 · B044 …" and "14 · B045 …" (page 9) overlap the front edge or corner of the tray rim or the table only.

Checked and OK: P1–P6 (all top balloons clear of the boats, readouts and grid), P14 (both balloons), P15, P16, and P17's balloon edges themselves (clear of "carrack" and the bracket).

Smallest fix:
- Nudge the bottom balloons on P7, P8, P9, P10, P13 and P18 down by about 5–8 px at panel scale, so there is a visible gap under the stem's end.
- Shift the P11/P12 balloons right by a few px, clear of the skeleton tag.
- On P13 and P17, put the first sentence's balloon higher or upper-left, or swap the two balloon positions.
- The collage pages reuse the same placements, so they get fixed with them.

COUNT: CONFIRMED=18 OFF=0 MISSING=0 NEW=0 of 18; COLLAGE_ISSUES=20
