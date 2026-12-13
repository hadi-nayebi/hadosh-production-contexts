# Unit 11 panels_v1 — fresh independent check v1

Checker: fresh independent subagent (did not make the panels), 2026-12-13 ~07:20 EST. Method: viewed all 17 panels (2048x1152) at full size; cropped and enlarged balloon/label/arrow regions with PIL into /tmp (p02, p04/p06, p05, p08, p10, p11, p12, p13, p14, p15); compared every balloon string in panels_v1.json and the rendered lettering against TRANSCRIPT_LOCKED.md (all 22 strings are verbatim substrings, no "road"/"13"/"transformer"); checked panels_v1.json balloon areas (max 0.156, all ≤20%); md5 of all 17 files are distinct; checked family membership in v1work/data_u11_v1.json (story→ideas, lantern/boat/house/container→inventions, lake/shore→places, keeper→people, dawn→time); checked scene_u11_v1.py builds bevelled curve tubes + 24-vertex cone heads (real 3D, no planes); compared against Unit 5 panels_v4/p10 for style. Coordinates below are in panel pixels (x, y).

| Panel | Beat | Verdict | Reason |
|---|---|---|---|
| P1 | B095 | CONFIRMED | Silent, no balloons. Whole token-space tree (global origin + 8 family origins, bent leaves) sits left (x≈160–1265); right ~38% of frame (x≈1265–2048) empty and dark, as the move asks. 3D tubes + cones, no planes. |
| P2 | B095.1 | CONFIRMED | boat (amber) + ness (teal) head to tail, boatness closes the triangle from the shared start; boat leaf in inventions glows. 2 balloons, verbatim, top→bottom order correct, area 0.113. Minor: boatness drawn white/cream, desc says gold; top balloon left edge sits ~10 px from the feelings (orange) arrowheads at (790–800, 215) but does not cover them. |
| P3 | B095.1 | CONFIRMED | Phrase "A vessel made to travel on water" word by word, each with its own short coloured 3D arrow, head to tail; labels in order beside their arrows; 1 balloon verbatim, area 0.076. |
| P4 | B095.2 | OFF | Total and boat-leaf link are there, but the "water" tag (x≈1870–1985, y≈610–650) sits on the total's head and on the start of the dotted line to the boat leaf, so where the total ends and where the dotted line starts can't be seen. The total's cone and the water arrow's cone overlap at (1990, 645). Total is white, desc says gold. |
| P5 | B095.3 | OFF | The "house =" chain has collapsed into a lump (x≈1390–1595, y≈510–550): its word arrows can't be read, and its total ends in a ball instead of a cone (1580, 522). The "house =" tag (x≈1185–1340, y≈505–550) sits on the tips of the inventions leaf arrows at (1185–1195, 520–548). The 3 totals are white, not gold. |
| P6 | B095.4 | OFF | 3 equations → boat/lantern/shore are readable, but the map "lantern" tag (x≈1170–1310, y≈360–400) covers the inventions leaf arrow ending near (1185, 390) and butts against the dotted line. As in P4, the "water" tag (x≈1870–1985, y≈540–580) hides the head of the main total where its dotted line starts. |
| P7 | B095.5 | OFF | Balloon order is reversed: the 2nd sentence "Training solves them all at once." is the TOP balloon (x≈640–1340, y≈25–155) and the 1st sentence "Millions of them…" is the BOTTOM one (x≈670–1595, y≈825–1040), so it reads top→bottom in the wrong order. Picture (flickering chains, brighter map) is OK. |
| P8 | B096 | OFF | The "store" and "water" tags run together with no gap (x≈1670–1885, y≈480–540) and read as "storewater". Both sit on the new total's tube just before its cone (1880, 440). The "store" arrow is a faint orange stub (≈1680–1750, y≈515–575), not the brighter arrow the move asks for. Ghost total and swing are present. |
| P9 | B096.1 | OFF | Same "storewater" tag collision on the total tube (x≈1670–1885, y≈480–540). The "container" tag (x≈1135–1315, y≈555–590) touches the inventions leaf arrow tips at (1185–1190, 545–550). Dotted line to the lit container leaf and dim boat leaf are correct. |
| P10 | B097 | OFF | The sentence chain stops at "dawn": the words "to bring the keeper home" have no arrows or tags, yet keeper lights on the map. The tags "the" (x≈1490–1560, y≈395–430) and "before" (x≈1770–1890, y≈370–410) sit on the total tube. The four families light correctly (boat, lake, keeper, dawn). |
| P11 | B097.1 | OFF | The first sentence's total is not dimmed: it is still full white (x≈1320–1970, y≈280–380), while the move says it dims. The map "lantern" tag (x≈1170–1310, y≈360–400) floats ~100 px from the lit lantern leaf and touches the tail of the first chain, so it reads as a label for that chain. The chain tags "lantern" (x≈1305–1450, y≈615–650) and "waited" (x≈1420–1550, y≈570–605) cover the second total's tube. |
| P12 | B097.2 | OFF | The move asks for sentence totals laid head to tail as bigger arrows. Instead the right side shows ~6 thin word-size segments plus a total (x≈1270–1850, y≈480–700), so the two sentence totals can't be read. The "story" tag (x≈975–1080, y≈505–555) sits on the ideas→inventions trunk and the lit story leaf shaft (the family is correct: story is in ideas). |
| P13 | B097.3 | OFF | The paragraph level is missing. The move asks for blue sentence → green paragraph → amber chapter → gold book. The picture shows only 3 amber chapter arrows with a faint blue fringe, plus a white book arrow (x≈1225–1720, y≈325–580). There is no green layer and no paragraph tag, though "Paragraphs" is spoken first. The book total is white, not gold. |
| P14 | B098 | OFF | The teal prompt chain can't be read. It is a teal blob at (1735, 660) with the "prompt" tag (x≈1690–1830, y≈675–720) printed over its chain. Several chains run out through the window's right wall (x≈1845–2010, y≈265–340 and y≈620–700), which weakens "inside the context window". The wireframe tube box is correct. |
| P15 | B098.1 | OFF | Balloon order is reversed: the 2nd sentence "That's how a prompt changes…" is on top (y≈25–165) and the 1st, "Add one more piece…", is at the bottom (y≈840–1060). The "prompt" tag (x≈1745–1890, y≈470–515) is printed over both right-hand frame tubes of the window (x≈1765 and 1845). The window also drops from P14's crowded chains to a single chain. The ghost and the tilt are present. |
| P16 | B098.2 | CONFIRMED | Window total alone on the right; dotted line reaches across to the lit story leaf (ideas, ≈1005, 548); map dimmed. 1 balloon verbatim, area 0.073, nothing covered. |
| P17 | B098.3 | OFF | The move asks for one bright and one faint continuation. Both branches are equally bright (peak RGB sum 765 upper vs 741 lower; both cream-white, x≈1575–1840, y≈400–690), so the "same word, two ways" choice doesn't show. The lilac word arrow and the "same word" tag are fine. |

