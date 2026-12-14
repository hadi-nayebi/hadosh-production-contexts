# Unit 4 — fresh check v9 — storyboard v6 (all 18 panels)

- Checked: 2026-12-13 ~17:55 EST, independent fresh worker (did not build v6). No edits except this file + fresh_status.json.
- Under test: unit-04-storyboard-v6.pdf (18 pages: p1 status, p2–p6 storyboard P1–P18, then timeline/text pages). Rendered with pdftoppm -r 110 (all pages) and -r 250 (pages 4–6, crops of P12/P13/P14/P16/P17).
- Ground truth used: panels_v5/p01–p18.jpg (unlettered art), desc_v6.json, balloons_drawn_v6.json, TRANSCRIPT_LOCKED.md, CHANGELOG_v6.md, fresh_check_v8.md (method), build_pdf_u04_v6.py (placement code).
- Words: `transcript_check_u04.py` → 13 beats, 18 drawn panels, 0 mismatches; also read by eye on every panel. P1 "You guessed it again." is the labelled Unit 3 hinge-in.

## Result: 13/18 CONFIRMED — OFF: P12, P13, P14, P16, P17 (all balloon placement)

| Panel | Verdict | Content vs frame | Balloons (words · order · ≤2 · not covering · ≥6 px) | Description vs picture | Look |
|---|---|---|---|---|---|
| P1 B036 | CONFIRMED | overhead tray, [6, 2], speedboat arrow, houseboat chip = p01 | exact · 1 · top, clear | matches; proposal labelled | ok |
| P2 B036 | CONFIRMED | low view, floating grid, [6, 2, 0] = p02 | exact · 1 · top-left, clear of grid | matches | ok |
| P3 B037 | CONFIRMED | grid high, speedboat above [6, 2, 3], houseboat below, SPEED↑ | exact · 1 · top-left, clear | matches | ok |
| P4 B037 | CONFIRMED | speedboat climbing, houseboat below grid | exact · 1 · top-right, clear of both boats | matches | ok |
| P5 B038 | CONFIRMED | speedboat top, dashed drop line, orange foot ring | exact · 1 · clear | matches | ok |
| P6 B038 | CONFIRMED | speedboat high, ring fading | exact · 1 · clear | matches | ok |
| P7 B039 | CONFIRMED | 13-ray flower, 12 tags (no cutter yet) | exact · 1 · bottom, ~30 px under houseboat tag | matches | ok (houseboat tag complete here) |
| P8 B040 | CONFIRMED | snapshot mid-shrink lower right | exact · 1 · bottom, clear | matches, names the "houseboa" truncation | known baked tag truncation |
| P9 B041 | CONFIRMED | held flower, keepsake card lower right | exact · 1 · bottom, clear | matches | "houseboa" (known) |
| P10 B042 | CONFIRMED | 11 dimmed, houseboat/cutter green | exact · 1 · top-right, clear | matches | "houseboa" (known) |
| P11 B043 | CONFIRMED | toy cutter + houseboat on rim, faint wake | exact · 1 · top-right, clear | matches (faint wake noted) | "houseboa" (known) |
| P12 B043 | **OFF** | toys side by side, glowing tips = p12 | exact · 1 · **balloon covers the lower hulls of BOTH toys** (houseboat and cutter), the thing the line compares; overlap, not ≥6 px | desc "almost the same length" — length no longer readable under the balloon | — |
| P13 B044 | **OFF** | houseboat-as-home + plain cutter = p13 | exact · 2 · order ok (1 top-right, 2 bottom-left, fully below) · **balloon 2 covers the houseboat's lower hull incl. its lit hull portholes** (crop c13z: scallops sit over the hull) — the houseboat is what "that purpose" refers to | matches otherwise | "houseboa" (known) |
| P14 B045 | **OFF** | houseboat, Size/History arrows, ghost copies = p14 | exact · 2 · order ok (2 directly below 1, right column) · **balloon 2's bottom-left scallop sits ≈0–3 panel px from the roof of the "Size" ghost boat** (< 6 px), the ghost balloon 1 is about | matches | "houseboa" (known) |
| P15 B045 | CONFIRMED | houseboat lifted, SPEED, ghost ring | exact · 1 · top-right, clear | matches | "houseboa" (known) |
| P16 B046 | **OFF** | three axes at houseboat corner, bracket "[ size, history, speed, ? ]" with orange "?" (raw p16) | exact · 1 · **balloon hides the whole bracket incl. the orange "?" and the left half of the axis corner** (bracket shows faintly through the balloon edge) — the "fourth number" the line is about | **desc says bracket reads "[ size, history, speed, ? ]" — not visible in the lettered panel** | "houseboa" (known) |
| P17 B047 | **OFF** | same layout, bracket "[ size, history, speed ]", 1 right-angle mark, three dashed orange trials (raw p17: all three clearly drawn, faint but visible) | exact · 2 · order ok (1 top-right, 2 fully below) · **balloon 2 covers the back-right orange trial (its arrowhead and most of its length) and the tip of the front-right trial; right floor-axis arrowhead touches the balloon edge** — the trials/axes are what "perpendicular to all three" is about | desc text (3 faint dashed lines, fade PROPOSED) matches the ART (crop evidence_v6/p17_corner_crop_2x.png + panels_v5/p17.jpg), but in the lettered panel only one trial is fully visible | "houseboa" (known) |
| P18 B048 | CONFIRMED | pan to cream retro computer, galleon/carrack tags upper left, tiny screen dot | exact · 1 · top-centre, ~14 panel px from galleon tag | matches | page caption runs off the right page edge ("…NEW VISUAL (not in") |

