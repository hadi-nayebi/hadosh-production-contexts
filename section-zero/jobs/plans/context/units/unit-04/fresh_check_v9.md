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

## Fresh check v12 (rebuild 92289fed)

- Checked: 2026-12-13 ~20:55 EST by an independent fresh worker who did not build v6. I edited only this section and fresh_status.json.
- Under test: unit-04-storyboard-v6.pdf, sha256 92289fed88e7ddacbaebef8b78df837a33cb57b4a64fd4afb068ae6df8867d35 (verified). Pixels: the embedded 300-dpi page JPEGs (pdfimages -j, 3508×2480). Panels were cut at the build geometry: x 118/1783, y 213 and 1269 (page 4 row 2 at 1459, because the row is pushed down under P13). Each panel is 1606×903. Native = page px × 1280/1606 = 0.797, so 6 native = 7.5 page px. **Strict: 7 clean page px = 5.6 = OFF.** This is the same rule v11 applied to the plaques. I also apply it to page captions, because a caption is a drawn label.
- Method: gap = the clean pixels between the last pixel of the drawn object and the first dark balloon-outline pixel. I found candidates with a Euclidean distance transform (art Sobel / dark / green masks vs the outline mask, where lettered < 100–110 and |lettered − art| > 30–40). Each candidate was then read in the raw row and column values and checked in ≤600 px zoom crops. The setting convention is unchanged: on frame panels, table wood, the tray body and the blurred room do not count. Plaques, pale ghost arrows, poles, drop lines, and the tray rim on NEW VISUAL panels do count.
- Art unchanged: I compared each lettered panel with panels_v5/pNN.jpg resized to 1606×903. Outside the balloon masks (dilated 4 px, 14 px frame excluded), pixels that differ by >45 number 0–1 per panel (≤0.0001%) on all 18 panels.
- Words: I read every balloon on the page, including the 3 balloons outside the panels. They match TRANSCRIPT_LOCKED.md exactly, punctuation included: "On our map," / "in size,…" / "…history, and speed.", "Move it this way, and its size changes. This…" / "…way changes its history.", "of its own,…" / "…we'd need a fourth number.". transcript_check_u04.py: 13 beats, 18 panels, 0 mismatches. Every panel has ≤2 balloons.

### Re-placed panels: measurements (native px, strict pass ≥ 6)

