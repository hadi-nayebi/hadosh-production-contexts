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