## Root cause (one code defect, all 5 OFF panels)

`build_pdf_u04_v6.py` line 142: the v6 edit appended a `# v6 reading order …` comment in front of the statement `COMIC['new'] = p.get('visual') == 'new'`, so that assignment is now **inside the comment and never runs** (v5 line 128 had it as live code). `COMIC.get('new')` is therefore always falsy, and `occupancy()` line 85 clears the comic's own drawn content below `free_below` (0.825 for P12/P13, 0.76 for P14/P16/P17) on NEW VISUAL panels — so the placer sees the toys, bracket and trial lines as empty and letters over them. The build log's "keep-outs + frame content clear" is true only against the wrongly cleared mask.

## Exact code-only fixes (art untouched)

1. build_pdf_u04_v6.py line 142: put `COMIC['new'] = p.get('visual') == 'new'` back as its own statement (new line, before the comment). Re-run the build; P12/P13/P14/P16/P17 re-place.
2. Belt-and-braces keep-outs (normalized x0,y0,x1,y1, measured from the v6 page), appended to `keepout` in desc_v6.json:
   - P12 toys: [0.36, 0.72, 0.66, 0.88]
   - P13 houseboat + cutter toys: [0.40, 0.70, 0.70, 0.90]
   - P14 Size ghost + label: [0.76, 0.66, 0.93, 0.80]
   - P16 bracket + axis corner: [0.22, 0.70, 0.80, 0.90]
   - P17 axes + three trials: [0.22, 0.64, 0.80, 0.97]
3. Re-run transcript_check_u04.py on the new balloons_drawn and send the 5 panels to a fresh check (reading order + ≥6 px measured on the unlettered art, not the cleared mask).
4. P18 caption: shorten or wrap the panel caption so it ends inside the page (e.g. drop "(not in live)" for that panel or wrap at the column width).

## Page 1 honesty