| Panel | Balloon | vs | Pixel evidence (panel px) | Clean | Result |
|---|---|---|---|---|---|
| P10 | 1 (bottom, x 3–904, y 730–899) | cutter drop line (bottom end) | line end (629,727), outline top (634,747) | 19.6 pg = 15.6 | ok |
| P10 | 1 | cutter / houseboat plaques | plaque bottoms y 689 / 679 | 57 / 67 pg = 45.5 / 53.6 | ok |
| P10 | 1 | tray front rim + table | the balloon lies over the tray front rim (frame panel, setting, as P7–P9) | – | ok (convention) |
| P10 | – | galleon plaque | the balloon moved to the bottom | > 300 | fixed |
| P12 | 1 "On our map,…" (top-right, x 1274–1602, y 3–387) | galleon plaque | plaque edge x 1251 (y 333), outline at x 1290+ | 37 pg = 29.5 | ok |
| P12 | 1 | carrack plaque top-right corner (1297,408) | Euclidean | ≈ 38 pg = 30 | ok |
| P12 | 1 | trireme plaque | border x 1210, outline x 1291 (y 188) | 80 pg = 63.8 | ok |
| P12 | 2 "…history, and speed." (x 1089–1602, y 490–670) | **cutter plaque, right border** | rows 595–655: plaque border dark at x 1083–1084 (art 13–37), first outline px x 1091 (y 600: x 1092). Clean x 1085–1090 | 6 pg = **4.8** | **OFF (NEW)**. The cutter plaque has no P12 keep-out |
| P12 | 2 | carrack plaque bottom | border y 482, outline y 507 (x 1128) | 24 pg = 19.1 | ok |
| P12 | 2 | carrack→cutter dashed line | Euclidean | 37 pg = 29.7 | ok |
| P12 | 2 | tray back rim (NEW VISUAL) | rim edge (1121,674), outline (1125,654) | 19.4 pg = 15.5 | ok |
| P13 | – (both balloons outside) | panel art | nothing is lettered on the art (0–1 px differ) | – | fixed (plaques) |
| P13 | left "But the houseboat was designed to be a home." (page x 105–1013, y 1169–1370) | **caption "P13 · B044 · live 308.7–313.3 s (beat…"** | page col 692: the caption "(" descender ends at y 1166, the balloon crest starts at y 1169 | 2 pg = **1.6** | **OFF (NEW)**. The crest practically touches the caption |
| P13 | right "Where does that purpose show up?" (page x 1015–1737, y 1169–1306) | caption | page col 1049: caption bottom y 1161, crest y 1169 | 7 pg = **5.6** | OFF (strict) |
| P13 | both | next row (P15 top y 1459) / page / gutter | bottoms y 1370 / 1306. Left scallops reach x 105 (13 px into the page margin, on the page). Right reaches x 1737 (13 px into the gutter, P14 starts x 1783) | 89 / 46 pg | ok |
| P13 | both | reading | both sit directly under P13's caption and read left then right (same top). No tails. They read as P13's balloons | – | ok |
| P14 | 1 "Move it this way…" (left wall, x 3–324, y 146–494) | runabout plaque bottom | border (228,147), outline (228,163) | 15 pg = 12.0 | ok |
| P14 | 1 | kayak plaque left | plaque (348,369), outline (322,369) | 25 pg = 19.9 | ok |
| P14 | 1 | canoe / coracle plaques | Euclidean | 66 pg = 53 | ok |
| P14 | 2 "…way changes its history." (right, x 1321–1602, y 130–533) | carrack plaque right | plaque x 1297, outline x 1323 (y 409) | 25 pg = 19.9 | ok |
| P14 | 2 | trireme plaque | border x 1211, outline x 1323 | 111 pg = 88.5 | ok |
| P14 | 2 | "Size" ghost/label, "History" label | b2 bottom y 533, labels y ≥ 669 | > 100 | ok |
| P16 | 1 "To give purpose a direction of its own,…" (x 1258–1602, y 3–353) | galleon plaque top-right corner | (1251,329) → (1278,312) | 30.9 pg = 24.6 | ok |
| P16 | 1 | carrack plaque | Euclidean | 71 pg = 56.7 | ok |
| P16 | 2 "…we'd need a fourth number." (x 650–1011, y 353–548) | central pole (right highlight) | y 380: pole ends x 636, outline x 654. y 460: x 634 / 651. y 510: x 633 / 651 | 15–17 pg = 12.0–13.5 | ok (fixed from 4.8) |
| P16 | 2 | teal up-arrow | outline (1010,496), shaft (1024,496) | 13 pg = 10.4 | ok |
| P16 | 2 | dark galleon arrow + pale galleon band above | (985,335) → (980,356). Pale band lower edge ≈ y 340 at x 1000, top 357 | 20.6 pg = 16.4 / ≈ 17 pg = 13.5 | ok |
| P16 | 2 | **pale carrack ghost arrow (13-arrow fan shaft, hub → carrack plaque)** | in panels_v5 the translucent shaft (≈ 13–15 px wide) runs from (760,320–333) to (1040–1060,395–405). In the lettered panel it disappears under the balloon between x ≈ 846 and the balloon's right edge x 1011, then reappears at x 1015–1060, y 385–405 (side-by-side crop of art vs lettered, x 760–1060, y 310–420) | **COVERED (negative, ≈ 165 px of shaft, up to full band width)** | **OFF (NEW)** |
| P17 | 1 "Where could its arrow go?" | trireme plaque | rows 168–188: plaque border x 1208/1209, outline x 1219 | 9 pg = 7.2 | ok |
| P17 | 2 (outside, page x 1137–1737, y 1169–1434) | **caption "P17 · B047 · live 324.2–330.0 s…"** | page (1177,1169) vs caption pixel bottom y 1161 (Euclidean 7.0) | 7 pg = **5.6** | **OFF (strict; unchanged since v10/v11, which accepted 7 pg for captions but OFFed 7 pg against plaques)** |
| P17 | 2 | timeline heading / P18 / page | heading top y 1450 (16 rows below the bottom at 1434); right scallops x 1737, P18 x 1783 | 15 / 46 pg | ok |