Tally: CONFIRMED 4 / OFF 13 / MISSING 0

Global notes: all balloon text is verbatim to TRANSCRIPT_LOCKED.md; no banned words; every panel ≤2 balloons and ≤20% area (max P14 0.156); all 17 images distinct; layout map-left / words-right holds in every panel; geometry is real 3D (bevelled tubes + cones). The map leaves are rendered thin and flat-emissive, which reads close to 2D line art next to Unit 5 p10 (that panel has lit tube edges). This is not counted as OFF, but it is worth a shading/thickness pass.

## Top fixes
1. Swap balloon positions in P7 and P15, so the first spoken sentence is on top or left.
2. Tag placement: move word tags off the total tubes and arrowheads (P4, P6, P8, P9, P10, P11, P14, P15). Give "store" and "water" separate positions. Keep map tags next to their lit leaf, away from chain tails (P6, P11, P12).
3. P10: complete the chain with "to bring the keeper home" (arrows plus tags), so keeper on the map has its word.
4. P11: dim the first sentence's total. P12: show the 2 sentence totals as 2 bigger head-to-tail arrows plus one long gold total.
5. P13: add the green paragraph-total layer between sentences and chapters. Make the book arrow gold.
6. P5: spread the house definition chain so its word arrows can be read, and give its total a cone head.
7. P14: make the teal prompt chain distinct with its tag beside it, not over it. Keep all chains inside the box. P15: keep the window's contents consistent with P14.
8. P17: dim one continuation (for example ~35% brightness) so one way is bright and one is faint.
9. Optional: make totals gold where the desc says gold (P2, P4–P6, P13), and give map leaves a little more tube thickness and lit-edge shading.


## Row 12219 verification (9-check, worker-measured 2026-12-13, not a fresh-checker verdict)

| # | Check | Measured |
|---|---|---|
| 1 | keepout non-empty | 17/17 |
| 2 | keepout/balloon overlaps | 0 |
| 3 | panels_v1 distinct md5 | 17/17 |
| 4 | balloons <=2/panel | 17/17 |
| 5 | balloon area <=0.20 | 17/17 max=0.156 |
| 6 | moves present | 17/17 |
| 7 | fresh merged CONFIRMED | 17 mentions; tally in file |
| 8 | consolidation_check exit | 0 (0 defects, version v1) |
| 9 | storyboard PDF | unit-11-storyboard-v1.pdf rebuilt row 12219 (see report sha256) |

Round-1 verdicts above stand (4/17); rounds 2-3 in fresh_check_v2.md/fresh_check_v3.md, merged 17/17 in fresh_check_merged.md.