- Score arithmetic is consistent: shown items sum to 94 (frames 15, fresh 10/14, clock 10, visuals 10, transcript 5, words 10, description 15, comic 14/15 (0.90×15=13.5), Noema 5, Hadi 0). "97.6 after fresh" ≈ 93.6 − 10.1 + 14 = 97.5 (rounding of 0.722×14; cosmetic). With this check the fresh item stays 13/18 = 0.722 (10/14), so 94% is honest — but the reason changes: 5 panels are now checked and OFF, not "unchecked".
- "What changed" says split balloons on **P12/P13/P14/P16/P17** were re-placed — **P12 and P16 are single balloons** (balloons_drawn_v6.json); only P13/P14/P17 are split. Wording should say P13/P14/P17 split, P12/P16 single balloons re-placed.
- "What's left to 99%" is incomplete: it lists only "[fresh] Ravi's check of P13, P14, P17". Missing: (a) balloon-placement defect on P12/P13/P14/P16/P17 (fix 1 above), (b) P18 caption overflow. The "houseboa" art item, film items and Hadi's 1% are correctly listed.
- consolidation_v6.json still holds fresh_check done 1.0 with v6/v7/v8 evidence while the PDF page shows 10/14 — the JSON is stale vs the page; rebuild after fresh_status.json changes.
- Tally wording: page says "8/3/0 tally restated", CHANGELOG_v6 says "recounted 9/2/2" — one of them is stale; not verified further here.

## Fresh check v10 (rebuild df0b506d)

- Checked: 2026-12-13 ~19:45 EST, independent fresh worker (did not build v6). Edits: only this section + fresh_status.json.
- Under test: unit-04-storyboard-v6.pdf, sha256 df0b506dda63cf0d258247086427d4caa88bb8c837f02ce4fb133f8ccff70618 (verified). Pixels: the embedded 300-dpi page rasters (pdfimages, 3508×2480 = the build canvas, exact pixels; pdftoppm -r 250 used for the first 11 pages and gave the same picture but was too slow to finish). Panels cut at the build geometry (pw 1606 × ph 903 page px); native factor 1280/1606 = 0.797, so 6 px native = 7.5 page px.
- Art unchanged: every lettered panel compared with panels_v5/pNN.jpg resized to the panel; outside the balloons, 0.000% of pixels differ by >45 on all 18 panels.
- Words: my own join of balloons_drawn_v6.json per beat vs TRANSCRIPT_LOCKED.md (ellipses removed) = 13/13 beats exact; transcript_check_u04.py also reports 0 mismatches. Balloons per panel ≤2 on all 18 panels (P12, P13, P14, P16, P17 = 2).
- Clearance method: a row/column scan perpendicular to each balloon/plaque junction. Balloon edge = first dark outline pixel (lettered gray <100 where the art is lighter by >30). Content edge = the strongest art gradient within 30 px outward (the plaque border line / object edge). Gap = the clean pixels between the two, as the minimum over the junction, ×0.797. Corners (rims, boat roof) are measured as a Euclidean distance from the balloon mask (|lettered−art| >25) to the art edge mask, and checked in 4× crops.
- Convention kept from v9: the still setting on frame panels (table wood, the tray body on P1/P7–P9, the blurred room) is not counted as content. Subjects, labels/plaques, axes, arrows, drop lines, the tray rim on NEW VISUAL panels and ghost boats are counted.

