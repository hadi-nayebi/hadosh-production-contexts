## Fresh check v2 (cruise-ship arrows)

Checked: 2026-12-13 03:17 EST — fresh checker (did not build panels). Source: out/lettered_v2/p10–p19.jpg scaled to 1280×720, 3× crops at the Staying-aboard fan (600–1000 × 100–380) and 5× crops at the P18/P19 houseboat tip (780–1000 × 350–480). Reference: P13 film frame (cruise ship + houseboat pictures, two yellow arrows from the origin glow, tips ≈ (905,140) and (936,151)). Balloons checked word for word against TRANSCRIPT_LOCKED.md (B060–B064). No files other than this one were edited.

| Panel | Yellow Staying-aboard arrowheads | Added arrow (P10–P12) vs original | Balloons | Verdict |
|---|---|---|---|---|
| P10 | 2 (upper → houseboat label tip ≈(905,132); lower added tip ≈(938,152)) | Starts at the origin glow, same yellow, filled triangular head, tip matches P13's lower arrow. Slightly crisper/brighter with a sharper dark-brown edge than the comic-styled original, head a touch bigger; reads as the same kind of arrow, no invented detail | "Together, they turn boats with similar uses toward similar directions." exact; bottom, clear of arrows | CONFIRMED |
| P11 | 2 | Same as P10 (identical geometry); clean | "Some boats carry goods." exact; bottom-left, clear of yellow (long pink arrow tail ends at its top edge, not covered) | CONFIRMED |
| P12 | 2 | Same as P10; original arrow here is the smooth film style, the added one has a slightly heavier outline but matches colour/head/origin | "Others are built for sport or patrol." exact; bottom-left, clear | CONFIRMED |
| P13 (reference) | 2 (film frame, one to cruise ship, one to houseboat) | n/a (unchanged film frame) | "A cruise ship and a houseboat both…" / "…make room for people to stay aboard." exact split; clear of arrows | CONFIRMED |
| P14 | 2 (two parallel yellow arrows toward houseboat, distinct heads) | n/a | "Look at the houseboat." + "That little step from the tip of boatness sets it apart." exact; top-left, clear | CONFIRMED |
| P15 | 2 | n/a | "Where does that direction come from?" exact; top, clear | CONFIRMED |
| P16 | 2 (plus white dashed copy ghosts, not yellow) | n/a | "Let's take a copy of that little step back to the common origin." exact; top-left, clear | CONFIRMED |
| P17 | 2 yellow + 1 pale cream copy arrow (the growing house-step copy, not a Staying-aboard arrow) | n/a | "As the copy grows, it still points the same way." exact; top-left, clear | CONFIRMED |
| P18 | 2 stacked heads at houseboat tip — clearly visible at 5×: rear head offset up-left behind front head, two shafts | n/a (separate yellow "house" arrow is the house direction, not counted) | "That step points toward the idea of a house." exact; top-centre, clear of the house arrow and fan | CONFIRMED |
| P19 | 2 stacked heads — visible at 5× but tighter overlap than P18 (rear head shows as an edge behind the front head; two shafts visible along length) | n/a | "It is part of what makes the houseboat a boat you can live on." exact; bottom-left, clear | CONFIRMED |

Notes (not blocking):
- P10/P11: the "houseboat" label's leader line points to the UPPER (original) yellow arrow; in P13 the upper arrow is the cruise ship one. The new lower arrow has no label of its own. Minor label-mapping point, not a missing arrow.
- P10–P12 added arrow is a bit crisper and heavier-edged than its neighbour (code-drawn on a comic panel). Visible only at zoom, not wrong.
- P19's second arrowhead is barely visible at normal size; P18 shows it better.

FRESH v2 TOTAL: 10 CONFIRMED / 0 OFF

## Recheck v2b (cruise-ship arrow moved up-left)

Checked: Sun Dec 13 03:22 EST 2026 (`TZ=America/New_York date`) — fresh checker (did not build panels). Source: out/lettered_v2/p10–p12.jpg scaled 1606×903 → 1280×720; 3× crops of the Staying-aboard fan (600–1000 × 60–340), 4× crops at the origin (610–790 × 230–380); yellow-pixel mask rows/columns measured against P13 (same 1280×720 scale). Balloons checked word for word against TRANSCRIPT_LOCKED.md B060/B061.

Key measurement (pixel-identical across P10/P11/P12): the ORIGINAL arrow's shaft sits at y=150 → x 882–887, y=155 → x 876–881, tip ≈(905,132) — exactly the same pixels as P13's UPPER-LEFT arrow (the cruise-ship arrow: y=150 → x 882–887, y=155 → x 876–882, tip ≈(905,140)). P13's LOWER-RIGHT houseboat arrow (y=155 → x 926–934, tip ≈(936,151)) has no counterpart in P10–P12. The added arrow (slope ≈ −0.99, tip ≈(877,118)) is steeper than both film arrows (slopes ≈ −0.85 and −0.73), so it matches neither P13 direction. In other words, the original arrow already WAS the cruise-ship arrow; the v2b arrow is an invented third direction, and the film's houseboat arrow is still missing. (The first v2 try, tip ≈(938,152), did match P13's houseboat arrow.)

| Panel | Yellow arrowheads | Added arrow | Houseboat label | Balloon | Verdict |
|---|---|---|---|---|---|
| P10 | 2 | Starts at the origin glow; width 5 px = original; same yellow, filled head (slightly brighter, dotted dark edge at head like the panel's comic arrows). But direction (tip ≈(877,118), slope −0.99) matches NO P13 arrow: made-up direction. Original arrow = P13 cruise-ship arrow pixel for pixel, so P13's houseboat arrow (tip ≈(936,151)) is absent | Leader goes to the lower-right (original) arrow as intended, but that arrow is the film's cruise-ship direction, so the label maps houseboat onto the cruise-ship arrow | "Together, they turn boats with similar uses toward similar directions." exact (B060); bottom, clear of arrows | OFF — added arrow is an invented direction; houseboat arrow (P13 lower-right, tip ≈(936,151)) missing; label lands on cruise-ship geometry |
| P11 | 2 | Identical geometry to P10 (same pixels); same fault | Same as P10 | "Some boats carry goods." exact (B061); bottom-left, clear of yellow | OFF — same as P10 |
| P12 | 2 | Identical geometry to P10; same fault (faint cruise-ship ghost sits above the ORIGINAL arrow's tip, confirming the original is the cruise-ship arrow) | n/a (no label, correct) | "Others are built for sport or patrol." exact (B061); bottom-left, clear | OFF — added arrow is an invented direction; houseboat arrow missing |

Fix that would pass: revert to the first v2 placement — keep the original arrow as the cruise-ship arrow, add the second arrow below/right of it along P13's houseboat direction (origin → tip ≈(936,151) at 1280×720, slope ≈ −0.73), and move the P10/P11 "houseboat" leader to that new lower-right arrow.

RECHECK v2b TOTAL: 0 CONFIRMED / 3 OFF