### Per-panel verdicts

| Panel | Verdict | Art / desc | Balloons (words · order · ≤2) | Tightest clearance (native) |
|---|---|---|---|---|
| P1 B036 | CONFIRMED | = p01; desc ok | exact · 1 | tray 25+. Scallop on the table back edge (setting, as v10/v11) |
| P2 B036 | CONFIRMED | = p02; desc ok | exact · 1 | > 200 |
| P3 B037 | CONFIRMED | = p03; desc ok | exact · 1 | 42 |
| P4 B037 | CONFIRMED | = p04; desc ok (desc lists 2 sentences, drawn as 1 balloon, words identical) | exact · 1 | speedboat / drop line 25.5 |
| P5 B038 | CONFIRMED | = p05; desc ok | exact · 1 | 59 |
| P6 B038 | CONFIRMED | = p06; desc ok (2 sentences / 1 balloon) | exact · 1 | 39 |
| P7 B039 | CONFIRMED | = p07; desc ok | exact · 1 | over the tray front (setting) |
| P8 B040 | CONFIRMED | = p08; desc ok | exact · 1 | over the tray front (setting) |
| P9 B041 | CONFIRMED | = p09; desc ok | exact · 1 | over the tray front (setting) |
| P10 B042 | CONFIRMED | = p10; desc ok | exact · 1 (bottom) | cutter drop line 15.6 (galleon fixed) |
| P11 B043 | CONFIRMED | = p11; desc ok | exact · 1 | trireme plaque 19.1 (border x 1210, outline x 1235) |
| P12 B043 | **OFF** | = p12; desc ok (desc lists 1 sentence, drawn split, words identical) | exact · 2 · top-right then lower-right (top→bottom) | **b2 cutter plaque 4.8**. Everything else ≥ 15.5 |
| P13 B044 | **OFF** | = p13 (no lettering on the art); desc ok | exact · 2 · both below the panel, L→R | **left balloon vs caption 1.6 (practically touching); right vs caption 5.6** |
| P14 B045 | CONFIRMED | = p14; desc ok | exact · 2 · b1 left wall, b2 right (b2 top 16 px higher, L→R reads fine) | runabout 12.0 · kayak 19.9 · carrack 19.9 |
| P15 B045 | CONFIRMED | = p15; desc ok | exact · 1 | trireme plaque 19.1 |
| P16 B046 | **OFF** | = p16; bracket "[ size, history, speed, ? ]" with the orange ? uncovered; desc ok | exact · 2 · b1 top-right, b2 lower-middle (top→bottom) | **b2 covers the pale carrack ghost arrow (negative)**. Pole now 12.0, up-arrow 10.4, b1 galleon 24.6 |
| P17 B047 | **OFF** (strict) | = p17; desc ok | exact · 2 · b1 top-right, b2 below the panel | b1 trireme 7.2. **b2 vs caption 5.6 (7 page px)** |
| P18 B048 | CONFIRMED | = p18; desc ok | exact · 1 | galleon tag 20.7 |

### Result: 14/18 CONFIRMED. OFF: P12, P13, P16, P17

- Fixed since v11: P10 (galleon, now 15.6), P16 pole (12.0), P12 galleon (29.5), P13 plaques (no balloons on the art).
- New OFFs:
  - P12: b2 is 4.8 from the cutter plaque.
  - P13: the outside balloons sit on the caption (left 1.6).
  - P16: b2 covers the pale carrack arrow shaft.