| Panel | Verdict | Content vs art / desc | Balloons (words · order · ≤2) | Measured clearance (native px) |
|---|---|---|---|---|
| P1 B036 | CONFIRMED | = p01; desc ok | exact · 1 | 25+ to the tray. The bottom scallop crest touches the table's back-edge line (1.1). That line is setting (see note) |
| P2 B036 | CONFIRMED | = p02 | exact · 1 | grid/boats ≥ 225 |
| P3 B037 | CONFIRMED | = p03 | exact · 1 | speedboat / [6, 2, 3] 43.0 |
| P4 B037 | CONFIRMED | = p04 | exact · 1 | speedboat/drop line 24.7 |
| P5 B038 | CONFIRMED | = p05 | exact · 1 | drop line 44.6 |
| P6 B038 | CONFIRMED | = p06 | exact · 1 | speedboat/drop line 32.4 |
| P7 B039 | CONFIRMED | = p07 | exact · 1 | houseboat tag ≈ 65. The balloon lies over the tray front (setting, see note) |
| P8 B040 | CONFIRMED | = p08 | exact · 1 | cutter tag/stem ≈ 15. Over the tray front (setting) |
| P9 B041 | CONFIRMED | = p09 | exact · 1 | cutter tag/stem ≈ 15. Over the tray front (setting) |
| P10 B042 | **OFF** | = p10; desc ok | exact · 1 | **galleon plaque top-right corner 4.8** (rows 332–334: plaque edge x 1253, outline x 1260 = 6 clean page px). Trireme 36.7 |
| P11 B043 | CONFIRMED | = p11 | exact · 1 | trireme plaque 7.2 · longship 13.3 |
| P12 B043 | **OFF** | = p12. Toys, length and glowing tips are now fully visible (v9 defect fixed); desc ok | exact (split "…houseboat…" / "…in size, history, and speed.") · 2 · L→R (2nd right, 16 px higher) | **left balloon top: 0.0 to the runabout plaque bottom** (the scallops sit on the plaque edge, x 130–330). **Right balloon: galleon plaque 5.6**. Kayak 8.8 · carrack 9.6 · trireme 38.3 |
| P13 B044 | **OFF** | = p13. Houseboat hull and portholes uncovered (v9 defect fixed); desc ok | exact · 2 · 1 top-right, 2 fully below | **b1 bottom-left: carrack plaque top 2.4, galleon plaque 4.8**. **b2 bottom-left: tray back rim 4.3** (Euclidean at the scallop, 4× crop). b2 top to carrack plaque bottom 7.2 (ok). Smoke clear |
| P14 B045 | **OFF** | = p14; desc ok | exact · 2 · 2 directly below 1 | **b2's lower-left scallop OVERLAPS the "Size" ghost boat**: it covers the top-right of the roof and the chimney stub, x 1323–1340 / y 632–650 page px (~18 px deep ≈ 14 native, negative clearance). Worse than v9's 0–3. Carrack 12.8 |
| P15 B045 | CONFIRMED | = p15 | exact · 1 | trireme plaque 7.2 · longship 13.1 |
| P16 B046 | CONFIRMED | = p16. Bracket "[ size, history, speed, ? ]" with the orange "?" and the full axis corner are now visible (v9 defect fixed); desc matches | exact (split mid-phrase "…of its…" / "…own, we'd need a fourth number.", words exact but an awkward break) · 2 · 2 directly below 1 | galleon plaque 6.4 (tightest) · carrack 13.2 · axes/arrow tips 21.7 · bracket > 300 |
| P17 B047 | CONFIRMED | = p17. All three dashed orange trials, the right-angle mark and both floor-axis arrowheads are uncovered (v9 defect fixed); desc matches | exact, authored split kept · 2 · 1 top-right, 2 below | b1: trireme plaque 8.8 · longship 35.9, nothing drawn under it. **b2 breaks the frame**, drawn below the panel at page x 1137–1737 / y 1169–1434. Caption text ends at y 1161 (x 125–1497), so it clears the caption by 7 page px. It clears the timeline heading (y 1450) by 15 page px. Overlaps nothing. It reads as P17's second balloon: under P17, right-aligned, read after b1. It is cramped, though: no tail, tight under the caption, and its right scallops reach 13 px past P17's edge into the gutter (P18 starts at x 1783) |
| P18 B048 | CONFIRMED | = p18; caption now fits | exact · 1 | galleon tag 10.4. Background only elsewhere |

### Result: 14/18 CONFIRMED. OFF: P10, P12, P13, P14 (all balloon clearance)

