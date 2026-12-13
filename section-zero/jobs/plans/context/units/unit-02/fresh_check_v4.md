# Unit 2 v4: fresh panel check by an independent worker, 2026-12-13 ~16:50 EST

Checked file: unit-02-storyboard-v4.pdf (16 pages; panels on collage pages 2–6, 5 panels per page; 25 panels P1–P26, with P6–P7 merged).

Method:
- Rendered every page with `pdftoppm -r 110`. Pages 3 and 6 were also rendered at 250 dpi for zoomed crops of P6–7, P10 and P23.
- Looked at each panel against its groundtruth frame (groundtruth/v1/contact_v1.jpg + p20a.jpg/p21a.jpg per desc_v4.json `img`).
- Checked against desc_v4.json `moves` and the locked transcript TRANSCRIPT_v1.md (B019 "by one property").
- Visual check only. No OCR and no pixel diff of the art. The art is unchanged since v3, which was pixel-checked in fresh_recheck7_v3.md.

**Result: 24/25 CONFIRMED · 1 OFF (P23).**

Columns: panel | verdict | content vs frame | balloons (exact words, reading order, ≤2, clear of the picture, ≥6 px) | description vs picture | look

| Panel | Verdict | Content vs frame | Balloons | Description | Look |
|---|---|---|---|---|---|
| P1 B009 | CONFIRMED | book, keyboard corner, empty tray = frame 40.0 | "Let's try the simplest thing." exact; sits on wood at top centre | matches | ok |
| P2 B009 | CONFIRMED | canoe + label, ticked line, no numerals | exact; over the empty top-left of the tray | matches | ok |
| P3 B009 | CONFIRMED | 3 boats + labels, 2 4 and a fading 8 | exact; above the boats, clear | matches (8 lighter) | ok |
| P4 B010 | CONFIRMED | counter 4 under the 4, stroke up to yacht | exact (2 lines); clear of the boats | matches | ok |
| P5 B011 | CONFIRMED | dark-green yacht tag, counter 4 right of the 4 | exact | matches | ok |
| P6–7 B012 (merged) | CONFIRMED | bare line + 2 4 8 = frame 56.0; one copy only | balloon 1 "But suppose you only had the numbers.", then balloon 2 "What could they tell you about the meanings of the words?" Exact and in order (top→bottom). Balloon 2 is on empty felt, ~55 px (panel space) above the line | matches ("same still picture holds") | ok; tag strip on the tray rim, clear |
| P8 B013 | CONFIRMED | folding rule hinged at 4, arm up toward 8 | exact | matches | ok |
| P9 B013 | CONFIRMED | straight rule 0→8, yacht at 4, galleon at 8 | exact; clear of the yacht | matches | ok |
| P10 B014 | CONFIRMED | mid-trade: canoe over yacht, galleon lifted | exact; galleon bow ≈7 px clear of the balloon edge (tight but passes) | matches | ok |
| P11 B014 | CONFIRMED | galleon over 2, yacht over 4, canoe over 8 | both sentences exact, in 1 balloon top-right on empty felt | matches | ok |
| P12 B015 | CONFIRMED | setting tool lowering "anything" | exact; clear of the tool | matches | ok |
| P13 B015 | CONFIRMED | "anything" over 8, galleon over 2, yacht over 4 | exact, incl. quoted "twice" | matches | ok |
| P14 B015 | CONFIRMED | rule + 2 4 8 only = frame 82.6 | locked arithmetic line exact | matches (the proposed motion is labelled as PROPOSED) | ok |
| P15 B016 | CONFIRMED | empty tray | both sentences exact, in 1 balloon | matches | ok |
| P16 B016 | CONFIRMED | size guide, arrow at right | exact | matches | ok |
| P17 B017 | CONFIRMED | c. 1600 tag, arrow right | exact | matches | ok |
| P18 B017 | CONFIRMED | carriage marker with ↔ arrows under the galleon | exact | matches | ok |
| P19 B018 | CONFIRMED | galleon label slid left beside the yacht, marker between stops | exact | matches | ok |
| P20 B018 | CONFIRMED | marker right with arrow (p20a) | exact | matches | ok |
| P21 B018 | CONFIRMED | galleon right, marker right | exact | matches | ok |
| P22 B019 | CONFIRMED | 4 counter tied beside the dark-green yacht tag (p21a) | exact | matches | ok |
| **P23 B019** | **OFF** | art = frame (register in the guide) but **the register is not visible** | words exact and in order ("And if we assign the numbers by one property," / "their order can express one aspect of meaning."), BUT **balloon 2 is laid over the bottom of the tray and the wooden guide, and the P23 tag strip sits right on the register**. The three teal keys and the brass keeper are hidden. This breaks "never covering the picture". | desc says "order register with three teal keys … brass keeper"; none of it can be seen | the keepout used for P23 ([0.1,0.36,0.9,0.62]) stops above the register (~0.62–0.75), so the layout never protected it |
| P24 B020 | CONFIRMED | leaf + key cards at left, register | exact; clear of the cards | matches | ok |
| P25 B020 | CONFIRMED | red ribbon from the c. 1600 tag | exact | matches | ok |
| P26 B021 | CONFIRMED | [8] under the register | exact | matches | ok |