- P17: strict re-reading of the unchanged 7 page px caption gap. The 7 px plaque gaps were OFF in v11, and this is the same gap.
- Exact keep-outs (panel-normalised [x0, y0, x1, y1], 1606×903; already padded by +8 page px beyond the drawn object; test against the drawn outline, as now):
  - **P12**: cutter plaque. Drawn box 904–1084 × 589–663 px → keep-out **[0.558, 0.643, 0.680, 0.743]**. b2 can stay right of x 1093 only if it shifts ≥ 2 px right, but there is no room left (its right edge is already at 1602), so move b2 above y 580 or re-size it.
  - **P16**: pale carrack ghost arrow, a band from the hub to the carrack plaque. Its lower edge runs from about (760,333) to (1040,405), and its upper edge from (760,320) to (1060,395). Keep-outs: **[0.46, 0.34, 0.56, 0.40]**, **[0.56, 0.37, 0.67, 0.46]** (the band plus pad). b2 then has to sit wholly below y ≈ 0.46 at x > 0.56, or move left/down. Better: add a generic rule that the pale fan shafts count as content (the placer's thr 34 misses them).
  - **P13 / P17 outside balloons**: the caption text occupies page y 1132–1166 (P13) / 1139–1161 (P17). Keep the scallop crest ≥ 8 page px below the caption's lowest pixel: crest ≥ y 1175 on page 4 and page 5, i.e. `oy = yv + ph + 66` → `yv + ph + 74` (+8 page px). P13 left would then clear by 10, P13 right and P17 by 15. Check that P15 (y 1459) still clears P13's left balloon (bottom 1378, ok), and that the timeline moves with P17's balloon (draw_timeline already follows OUTBOX).
- Notes, not counted:
  - (a) On P11, P12, P14, P15, P16 and P17, balloons placed against the panel edge have their outer scallops hidden under the 12 px NEW VISUAL frame. On P14 b1, the left scallop dips peek out as small marks at x ≈ 5. This is cosmetic: the frame is not art.
  - (b) desc_v6 still lists P12/P16 as one sentence and P4/P6 as two sentences, while the drawing differs. The words are identical.
- Page 1:
  - Shows "Consolidated: 94%" with the bar, and the line "80% GATE (actual visuals, Hadi 00:23): PASS …". The gate line is still crowded right under the green STAMPED line, but it is legible.
  - "What changed" and "What's left to 99%" now fit: their box spans y 1087–2389 and x 118–1714, and the text runs y ≤ 2307, x 159–1523.
  - The "What changed" claim that keep-outs are "tested against the drawn balloon outline" is true of the code, but the cutter plaque, the pale carrack shaft and the captions were not keep-outs, so 4 panels are still under 6.
  - The fresh checklist item shows 11/14. With this check it would be 14/18 = 0.778 × 14 = 10.9.

## Fresh check v13 (rebuild 20cad9ee)

Independent fresh worker, 2026-12-13 21:13 EST. PDF sha256 20cad9ee69d0923dd00fbb1ce169758d9048231982b094778d3274bdab5d0828 (verified). Method: `pdfimages -j` page JPEGs (3508×2480); every panel cut at page geometry (pw 1606, ph 903, x 118 / 1783, y 213 / 1269, page-5 row 2 y 1459) and compared with panels_v5/pNN.jpg resized to 1606×903. Balloon masks come from the lettered-vs-art diff; clearance = Euclidean distance from the drawn balloon outline to the nearest sharp art edge (Sobel on art, T 320 / 120), then confirmed on crops of at most 600 px. Native = page × 0.797. Blurred, out-of-focus room background (window, wall, vase/brushes, stool, table back edge) is treated as still setting (LETTERING_STANDARD: "still background"). Sharp props, including the tray rim, count as content (task rule + LETTERING_STANDARD "never over props").

- **Art unchanged:** 18/18. Outside the balloon areas (boxes +24 px, frame band 14 px excluded), the mean |diff| is 2.7–3.4. The 99.9th percentile is ≤ 23, and at most 3 px per panel exceed 40. That is JPEG noise only.
- **Words:** `python3 transcript_check_u04.py` reports "13 beats, drawn panels 18, mismatches 0". Spot crops of P12 b2, P13 L/R, P16 b2 and P17 b2 read exactly as balloons_drawn_v6.json.
- **≤ 2 balloons, reading order:** all panels ok. P12 and P16 read top → lower. P14 reads left → right. P13 has both balloons below the panel, read L → R. P17 has b1 top-right in the panel and b2 below it.

### v12 failures re-checked
| Item | v12 | v13 measurement | Result |
|---|---|---|---|
| P12 b2 vs cutter plaque | 4.8 | b2 moved to x 1138–1602, y 490–660. The plaque's right edge is about x 1084, so the gap is about 54 page px (about 43 native). Nearest content is the carrack plaque bottom, 19.9 native | fixed |
| P13 outside balloons vs caption | 1.6 / 5.6 | caption ink is y 1138–1166 (main text ≤ 1161, descenders ≤ 1166) and balloon crests start at y 1177. Left balloon: 10 pg clean = **8.0**. Right: 15 pg = **12.0**. Ink ends at 1378 / 1314, and the next panel (P15) frame is at 1459, so both balloons clearly belong to P13 | fixed |
| P16 b2 vs pale carrack arrow | covered | b2 is now x 1306–1602, y 338–686. The pale shaft ends at the carrack plaque (left of x ≈ 1100), so it is not covered. b2 vs carrack plaque 20.8, b1 vs galleon plaque 17.5, b2 vs tray rim 41.6 | fixed |
| P17 b2 vs caption | 5.6 | crests at y 1177 vs caption ≤ 1166: 15 pg clean = **12.0**. Balloon ink ends at 1442 and the timeline heading starts at 1458 (15 pg). Scallops reach x 1737, while P18 starts at x 1783 | fixed |

### Per-panel verdicts
| Panel | Verdict | Min clearance (native) | Notes |
|---|---|---|---|
| P1 B036 | CONFIRMED | tray 52.5 | sits on the table back edge (setting) |
| P2 B036 | CONFIRMED | > 200 | over the window |
| P3 B037 | CONFIRMED | 42.2 | speedboat below |
| P4 B037 | CONFIRMED | 25.3 | speedboat drop line |
| P5 B038 | CONFIRMED | 58.8 | orange drop line |
| P6 B038 | CONFIRMED | 39.1 | right end over the blurred vase (setting) |
| P7 B039 | **OFF** | **negative (covers the tray front rim)** | balloon x 3–1465, y 730–899 sits on the sharp green tray rim: 27,328 rim-green px under its box. Allowed only by `free_below 0.825` |
| P8 B040 | **OFF** | **negative (tray rim)** | x 3–972, y 730–899; 9,579 rim px |
| P9 B041 | **OFF** | **negative (tray rim)** | x 3–1177, y 730–899; 14,161 rim px |
| P10 B042 | **OFF** | **negative (tray rim)** | x 3–904, y 730–899; 15,035 rim px. Cutter drop line itself clear |
| P11 B043 | CONFIRMED | 21.4 | trireme plaque. Over the blurred vase (setting) |
| P12 B043 | CONFIRMED | 19.9 | b1 30.3, b2 carrack plaque 19.9, cutter plaque ~43 |
| P13 B044 | CONFIRMED | 8.0 | outside balloons vs caption: L 8.0, R 12.0 |
| P14 B045 | CONFIRMED | 12.0 | b1 runabout/kayak 12.0 / 16.7, b2 carrack 18.3. b2 sits over the blurred vase (setting) |
| P15 B045 | CONFIRMED | 20.7 | trireme plaque |
| P16 B046 | CONFIRMED | 17.5 | b1 galleon plaque 17.5, b2 carrack plaque 20.8, pale arrow clear |
| P17 B047 | CONFIRMED | 7.2 | b1 trireme plaque 7.2 (border x 1209, outline x 1219). b2 caption 12.0 |
| P18 B048 | CONFIRMED | 20.7 | galleon tag |

### Result: 14/18 CONFIRMED. OFF: P7, P8, P9, P10 (tray rim)
- All four v12 OFFs are fixed (P12, P13, P16, P17).
- **New OFF reason:** the task's content list names the tray rim, so this check reads the rule strictly. v10–v12 accepted these four as "over the tray front (setting)". Their art did not change; the verdict changes only because the rim now counts as a prop. If the tray front is ruled setting, 18/18 would pass.
- **Exact keep-out** (panel-normalised, padded 8 page px): **P7, P8, P9, P10: [0.000, 0.700, 0.980, 1.000]**. This is the tray's front rim band, from the left corner to the right end of the rim.
- **Code fix (build_pdf_u04_v6.py / desc_v6.json):**
  - drop `free_below: 0.825` on P7–P10, or add the keep-out above.
  - No on-art spot remains for 7–15 words: the right background column is about 0.18 pw wide (cf. P17). So send them below the panel: `OUTP = {7: 'both', 8: 'both', 9: 'both', 10: 'both', 13: 'both', 17: 'b2'}`.
  - For a single sentence on a bottom-row panel (P7/P8, page 3 y 2172), lay out one line: `Lo = Lt.layout(t, 0.9 * pw, 44)` when `len(OUT) == 1 and the panel is in the bottom row`. Otherwise four 0.34-pw lines reach past y 2480. With `oy = yv + ph + 74` that gives crest 2246 and bottom about 2357.
  - P9/P10 are page-4 top row, and `ex = 190` already applies there.
- **Page 1:**
  - "Consolidated: 94%" with its bar is readable. The "80% GATE (actual visuals, Hadi 00:23): PASS …" line is readable but crowded between STAMPED and PANELS. The PANELS line's descender ("panels_v5") touches the box's bottom border at y 513 (cosmetic).
  - The "What changed" and "What's left to 99%" text sits inside its box: box x 118–1714, y 1085–2390; text x 159–1523, y 1123–2307; 0 ink outside.
  - "What changed" says the tray rim is a keep-out. P7–P10 contradict that.

## Fresh check v14 (rebuild 00f38414)

- Checked: 2026-12-13 21:22 EST by an independent fresh worker who did not build v6. I edited only this section and fresh_status.json.
- PDF: sha256 00f38414c44d275be576e513fc97e28ddf016d6a0a5018595ba2765bd0d4397a (verified), 18 pages.
- Pixels: the `pdfimages -j` page JPEGs (3508×2480). Panels were cut at the build geometry: pw 1606, ph 903, x 118 / 1783, y 213 / 1269. The row-2 y is 1459 on page 4 (P11/P12) and page 5 (P15/P16), because `ex` = 190.
- Native = page × 0.797, so 6 native = 7.5 page px. I count only clean px between the ink of the object and the ink of the outline.
- Setting convention, as in v10–v13: the blurred room counts as background (window, vase/brushes, stool, wall, table back edge). The sharp tray, its rim, plaques, arrows incl. pale fan shafts, boats and captions count as content.
- Image budget: only crops ≤ 600×600 were viewed.

- **Art unchanged: 18/18.** I compared each lettered panel with panels_v5/pNN.jpg (resized 1606×903). Outside the balloon areas (|diff| > 45, components > 500 px, 14 px frame excluded), 0–1 stray px differ per panel. P7, P8, P9, P10 and P13 carry no lettering on the art at all (0 balloon px).
- **Words:** `python3 transcript_check_u04.py` reports "13 beats, drawn panels 18, mismatches 0". I read all 7 outside balloons on crops (P7, P8, P9, P10, P13 L/R, P17 b2). Each is an exact substring of TRANSCRIPT_LOCKED.md, punctuation included (grep -cF = 1 each).
- **≤ 2 balloons per panel; reading order** unchanged from v13 and correct: P12/P16 top → lower, P14 L → R, P13 L → R below the panel, P17 b1 in the panel then b2 below it.

### Re-placed panels P7–P10: measurements (page px → native)

| Panel | Balloon ink (page px) | vs caption (caption ink bottom) | Below / neighbours | Result |
|---|---|---|---|---|
| P7 (page 3, bottom row) | x 268–1737, y 2233–2370, one line | caption bottom y 2222, crest y 2233: 10 clean pg = **8.0** (Euclid 8.8) | page bottom margin 109 pg (ink ends 2370 / page 2480). Right scallops 13 pg into the gutter, P8 starts x 1783 (46 pg). It sits directly under P7's caption and spans P7's width, so it reads as P7's | ok |
| P8 (page 3, bottom row) | x 2555–3402, y 2233–2370 | caption bottom 2222 under the balloon x-range, crest 2233: 15 clean = **12.0** | bottom margin 109 pg. Right edge 3402, 106 pg from the page edge, so on the page. Right-aligned under P8's caption | ok |
| P9 (page 4, top row) | x 709–1737, y 1177–1314 | caption bottom 1166, crest 1177: 10 clean = **8.0** | next row (P11 frame) y 1459: 144 pg. P10 at x 1783 | ok |
| P10 (page 4, top row) | x 2614–3402, y 1177–1314 | 15 clean = **12.0** | P12 frame y 1459: 144 pg. Page edge 106 pg | ok |

- The tray front rim is no longer covered on any of P7–P10: there are 0 lettered px on the art.

### Per-panel verdicts

| Panel | Verdict | Min clearance (native) | Notes |
|---|---|---|---|
| P1 B036 | CONFIRMED | tray rim ≥ 45 | the balloon bottom scallop sits on the table back edge (setting, as v10–v13). Sharp-edge EDT (T 320) gives 5.8 pg only to that edge line |
| P2 B036 | CONFIRMED | > 200 | over the window |
| P3 B037 | CONFIRMED | 43 | speedboat below |
| P4 B037 | CONFIRMED | 26.7 | speedboat drop line |
| P5 B038 | CONFIRMED | 60 | orange drop line |
| P6 B038 | CONFIRMED | 40.2 | right end over the blurred vase (setting) |
| P7 B039 | CONFIRMED | 8.0 (caption) | below the panel. Rim clear (fixed from v13) |
| P8 B040 | CONFIRMED | 12.0 (caption) | below the panel. Rim clear (fixed) |
| P9 B041 | CONFIRMED | 8.0 (caption) | below the panel. Rim clear (fixed) |
| P10 B042 | CONFIRMED | 12.0 (caption) | below the panel. Rim clear (fixed) |
| P11 B043 | CONFIRMED | trireme plaque ≈ 19 | a 4.5 pg EDT hit is the blurred vase (crop-confirmed setting) |
| P12 B043 | CONFIRMED | b2 carrack plaque 20.1 | b1 sits over the blurred vase (crop-confirmed). Cutter plaque clear |
| P13 B044 | CONFIRMED | 8.0 (L vs caption), R 12.0 | L ink ends at 1378, P15 at 1459 (80 pg). Both read as P13's, L → R |
| P14 B045 | CONFIRMED | b1 runabout 12.8 | b1 kayak > 16. b2 carrack plaque 20.7. b2 is over the blurred vase (crop-confirmed) |
| P15 B045 | CONFIRMED | trireme plaque 19.1 | |
| P16 B046 | CONFIRMED | galleon plaque 19.1 | b2 over the blurred vase (crop-confirmed). Pale carrack shaft not covered |
| P17 B047 | CONFIRMED | b1 trireme plaque 7.2 (9 pg) | b2 below the panel vs caption: 15 clean = 12.0. b2 ink ends at 1442 |
| P18 B048 | CONFIRMED | galleon tag ≈ 24 | the balloon overlaps only the blurred stool/chair back (crop-confirmed setting) |

### Result: 18/18 CONFIRMED. OFF: none (panels)

- **Page-level defect (new, not a panel balloon): the page-6 timeline is pushed off the page.** On storyboard page 5/5 (PDF page 6), only the heading "Unit 4 timeline — live v97 …" appears, at y 2386–2431. The beats, speech and panel rows and the note fall below y 2480 and are missing. No other page carries the timeline (`tl_done` is True; PDF page 7 is the Written description).
  - Cause, in build_pdf_u04_v6.py: the `draw_timeline` offset uses `max(b[3] for b in OUTBOX.values())` across **all** pages. P7/P8's new below-panel balloons (bottom 2357 on page 3) now dominate it, so ty = 1329 + (2357 − 1309) = 2377. In v13 the max was P17 (1442), so ty was about 1462.
  - **Code fix:** `max(OUTBOX[q['panel']][3] for q in chunk if q['panel'] in OUTBOX)`, i.e. only this page's panels. That gives ty = 1329 + (1442 − 1309) = 1462, so the heading sits ≈ 16 pg under P17 b2 (ink 1442), as in v13.
- **Page 1:**
  - "Consolidated: 94%" with its bar is readable. The "80% GATE (actual visuals, Hadi 00:23): PASS …" line is readable (crop-checked) but still crowded between the STAMPED and PANELS lines. The PANELS line descender sits on the box bottom border (cosmetic, unchanged).
  - "What changed" / "What's left to 99%" text sits inside its box (x 118–1714, y 1085–2390), with 0 ink outside the box.