- Fixed since v9: P16 and P17 (COMIC['new'] restored, so drawn content is now kept clear), plus P12's toys and P13's hull. What is left is plaque/ghost clearance. The placer's mask does not see the faint, semi-transparent tag plaques or ghost boats as content, so balloons get placed within 0–6 px of them.
- P10 is a NEW OFF. v9 marked it "clear" by eye. Measured, it is 4.8 native at the galleon plaque corner.
- Exact code fixes (art untouched): add keep-outs (normalised to the panel) and re-run.
  - P10/P12/P13: galleon plaque [0.70, 0.33, 0.785, 0.445].
  - P12/P13: carrack [0.65, 0.44, 0.815, 0.535].
  - P12: runabout [0.075, 0.04, 0.245, 0.175].
  - P13: tray back rim, keep b2 bottom ≤ 0.66.
  - P14: Size ghost boat + label [0.76, 0.66, 0.93, 0.80] (the v9 keep-out was not applied).
  - Alternatively, dilate the occupancy mask by ≥8 page px around faint plaques: thr 34 misses their soft borders.
- Notes, not counted:
  - (a) The P1 bottom scallop touches the table back-edge line (1.1 native), and the P7/P8/P9 bottom balloons lie over the tray front rim. Both are on still setting under the v9 convention. If Ravi's rule counts setting lines, these four panels also fail.
  - (b) Page 1 "What changed" says "P12/P16 fit one balloon". In this build both are split into 2 balloons.
  - (c) The page 1 "What's left to 99%" list runs past the bottom of its box (the last two bullets are outside the border). The 80% GATE line is crowded against the green STAMPED line.
  - (d) desc_v6 balloons for P12/P16 list one sentence while the drawn text is split. The words are identical.
- Page 1: shows "Consolidated: 94%" and the line "80% GATE (actual visuals, Hadi 00:23): PASS …". The fresh item shows 10/14. With this check it would be 14/18 = 0.778 × 14 = 10.9.

## Fresh check v11 (rebuild 62b0cfab)

