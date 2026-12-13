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

## Recheck v2c (houseboat arrow lower-right, leader re-pointed)

Checked: Sun Dec 13 03:29 EST 2026 (`TZ=America/New_York date`) — fresh checker (did not build panels). Source: out/lettered_v2/p10–p13.jpg (files 08:26 UTC) scaled → 1280×720; 3× crops of the Staying-aboard fan (760–1000 × 60–340), 6× crops at the heads (880–990 × 90–170); yellow-pixel mask rows measured against P13; old leader compared with out/lettered/p10.jpg. Balloons checked word for word against TRANSCRIPT_LOCKED.md B060/B061.

Measurements (identical in P10/P11/P12): original (cruise-ship) arrow y=150 → x 882–887, y=155 → x 876–881, head top ≈(905,131) = P13 upper-left arrow (y=150 → 883–887, y=155 → 876–882). Added arrow: tip (937,154) vs P13 houseboat tip (935,153); head bbox x 915–937 / y 153–171 vs P13 915–935 / 152–172; shaft slope −0.694 vs P13 −0.700; shaft x at y=250: 790–800 vs P13 791–800, y=280: 747–757 vs 748–758; converges into the origin glow exactly like P13 (y=330/345/352 runs identical). Width same as original (≈10 px at low threshold); colour slightly brighter (RGB ≈232,199,119 vs original ≈212,188,120), filled head, no invented detail.

| Panel | Yellow arrowheads | Added houseboat arrow vs P13 | Houseboat label/leader | Balloon | Verdict |
|---|---|---|---|---|---|
| P10 | 2 | Matches P13 lower-right arrow (tip (937,154) vs (935,153), slope −0.694 vs −0.70), starts at origin glow, same width/head; marginally brighter yellow (not wrong) | New leader runs from label corner to just above the added arrow's tip (≈946,145) — points correctly. BUT a leftover of the old leader is still visible: a faint grey dotted stub ≈25 px long (x≈907–935, y≈124–131) trailing off the cruise-ship arrowhead toward the label, plus a dark smear where the double line was painted out. At normal size it reads as a dotted line continuing from the cruise-ship head toward "houseboat" | "Together, they turn boats with similar uses toward similar directions." exact (B060 second sentence); bottom, clear of arrows | OFF — old-leader stub still attached to the cruise-ship arrowhead (x≈907–935, y≈124–131 @1280×720); paint it out fully. Arrow geometry itself passes |
| P11 | 2 | Same pixels as P10 — matches P13 | Same as P10: leader correct, same dotted old-leader stub off the cruise-ship head | "Some boats carry goods." exact (B061); bottom-left, clear | OFF — same leftover stub as P10 |
| P12 | 2 | Same pixels as P10 — matches P13; faint cruise-ship ghost sits above the original arrow, consistent with P13 | n/a (no label, correct); no stray leader pixels (5 grey px only) | "Others are built for sport or patrol." exact (B061); bottom-left, clear | CONFIRMED |

Not blocking: the original cruise-ship arrowhead's doubled/ghosted look with dark speckles is in the earlier lettered panel too (comic art, not new).

RECHECK v2c TOTAL: 1 CONFIRMED / 2 OFF

## Recheck v2d (old leader stub painted out)

Checked: Sun Dec 13 03:35 EST 2026 (`TZ=America/New_York date`) — fresh checker (did not build panels). Source: out/lettered_v2/p10.jpg, p11.jpg (files 08:32 UTC) scaled → 1280×720; 5× crops of x 840–1000 / y 80–180, 5× nearest-neighbour crop of the cruise-ship head (880–960 × 100–160), crop of the label area (840–1280 × 40–200); compared with out/lettered/p10.jpg, p11.jpg (old leader) and out/lettered_v2/p13.jpg (film frame). Grey-pixel count in the old stub box (x 907–935, y 120–133): P10 10 px, P11 9 px — only the arrowhead's own dark/speckled edge, no line; box mean/std identical in both (21.7 / 32.5), no flat rectangle. Balloons checked against TRANSCRIPT_LOCKED.md B060/B061.

| Panel | Old stub + smear | Cruise-ship head | Yellow heads vs P13 | Houseboat leader | Balloon | Verdict |
|---|---|---|---|---|---|---|
| P10 | Gone; background is smooth dark, no visible patch or edge | Intact; doubled/speckled look same as out/lettered/p10.jpg (original art) | 2 — upper-left cruise-ship (tip ≈(905,131)) + lower-right houseboat (tip ≈(937,154)), matching P13 (≈(905,135) / ≈(936,151)) | One straight grey leader from the label's lower-left corner (≈975,100) down to just above the houseboat tip (≈946,145); nothing reaches the cruise-ship arrow; no leftover line inside the label | "Together, they turn boats with similar uses toward similar directions." exact (B060 second sentence); bottom, clear of arrows | CONFIRMED |
| P11 | Stub at the arrowhead gone, no patch | Intact, same as original art | 2, same pixels as P10 — match P13 | Leader to the houseboat arrow is correct, BUT the inner end of the OLD leader is still there: a thin grey line from the label corner (≈975,100) up-right through the letters "seb" to ≈(1005,85) (7 grey px in the label box at 1280×720; P10 has 0). Seen at normal size, the leader bends at the label corner and crosses the word. Most likely the inner end of the old leader (not compared visually against out/lettered/p11.jpg) | "Some boats carry goods." exact (B061); bottom-left, clear | OFF — old-leader remnant left inside the "houseboat" label (≈x 975–1005, y 85–100 @1280×720) crossing "seb"; paint it out like P10 |

RECHECK v2d TOTAL: 1 CONFIRMED / 1 OFF

## Recheck v2e (P11 label line removed)

Date: 2026-12-13 03:41 EST. Fresh independent checker, no prior context.
Inspected: out/lettered_v2/p11.jpg (1606×903, scaled to 1280×720) against p13.jpg and p10.jpg. PIL crops: label + arrows region (860–1200, 20–180) at 4×; label bottom/"seb" area (960–1020, 75–110) at 5× nearest-neighbour; arrowhead/stub area (895–960, 110–165) at 5×; autocontrast crop (880–1000, 95–170) at 5×; whole panel at 1280×720. Grey-pixel count inside the label box (920–1188, 38–100): P11 39 vs P10 40, and both are glyph anti-aliasing (the only hit in x960–1010, y≥80 is (982,81), present in both). P10 also has (970,100), which P11 doesn't.

| Panel | Label box / "seb" | Leader | Arrows (Staying aboard) | Stub/patch x907–935, y120–133 | Balloon | Verdict |
|---|---|---|---|---|---|---|
| P11 | Clean at 5×: no grey line inside the box or through the letters; the old remnant is gone | One thin straight grey line from the label's bottom edge (≈978,101, the same start point as P10) down-left to ≈(946,146), just above-right of the houseboat tip; nothing goes to the cruise-ship arrow | 2 yellow: cruise-ship upper-left, tip ≈(905,130); houseboat lower-right, tip ≈(937,153); matches P13 | No stub or smear. No patch edge at normal or 5× view. Autocontrast shows only a barely visible dark-grey haze ≈(930–945,110–122) that can't be seen at normal contrast | "Some boats carry goods." exact, bottom-left, clear of the art | CONFIRMED |

Note (not a fault): the leader starts on the label's bottom edge ~58 px right of the box's true lower-left corner (920,101). This matches the accepted P10.

RECHECK v2e TOTAL: 1 CONFIRMED / 0 OFF