## Pages 2–6 (re-laid collage)
- Collage 1/5: P1–P5 · 2/5: P6–7, P8–P11 · 3/5: P12–P16 · 4/5: P17–P21 · 5/5: P22–P26.
- Every panel appears exactly once (25). Tags and beat ranges are right, and reading order is left→right, top→bottom.
- The only defect is P23 on page 6, in the small top-right slot. The re-lay pushed balloon 2 and the tag strip down onto the guide.

## Page 1 (status)
- The weights add to 100. 85% = 100 − 14 (panels vs frames, pending this check) − 1 (Hadi approval). The other ✓ items look honest: balloon words were exact on all 25 panels, and there is one copy of each image.
- The remaining list is honest and complete: this fresh check, Hadi's 1%, and the film items (clones for B015/B019, ASR on B010/B020, visual drift from ~1:24).
- With P23 OFF, the "Panels vs frames 0/14" item must stay ✗ until P23 is fixed.

## Exact fix for P23
On collage 5/5, re-lay P23 so that the guide and register (panel y ≈ 0.58–0.76) are fully clear. Either option works:
- (a) Put both balloons on the wood/felt above the boats. For example, balloon 1 at top-left and balloon 2 at top-right right of the c. 1600 tag, or one stacked under the other on the left wood strip. Move the "P23 · B019 …" tag strip to the bottom edge of the panel below the tray, as on every other panel.
- (b) Swap P23 into a large slot (for example with P22) so the two balloons fit above the c. 1600 tag row.

Also extend P23's keepout to cover the register, e.g. [0.15,0.56,0.88,0.78], so visual_gate catches this. Then re-check P23 only.

## Re-check P23 (v4 rebuild e4ff2490)
Independent fresh worker, 2026-12-13 ~17:55 EST. File sha256 e4ff24905fa841f59dc24a5fa1510c01b4c3697b0bf7653818e9dca04f48c562 (16 pages). Page 6 (collage 5/5) rendered with `pdftoppm -r 250`, P23 cropped and looked at full size. All 16 pages also rendered at 60 dpi and checked by eye.

**P23 B019: CONFIRMED.**
- Register fully visible: the wooden guide, its line and three stops, the three teal keys and the brass keeper on the galleon's key can all be seen. Nothing covers the guide. The c. 1600 tag, canoe, yacht and galleon with their labels are clear too.
- 2 balloons. Balloon 1 is at top-left on the wood and tray rim, above the canoe: "And if we assign the numbers by one property,". Balloon 2 is on the felt/rim strip below the guide: "their order can express one aspect of meaning." The words are exact to TRANSCRIPT_v1.md B019 sentence 2 (including "by one property"). Reading order is top→bottom.
- Clearance: balloon 2's top is about 12 px (250 dpi) below the bottom edge of the guide, so it passes ≥6 px. Balloon 1's bottom is well above the canoe. The tag strip "P23 · B019 · spoken 115.77-121.71 s · frame 120.00 s" sits at the panel's bottom-left edge, below the art.
- Description: desc_v4.json P23 `moves` reads "order register with three teal keys set into the wooden guide (guide, line, stops stay); brass keeper latches on the galleon's key". That matches the picture. Keepout [0.15,0.56,0.88,0.78] is present.

**Other panels: unchanged.** P1–P22 and P24–P26 on pages 2–6 match the table above: same content, same balloons and positions, one copy each, reading order intact. Pages 7–16 (timeline, description, S/W, appendices) are present and in order.

**Note (not a panel defect):** the status text on page 1 ("Consolidated 98%", Panels vs frames 13/14) and in Appendix 5 Score still cites the old "24/25, OFF: P23" evidence. The builder should refresh those lines from this re-check on the next build. That changes text only; no panel changes are needed.

**Result: 25/25 CONFIRMED.**