- Checked: 2026-12-13 ~20:15 EST by an independent fresh worker who did not build v6. I edited only this section and fresh_status.json.
- Under test: unit-04-storyboard-v6.pdf, sha256 62b0cfab2d8bbbbcbebdeacecdca5b61a617c63eb67175244c962d97a52e4240 (verified). Pixels: the embedded 300-dpi page JPEGs (pdfimages -j, 3508×2480). Panels cut at the build geometry (x 118/1783, y 213/1269, 1606×903). Native = page px × 1280/1606 (0.797), so 6 native = 7.5 page px.
- Clearance method: same as v10. Gap = clean art pixels between the last pixel of the drawn object (plaque border line, pole highlight, arrow shaft) and the first dark balloon-outline pixel, read from the pixel rows and columns of the lettered page and of panels_v5 (art). Candidates came from a Euclidean scan: balloon mask (|lettered−art| > 25) vs art Sobel edges > 80. Each was then checked by hand in the raw pixel values. The setting convention is unchanged (table wood, tray body on frame panels, blurred room).
- Art unchanged: lettered panels vs panels_v5/pNN.jpg resized. Outside the balloon masks (dilated 3 px), pixels differing by >45 are ≤0.0035% on all 18 panels (JPEG ringing only).
- Words: every balloon read by eye from the page (P17's 2nd balloon included). My own join of balloons_drawn_v6.json per beat vs TRANSCRIPT_LOCKED.md = 13/13 beats exact, including the commas in "On our map," and "of its own,". transcript_check_u04.py: 0 mismatches. ≤2 balloons on every panel.

### Re-placed panels: measurements (native px, strict pass ≥ 6)

| Panel | Balloon | vs | Pixel evidence | Clean | Result |
|---|---|---|---|---|---|
| P10 | 1 (top-right) | galleon plaque, top-right corner | rows 328–334: plaque edge x 1252/1253, outline x 1259 | 6 pg = **4.8** | OFF. Not changed by this rebuild: the layout box starts at x 1272, but the scallops reach x 1258, inside the +9 keep-out |
| P12 | 1 "On our map,…" (top-centre) | hovercraft plaque (left) | row 84: plaque edge x 888, outline x 899 | 10 pg = 8.0 | ok |
| P12 | 1 | trireme plaque (below) | Euclidean | 12 pg = 9.6 | ok |
| P12 | 2 "…it comes close…" (top-right) | galleon plaque | rows 335–347: plaque edge x 1251, outline x 1259 | 7 pg = **5.6** | OFF |
| P12 | 2 | carrack plaque | Euclidean | 20 pg = 15.9 | ok |
| P12 | – | runabout plaque | the left balloon moved away | – | fixed |
| P13 | 1 "But the houseboat…" (left wall) | runabout plaque bottom | cols 300/350: plaque border y 146, outline y 147. Col 150: plaque edge 145, outline 148 | 0–2 pg = **0.0** (touching) | OFF. NEW: the runabout had no keep-out on P13 |
| P13 | 1 | kayak plaque top | col 360: outline bottom y 338, plaque border y 342 | 3 pg = **2.4** | OFF |
| P13 | 2 "Where does that purpose show up?" (top-right) | galleon plaque | rows 352–367: plaque edge x 1251, outline x 1259 | 7 pg = **5.6** | OFF |
| P13 | 2 | carrack plaque top | col 1290: outline y 395, plaque border y 407 | 11 pg = 8.8 | ok |
| P13 | 2 | tray back rim | b2 bottom y 396, far above the rim | > 100 | fixed |
| P14 | 1 | trireme plaque | rows 140–212: plaque border x 1209/1210, outline x 1219 | 8 pg = 6.4 | ok (tightest) |
| P14 | 2 (now right column, under b1) | carrack plaque | Euclidean | 15 pg = 12.0 | ok |
| P14 | 2 | "Size" ghost boat and label | b2 bottom ≈ y 531, ghost roof ≈ y 650 | > 90 | fixed |
| P16 | 1 "…of its own,…" (top-right) | galleon plaque | Euclidean | 10.2 pg = 8.1 | ok |
| P16 | 2 "…we'd need a fourth number." (mid-left) | central pole (13-arrow stem), right highlight | rows 380–404: pole highlight ends x 636, outline x 643 | 6 pg = **4.8** | OFF. NEW: b2 moved here in this rebuild |
| P16 | 2 | vertical teal up-arrow (right) | rows 504–522: outline x 1018, shaft x 1027 | 8 pg = 6.4 | ok |
| P16 | 2 | galleon arrow and dashed line (above) | col 978: line y 343/344, outline top y 355 | 10 pg = 8.0 | ok |
| P17 | 1 | trireme plaque | rows 176–188: plaque border x 1208/1209, outline x 1219 | 9 pg = 7.2 | ok. Nothing drawn under b1, only the blurred room |
| P17 | 2 (outside, under the panel) | caption / timeline / P18 | caption bottom y 1161, balloon y 1169–1434. Timeline heading y 1450. Scallops reach x 1737 (13 px past the panel edge), P18 starts at x 1783 | 7 / 15 / 46 page px | ok (unchanged from v10, still cramped, covers no art) |

### Per-panel verdicts

| Panel | Verdict | Art / desc | Balloons (words · order · ≤2) | Tightest clearance (native) |
|---|---|---|---|---|
| P1 B036 | CONFIRMED | = p01; desc ok | exact · 1 | tray 25+. Scallop on the table back edge (setting, as v10) |
| P2 B036 | CONFIRMED | = p02 | exact · 1 | nothing within 40 pg |
| P3 B037 | CONFIRMED | = p03 | exact · 1 | nothing within 40 pg |
| P4 B037 | CONFIRMED | = p04 | exact · 1 | speedboat / drop line 23.9 |
| P5 B038 | CONFIRMED | = p05 | exact · 1 | nothing within 40 pg |
| P6 B038 | CONFIRMED | = p06 | exact · 1 | nothing within 40 pg |
| P7 B039 | CONFIRMED | = p07 | exact · 1 | over the tray front (setting, v10 convention) |
| P8 B040 | CONFIRMED | = p08 | exact · 1 | over the tray front (setting) |
| P9 B041 | CONFIRMED | = p09 | exact · 1 | over the tray front (setting) |
| P10 B042 | **OFF** | = p10; desc ok | exact · 1 | **galleon plaque 4.8** |
| P11 B043 | CONFIRMED | = p11 | exact · 1 | trireme plaque 6.4 (border x 1210, outline x 1219) |
| P12 B043 | **OFF** | = p12; desc ok (desc lists one sentence, drawn split, words identical) | exact incl. "map," · 2 · L→R, same top | **b2 galleon plaque 5.6**. b1 hovercraft 8.0 |
| P13 B044 | **OFF** | = p13; desc ok | exact · 2 · L→R (b1 left wall, b2 right) | **b1 runabout plaque 0.0, kayak plaque 2.4; b2 galleon plaque 5.6** |
| P14 B045 | CONFIRMED | = p14; desc ok | exact · 2 · b2 below b1 (the two balloons touch each other, no art between them) | trireme 6.4 · carrack 12.0 · Size ghost >90 |
| P15 B045 | CONFIRMED | = p15 | exact · 1 | trireme plaque 6.4 |
| P16 B046 | **OFF** | = p16; bracket "[ size, history, speed, ? ]" with orange ? uncovered; desc ok | exact incl. "own," (now a phrase break) · 2 · b1 top-right, b2 fully below (lower-left) | **b2 central pole 4.8**. Up-arrow 6.4, b1 galleon 8.1 |
| P17 B047 | CONFIRMED | = p17; desc ok | exact · 2 · b1 top-right, b2 below the panel | b1 trireme 7.2. b2 clears the caption by 7 page px and the timeline by 15 |
| P18 B048 | CONFIRMED | = p18 | exact · 1 | galleon tag ≥ 8 (tag border x 557, outline ≥ x 571) |

### Result: 14/18 CONFIRMED. OFF: P10, P12, P13, P16 (all balloon clearance)

- Fixed since v10: P14 (Size ghost cleared, now 6.4 min). P12 runabout cleared. P13 tray rim cleared.
- Still OFF:
  - P10: galleon 4.8, untouched. The keep-out works on the layout box, not on the drawn scallops, which reach about 14 px past the box.
  - P12 b2 and P13 b2: galleon 5.6, 7 clean page px where 7.5 are needed.
- New OFF:
  - P13 b1 sits on the runabout plaque (0.0) and 2.4 above the kayak plaque. Neither had a P13 keep-out.
  - P16 b2 (moved to mid-left) is 4.8 from the central pole.
- Exact fix: apply keep-outs to the drawn balloon outline (scallops included), not the layout box. Equivalently, dilate every keep-out by ≥ 16 panel px (the scallop overhang of about 14 px plus 7.5 for clearance), or shrink the box by the scallop depth. Add keep-outs:
  - P13: runabout [0.075, 0.04, 0.245, 0.175] and kayak [0.21, 0.37, 0.34, 0.47].
  - P16: central pole at x ≈ 0.375–0.398, y 0.20–0.70.
  - Galleon keep-out on P10/P12/P13: push its right edge out to x ≥ 0.79 of the panel width.
- Page 1:
  - Shows "Consolidated: 94%" and the line "80% GATE (actual visuals, Hadi 00:23): PASS …", still crowded right under the green STAMPED line. The fresh checklist item shows 11/14. With this check it would be 0.778 × 14 = 10.9.
  - "What changed" fits its box, but its claim "clearance pad raised to ≥6 px native" is not true of the result (4 panels under 6).
  - "What's left to 99%" STILL overflows: the box border ends at page y 2386, and the 5th bullet "FILM: clone takes wait for FINAL-RUN (Ravi TTS until then)" is drawn at y 2401–2427, below the border. CHANGELOG item 14 says it fits.
