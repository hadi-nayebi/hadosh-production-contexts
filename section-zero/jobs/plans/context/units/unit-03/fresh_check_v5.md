# Unit 3 storyboard v5 — fresh check
Checker: fresh independent worker (did not build v5 or its panels) · Sun 2026-12-13 ~17:30 EST
Object: unit-03-storyboard-v5.pdf (19 pages, 31 panels; P23/P28 retired)

## Method
- Rendered all 19 pages with `pdftoppm -r 110`. Collage pages 2, 3, 4, 6 and 7 were also rendered at 250 dpi, and every tight balloon edge was zoomed.
- Each panels_v5 image was compared side by side with its source frame (groundtruth/v1/pNN.jpg; for P30, groundtruth/live_v97/07815.png), plus a mean abs diff per panel. Every diff was ≤19.3/765, and P30 vs the live frame was 3.6.
- md5: panels_v5 p22 = v2b p22 = v2b p23, and panels_v5 p27 = v2b p27 = v2b p28, so both merges are true duplicates. p31 = v2b p31.
- Balloon words were read off the page images and checked against TRANSCRIPT_LOCKED.md. The PDF has no text layer, so this was done visually.
- Description lines were read on pages 9–12 and compared with the pictures and with the live frames 07815, 07917 and 07956.
- P30 tail claim: the orange speedboat-tag pixel centroid was measured in p26/p27 (x 636.8), 07815 (x 685.0) and 07917 (x 636.8).
- Balloon clearance: the min gap between the balloon outline and the nearest label was measured on the 250 dpi crops and converted to native panel px (frame width 1280). Pass = 6 px or more.
- Nothing was edited apart from this file and fresh_status.json. There was no rebuild and no GitHub write.

## Panels
| Panel | Verdict | Content vs frame | Balloons (exact · order · ≤2 · clear) | Description vs picture | Look issue |
|---|---|---|---|---|---|
| P1 | CONFIRMED | top-down tray, c.1600 tag, canoe/yacht/galleon, [8] match | "You guessed it right." exact (hinge-in) | ok | – |
| P2 | CONFIRMED | readout [8, −5] matches | exact | ok | – |
| P3 | CONFIRMED | low tray, 3 boats on line, [8, −5] | exact, sits on the wood above the tray | ok | – |
| P4 | CONFIRMED | galleon + brown loop + Size | 2 balloons, exact, in order | ok | header prints "beat-local +-0.03" (format, page-level) |
| P5 | CONFIRMED | dashed vertical guide through galleon | exact | ok | – |
| P6 | **OFF** | labels/axis/galleon match | words exact, order ok, BUT balloon 2's top scallop touches the descenders of "Longer history" (gap ≈1 px native) | ok | <6 px clearance; also "+-0.07" header format |
| P7 | CONFIRMED | yacht under galleon, dashed line | exact; balloon 2 clears "Longer history" by ≈7 px native | ok | – |
| P8 | CONFIRMED | same picture as P7 | exact | ok | – |
| P9a | CONFIRMED | runabout mid-glide | exact (locked "And …"); ASR note correctly says live drops "And" | ok | – |
| P9 | **OFF** | runabout lower-left, dashed guide | exact | the description carries "LIVE AUDIO vs LOCKED (B025): delete locked 'and'", but P9's line has no "And" (it belongs to P9a), so it's a beat-level note on the wrong panel | – |
| P10a | **OFF** | brown size axis, dashed guide | exact | carries "insert 'in'" (B026 "compare in both"), but that word is in P10's line, not P10a's | – |
| P10 | CONFIRMED | solid guides | exact | ok (ASR note belongs here) | – |
| P11 | CONFIRMED | centre dot, dashed guides | exact | ok | – |
| P12 | CONFIRMED | 3 arrows + projections | exact | ok | – |
| P13 | CONFIRMED | arrows hold, projections faint | exact | ok | – |
| P14 | **OFF** | teal kayak, brown canoe, tethers match | words exact, order ok, BUT balloon 2's bottom scallop sits ≈3 px native above the "h"/"L" ascenders of "Longer history" | ok | <6 px clearance |
| P15 | CONFIRMED | kayak/canoe slightly higher | exact | ok | – |
| P16 | CONFIRMED | 2 dark arrows, 3 dim | 2 balloons, exact | ok | – |
| P17 | CONFIRMED | yacht arrow dark | 2 balloons, exact | ok | – |
| P18 | CONFIRMED | dimmed, drops + chevron | exact | ok | – |
| P19 | CONFIRMED | loop round kayak+canoe, drops, dotted line | 2 balloons, exact | ok | – |
| P20 | CONFIRMED | 7 tags as listed | exact | ok | "+-0.17" header format |
| P21 | **OFF** | 12 tags, green kayak/canoe bars | words exact, but balloon 2's bottom is ≈5.8 px native above "Longer history" (borderline under 6) | carries "replace locked 'yet' -> 'yeah'", but "Yet" is in P22's line, not P21's | <6 px (borderline) |
| P22 (merged P23) | CONFIRMED | green canoe↔hovercraft bar, kayak plain; byte-identical to old p22/p23 | 2 balloons: "Now look at the canoe and the hovercraft." / "Their arrows point almost opposite ways. Yet both are boats." exact, in order; ≈25 px clear of carrack | ok; merge note and yet→yeah ASR note are correct for this panel | – |
| P24 | CONFIRMED | thumbnail top-left | exact; clear of thumbnail | ok | – |
| P25 | CONFIRMED | thumbnail + full fan | 2 balloons, exact; balloon 2 ≈15 px clear of carrack | ok | – |
| P26 | CONFIRMED | orange speedboat / mint houseboat tags, 2 short arrows | 2 balloons, exact | ok | – |
| P27 (merged P28) | CONFIRMED | held pair picture; byte-identical to old p27/p28 | balloon 1 "Which one would you expect to move faster?" (B034) and balloon 2 "They're similar in size and history, but the speedboat is faster. Where could that show on this map?" (B035 s1+s2), exact, in order, clear | ok; the pulse and dashed size guides are the B035 layer in scene JSON (pulse-speedboat-b035, size-guides) and are described as motion over the held frame | – |
| P29 | CONFIRMED | speedboat tag up at centre, arrow swung | 2 balloons, exact | ok; live freeze at 255.97 s noted | – |
| P30 | **OFF** | panel = live 07815 frame (diff 3.6/765); tag x 685 = right of home, mid-slide ✓ | 2 balloons, exact, clear | first half is right: frozen 255.97–261.57 s, speedboat tag slightly right of home. The tail is wrong: "at 263.90 s (07917.png) the speedboat tag has slid right, beside the houseboat tag". Measured, it has gone back LEFT to its home spot (x 636.8 = P26/P27). The proposal is properly separated ("SEPARATE NOTE — PROPOSED, not in the film") ✓ | – |
| P31 | CONFIRMED | staging B036 frame (History/Size axes, houseboat/speedboat, [6, 2]) = groundtruth p31 (diff 4.6) | exact | ok: describes live 07956 (low-angle drop, tag fan kept, 3D houseboat + speedboat, [6, 2]), which matches the frame, and the difference from the stamped picture is stated | – |

**Result: 25/31 CONFIRMED.** OFF: P6, P9, P10a, P14, P21, P30.

## Page 1 (score) and other pages
- The score is honest. Checked items 15+10+10+5+10+15+15+5 = 85. The fresh item shows 0/14 as pending and Hadi 0/1. The "What's left" list matches (fresh check, Hadi's 1% calls, film defects kept out of the PDF score).
- The 99% claim depends on this check reaching 31/31. It is not there yet.
- Non-panel defects. None of these block a panel, but they should be fixed in the same rebuild:
  1. Negative beat-local offsets print as "+-0.03" and similar. This shows up in the panel headers (P4, P6, P20), on the timeline page and on the audio-check page.
  2. The timeline caption runs off the right page edge ("…window 258.92–264.52" is clipped).
  3. Appendix 1 has the same wrong tail claim ("263.90 s: speedboat tag beside the houseboat tag" after "slide resumes"). It should say the tag is back at its home spot.
  4. Appendix 4 still says "P30 = graded P28 + a code-drawn PROPOSED shimmer" in the history run-on, with no "(v4, superseded)" label.
  5. desc_v5.json panel 30 `new_visual` is stale ("the held B035 end frame (P28 frame) … shimmer"). It is not rendered, but it contradicts `moves`.

## Code-only fixes (desc_v5.json / make_desc_v5.py / collage keepouts, then rebuild_v5.sh)
- **P6:** in desc_v5.json panel 6, change keepout[1] from [0.22,0.34,0.45,0.42] to [0.22,0.33,0.45,0.445]. The label's dark pixels span y 0.357–0.418, and the scallop overhang needs the extra room. Re-measure: gap must be 6 px native or more.
- **P14:** in panel 14, change keepout[1] from [0.22,0.34,0.45,0.42] to [0.22,0.315,0.45,0.43]. Re-measure the same way.
- **P21:** in panel 21, change keepout[0] from [0.21,0.35,0.88,0.47] to [0.21,0.315,0.88,0.47]. Re-measure the same way.
- **P9 / P10a / P21 ASR notes:** in make_desc_v5.py, append the "LIVE AUDIO vs LOCKED" diff only to the panel whose balloon text contains the diffed locked word. That puts B025 "And" on P9a, B026 "compare … both" on P10 and B032 "Yet" on P22. Remove the note from P9, P10a and P21.
- **P30:** in panel 30 `moves`, replace "the speedboat tag has slid right, beside the houseboat tag, same camera" with "the speedboat tag is back at its home spot left of the houseboat tag (same x as P26/P27: the size slide returning), same camera". Set `new_visual` to match the picture: "live v97 frame 260.50 s (07815.png), frozen mid-slide; shimmer/glint PROPOSED only (separate note)". Make the same wording change in Appendix 1.
- **Format:** print beat-local offsets as f"{v:+.2f}" everywhere: headers, timeline page and audio page.
- **Timeline:** wrap or shorten the caption so it stays inside the page margin.

## Re-check (v5 rebuild 84ab5ae4)
Checker: a second fresh, independent worker. I did not build v5 and did not write the check above. Run Sun 2026-12-13 ~18:10 EST.
Object: unit-03-storyboard-v5.pdf, sha256 84ab5ae4392ea5b65967bb0f6b656aab5d33370c475135c39c1afd322e804893 (19 pages, 31 panels).

### Method
- All 19 pages rendered with `pdftoppm -r 110`. Pages 2–8 also rendered at 250 dpi.
- Clearance: each balloon junction was cropped at 250 dpi and binarised (gray <100). The gap was taken column by column, from the balloon outline's last dark pixel to the first dark pixel of the label or plaque, then converted to native frame px. Panel width on the page maps to 1280, so the factor is 1.437 for small panels, 0.948 for medium panels and 0.709 for wide panels. Pass = 6 px native or more. This is the same rule that made P21 OFF at 5.8.
- `pdftotext` returns 19 characters, which means the PDF has no text layer and the grep has nothing to search. Pages 1 and 9–19 were therefore read as images instead. No claim that the tag "slid right" or that it sits "beside the houseboat tag" remains. The old phrase "rest of B035's slide plays under" is gone. Pages 1, 12, 16 and 17 now say "rest of B035's move plays under … the size slide returning … back at its home spot left of the houseboat tag". Page 1 and the page-19 score still quote the previous check's OFF list ("P30 (263.90 s tail says tag slid right…)"). That is a quote of the old finding, not a description claim.
- The other panels were glanced over at 110 dpi. Every junction under ~20 lo px was then measured at 250 dpi.

### The six re-checked panels
| Panel | Verdict | Evidence |
|---|---|---|
| P6 | CONFIRMED | Balloon 2 now sits below "Longer history". The label's last dark row is 113 and the balloon's first dark row is 124, giving a gap of 10 px at 250 dpi = **14.4 px native**. Words match the lock exactly ("Let's use the space above the line for boats whose designs go back a long way," / "and the space below for more recent designs."). 2 balloons. "More recent designs" stays visible. |
| P9 | **OFF** | The ASR note is fixed: P9's description has no LIVE AUDIO line, and the B025 "and" note is now on P9a, where the word is. The balloon is not clear. Its bottom scallops sit **8 px at 250 dpi = 5.7 px native** above the ascenders of "Longer history" (column x=1643 on page 3: outline rows 475–480, label from 489). keepout[1] is still the old [0.22,0.34,0.45,0.42]. Words match the lock exactly. 1 balloon. |
| P10a | CONFIRMED | The note is removed. The B026 "insert 'in'" note is on P10 ("compare both"). Balloon is ~37 native px clear. Words exact. |
| P14 | CONFIRMED | Both balloons sit in the top band, about **65 px native** above "Longer history". Words exact, in order. |
| P21 | CONFIRMED | Balloon bottom at row 137 vs label top at row 174, giving **~52 px native**. The B032 "yet→yeah" note is gone from P21 and now on P22, where the word "Yet" is. Words exact, 2 balloons. |
| P30 | **OFF** | The description is now right. Frozen 255.97–261.57 s, tag slightly right of home, mid-slide (this matches the picture). After 261.57 s the size slide returns, and at 263.90 s the tag is back home left of the houseboat, same x as P26/P27. It also says "no shimmer is in the film", and the shimmer is a separate note labelled "PROPOSED, not in the film". Appendix 1, page 1, S&W weak 4 and the page-19 score all say the same. The balloon is not clear: balloon 2 "Can you find it?" has a bottom scallop **4 px at 250 dpi = 3.8 px native** from the top of the "L" in "Longer history" (crop x≈338). keepout is still the old [0.21,0.35,0.88,0.47]. Words exact. 2 balloons. |

### Other panels: new clearance findings
The previous check marked these panels CONFIRMED, but measured with the method above they fall under 6 px. The cause is the same in each: they still carry the old keepout top of 0.34 or 0.35.
| Panel | Verdict | Evidence |
|---|---|---|
| P17 | **OFF** | Balloon 2 "Its arrow points a different way." almost touches "Longer history". Outline rows 84–86 vs label from row 89 (x=324), giving **2.9 px native**. This is visible to the eye at 250 dpi. keepout [0.22,0.34,0.45,0.42]. |
| P22 | **OFF** (borderline) | Balloon 2's bottom scallop to the top of the carrack plaque is 8 px at 250 dpi = **5.7 px native**. The previous check measured "≈25 px". That figure was probably taken to the carrack text, not the plaque. keepout [0.21,0.35,0.88,0.47]. |
| P25 | **OFF** (borderline) | Balloon 2 to the top of the carrack plaque is 6 px at 250 dpi = **5.7 px native**. keepout [0.21,0.35,0.88,0.47]. |
| P7 | CONFIRMED | Balloon 2's top to the descenders of "Longer history" is 5 px at 250 dpi = **7.2 px native**. This is tight but passes, and agrees with the previous check's ≈7. |
| P19 | CONFIRMED | Balloon 1 to "Longer history" = **8.5 px native**. |
| P27 | CONFIRMED | ~26 px native to "Longer history" and ~30 px native to carrack. |
| All others (P1–P5, P8, P9a, P10, P11, P12, P13, P15, P16, P18, P20, P24, P26, P29, P31) | CONFIRMED | Clearance is ≥20 lo px on visual inspection, which is ≥20 px native. Content, words and descriptions are unchanged from the previous check. |

**Result: 26/31 CONFIRMED.** OFF: P9, P17, P22, P25, P30. Every one of these is a balloon clearance issue. Words, ≤2 balloons, ASR-note placement and the P30 description all pass.

### Non-panel notes (do not block panels)
- Page 1: the right-hand status tag "B035.1 picture: frozen, then the tag slides back home · motion PROPOSE…" is clipped at the right page edge.
- Timeline page: the offset "+4.64–+13.30" uses a different separator style from the other rows ("+0.20– +1.20"). This is cosmetic. The "+-" format bug is fixed.
- Page 1 "What's left" and the page-19 score still state the 25/31 result. Both need regenerating after this check.

### Code-only fixes (desc_v5.json via make_desc_v5.py, then rebuild_v5.sh; no art change)
- Add to make_desc_v5.py next to the existing lines 48–50:
  - `by[9]['keepout'][1] = [0.22, 0.315, 0.45, 0.43]` (P9)
  - `by[17]['keepout'][1] = [0.22, 0.315, 0.45, 0.43]` (P17; index [1] is the "Longer history" keepout in this panel)
  - `by[22]['keepout'][0] = [0.21, 0.315, 0.88, 0.47]`; the same for `by[25]['keepout'][0]` and `by[30]['keepout'][0]` (use the key form the file already uses for by[6]/by[14]/by[21])
- Better still, apply it generically: replace every keepout whose box is [0.22,0.34,0.45,0.42/0.43] with [0.22,0.315,0.45,0.43], and every [0.21,0.35,0.88,0.47] with [0.21,0.315,0.88,0.47]. That covers panels 7–13, 15–20, 22, 24–27, 29 and 30, all of which carry the old box. Then re-run the column-gap measurement on every panel, not only the flagged ones, with pass = 6 px native or more.
- Add a placement-time assert to the collage: minimum balloon-outline-to-dark-label distance ≥6 px native. That way this defect class is refused in code instead of being found by eye.
- Clip fix on page 1: wrap or shorten the status tag line.

## Re-check 3 (rebuild 691432c1)
Checker: a third fresh, independent worker. I did not build v5 or write either check above. Run Sun 2026-12-13 ~19:45–20:10 EST.
Object: unit-03-storyboard-v5.pdf, sha256 691432c11b8bd2f8822f8d7ddebc90208a59e7ca44f1d60a6cbfbe006d4e0ab9 (19 pages, 31 panels, no text layer).

### Method (all measurement in code; only small crops or ≤900 px montages were viewed)
- Collage pages 2–7 were rendered at `pdftoppm -r 250`. Panel rectangles came from `collage_u03_v5.layout()` (×250/300). Native factor = 1280 / rendered panel width: small panels 1.432–1.440, medium 0.946, wide 0.705.
- **Art.** md5 of panels_v5: 30/31 files are byte-identical to panels_v2b (= v4 stamped). p30 differs by design (live frame): MAD vs groundtruth/live_v97/07815.png = 0.84/255 at 640×360. On the rendered pages, the mean abs diff vs the stamped art (LANCZOS-resized, balloons/tag/border masked) is 2.4–10.5/255 on every panel, which is resampling and JPEG noise only. Art is unchanged.
- **Balloons.** Masks were built from the cream fill where the render differs from the art, then closed, hole-filled, and grown to the outline. Overlap with art was counted under each mask.
- **Clearance.** Measured to "label/plaque" ink, meaning art pixels with gray < 75 inside each desc_v5.json keepout box (±15 rows), with edges excluded. I took the binarised column gap (balloon outline edge → first label pixel, above or below) and the Euclidean minimum, both in native px. Every nearest point under 15 px was cropped and inspected. Three were dark wood grain, not a label (the P24/P25 thumbnails and the P10 galleon corner). Their real gaps are about 20 px native.
- **Words.** All balloons were read from ≤900 px montages of the six pages. By code, `balloons == balloon_text` holds for every panel, and every balloon string is a verbatim substring of TRANSCRIPT_LOCKED.md (P1 = the "Hinge in (Unit 2)" line).
- **P30 description.** Checked in desc_v5.json: frozen 255.97–261.57 s; at 263.90 s the tag is "back at its home spot left of the houseboat tag"; "no shimmer is in the film"; the shimmer appears only in `proposal` ("PROPOSED, not in the film"); `new_visual` matches. The strings "slid right" and "beside the houseboat" are absent from desc_v5.json.

### Measured clearance (native px, min over the panel's balloons, to "Longer history" label / tag plaques)
| Panel | Previous | Now | Note |
|---|---|---|---|
| P6 | 14.4 | **17.2** (eu; balloon 2 below label) | pass |
| P7 | 7.2 | **8.4** (eu; balloon 2 below label descenders) | pass, unchanged placement |
| P9 | 5.7 | **21.1** col / 21.9 eu | pass, fixed |
| P14 | 65 | **65.5** label; 18.0 to galleon box | pass |
| P17 | 2.9 | **64.3** eu / 66.2 col | pass, fixed (both balloons now in top band) |
| P19 | 8.5 | label **64.8**, BUT balloon 2 **covers drawn content** (0.7 px, overlap) | **OFF** |
| P21 | 52 | **63.5** | pass |
| P22 | 5.7 (carrack plaque) | **63.4** col / 63.5 eu to label row (carrack plaque included) | pass, fixed |
| P25 | 5.7 (carrack plaque) | **21.8** col / 18.1 eu to carrack plaque; thumbnail ≈20 (crop-checked) | pass, fixed |
| P30 | 3.8 | **66.2** col / 63.5 eu | pass, fixed |

**P19 detail.** The raised keepouts pushed balloon 2, "in size and in history.", out of the top band and down into the middle of the plot (box x 0.456–0.787, y 0.455–0.613 of the panel; panel band 0.6 allows this). There it covers drawn content for this beat:
- the right end of the brown loop round the kayak and canoe
- the canoe's dashed horizontal projection line
- the vertical centre axis
- the galleon's dashed drop line

All of these are visible in the 250 dpi crop. Mask/art overlap is 31 px in the kayak/canoe keepout and 2 px in the galleon keepout, and the balloon outline sits on the loop tip. Words are exact and the order is right (balloon 1 is at the top). Suggested code fix: set P19 `band` to 0.34 so both balloons stay in the top band above the tray, the way P17 and P14 place them. Alternatively, widen keepout[2] to cover the loop, dashes and axis (≈[0.20, 0.40, 0.86, 0.62]). Then re-run this measurement.

### Per-panel table
| Panel | Verdict | Content = stamped art | Balloons exact · ≤2 · order | Clear of labels/plaques ≥6 & no cover | Description |
|---|---|---|---|---|---|
| P1 | CONFIRMED | md5 = v2b | 1, hinge line exact | 159.8 col | ok |
| P2 | CONFIRMED | md5 = v2b | 1, exact | 103.7 col | ok |
| P3 | CONFIRMED | md5 = v2b | 1, exact | 146.6 col | ok |
| P4 | CONFIRMED | md5 = v2b | 2, exact, in order | 58.7 col | ok |
| P5 | CONFIRMED | md5 = v2b | 1, exact | 57.3+ | ok |
| P6 | CONFIRMED | md5 = v2b | 2, exact, in order | 17.2 | ok |
| P7 | CONFIRMED | md5 = v2b | 2, exact, in order | 8.4 | ok |
| P8 | CONFIRMED | md5 = v2b | 1, exact | 122 | ok |
| P9a | CONFIRMED | md5 = v2b | 1, exact | 120 | ok (B025 "and" note here) |
| P9 | CONFIRMED | md5 = v2b | 1, exact | 21.1 | ok |
| P10a | CONFIRMED | md5 = v2b | 1, exact | 11.5 (galleon box) / 120 label | ok |
| P10 | CONFIRMED | md5 = v2b | 1, exact | 61.6 label; galleon ≈20 (crop-checked) | ok |
| P11 | CONFIRMED | md5 = v2b | 1, exact | 10.1 (galleon box) / 121 label | ok |
| P12 | CONFIRMED | md5 = v2b | 1, exact | 63.4 | ok |
| P13 | CONFIRMED | md5 = v2b | 1, exact | 64.8 | ok |
| P14 | CONFIRMED | md5 = v2b | 2, exact, in order | 65.5 / galleon 18.0 | ok |
| P15 | CONFIRMED | md5 = v2b | 1, exact | 120 | ok |
| P16 | CONFIRMED | md5 = v2b | 2, exact, in order | 10.1 (galleon box) / 122 label | ok |
| P17 | CONFIRMED | md5 = v2b | 2, exact, in order | 64.3 | ok |
| P18 | CONFIRMED | md5 = v2b | 1, exact | 17.0 (galleon box) / 120 label | ok |
| P19 | **OFF** | md5 = v2b | 2, exact, in order | label 64.8, but balloon 2 covers the loop tip, dashed projection, centre axis and galleon drop line | ok |
| P20 | CONFIRMED | md5 = v2b | 1, exact | 121 | ok |
| P21 | CONFIRMED | md5 = v2b | 2, exact, in order | 63.5 | ok (yet→yeah note on P22) |
| P22 (merged P23) | CONFIRMED | md5 = v2b | 2, exact, in order | 63.4 | ok |
| P24 | CONFIRMED | md5 = v2b | 1, exact | 109 label; thumbnail ≈20 (crop-checked) | ok |
| P25 | CONFIRMED | md5 = v2b | 2, exact, in order | 18.1 carrack; thumbnail ≈21 (crop-checked) | ok |
| P26 | CONFIRMED | md5 = v2b | 2, exact, in order | 50.3 | ok |
| P27 (merged P28) | CONFIRMED | md5 = v2b | 2, exact, in order | 11.5 (carrack plaque) | ok |
| P29 | CONFIRMED | md5 = v2b | 2, exact, in order | 64.8 | ok |
| P30 | CONFIRMED | = live 07815 (MAD 0.84) | 2, exact, in order | 63.5 | ok (frozen 255.97–261.57 s, tag home left of houseboat by 263.90 s, shimmer PROPOSED only) |
| P31 | CONFIRMED | md5 = v2b | 1, exact | 426 | ok |

**Result: 30/31 CONFIRMED.** OFF: P19, a regression in this rebuild: balloon 2 moved into the plot and covers drawn content. Every previous OFF (P9, P17, P22, P25, P30) now clears by 18 px native or more.

## Re-check 4 (rebuild 237b5e55)
Checker: a fourth fresh, independent worker. I did not build v5 or write any check above. Run Sun 2026-12-13 ~20:10–20:40 EST.
Object: unit-03-storyboard-v5.pdf, sha256 237b5e55b51c6c0fa53ca8a85e8d70084b5b03539c5a04387ee7255bc6247ce3 (19 pages; each page is one embedded 3508×2480 JPEG at 300 dpi).

### Method
- Page images were pulled out with `pdfimages -j` at 300 dpi, the embedded resolution, with no re-rasterising. Panel rects came from `collage_u03_v5.layout()`. Native factor = 1280 / panel width: wide 0.587, medium 0.789, small 1.193–1.200.
- **Balloon masks.** These are cream pixels where the page differs from the stamped art (panels_v5 resized with LANCZOS), closed and hole-filled, then grown to the dark outline. The panel-number tag is excluded.
- **Clearance.** Measured to label ink: art pixels with gray < 75 and low saturation inside each keepout box (±15 rows). Values are Euclidean minimums in native px, plus the column gap where noted. Every value under 25 px was crop-inspected. In all, 12 views were looked at, each ≤900 px wide or a ≤600 px crop.
- **Words.** By code, `balloons == balloon_text` holds for all 31 panels, every balloon string is a verbatim substring of TRANSCRIPT_LOCKED.md, and the maximum is 2 balloons per panel. P19's balloons were also read off the page image.

### (1) P19 in detail (band 0.34)
- **Placement.** Balloon 1 covers x 0.022–0.604, y 0.020–0.252. Balloon 2 covers x 0.606–0.937, y 0.020–0.178. Both are in the top band, side by side, above the tray. Balloon 2 is no longer in the plot.
- **Words.** Balloon 1 = "With a direction, we can see that the canoe and kayak are alike in more than one way:". Balloon 2 = "in size and in history.". Together they are exactly one line of TRANSCRIPT_LOCKED.md (grep count 1). Reading order is left → right, and there are 2 balloons.
- **Clearance** (native px, Euclidean):
  - "Longer history" label: **76.0**
  - galleon box (mast tip): **32.9** from balloon 2
  - kayak/canoe keepout (loop, dashes): **152.7**
  - neutral ink in the galleon keepout: 96.3
- **Overlap.** Mask/label-ink overlap is **0 px** in every keepout. The brown loop, the canoe's dashed projection, the centre axis and the galleon drop line are all fully uncovered (crop-checked).
- **Note, not a fail.** Balloon 1's lower scallop tips rest on the outer green tray rim, about 6 px native into it, and the balloon covers the top of the background book at top-left. That is scenery, not plot content. It is the same top-band treatment P14 and P17 have (their balloons overlap the rim too), and both were CONFIRMED in re-check 3. The grid floor, axis top and every label sit ≥ ~20 px native below the balloon. → **P19 CONFIRMED.**

### (2) Spot-check of the other 30 panels against re-check 3
| Panel | Re-check 3 | Now (300 dpi embedded) | Within ±1? |
|---|---|---|---|
| P9 | 21.1 col / 21.9 eu | **21.7 col / 22.3 eu** | yes (eu +0.4, col +0.6) |
| P22 | 63.4 col / 63.5 eu | **64.6 col / 63.6 eu** | yes (eu +0.1) |
| P30 | 66.2 col / 63.5 eu | **65.5 col / 63.7 eu** | yes (eu +0.2) |
| P7 | 8.4 eu | **6.5 eu, sub-pixel edge-to-edge 6.26** (integer rows: 5 clear page rows = 6.0) | **no**, so fully re-measured |
| P25 | 18.1 eu / 21.8 col (carrack plaque) | **22.9–23.7 eu** to the carrack plaque outline; thumbnail ≈21 (crop: 27 page px × 0.789) | **no**, so fully re-measured |

- **P7, full re-measure.** Balloon 2 (x 0.126–0.615, y 0.425–0.665) sits under the "Longer history" label. The closest point is the "y" descender at column 450–452. The art goes from 25 to 144 gray between rows 250 and 251, and the balloon outline starts at row 256–257. That leaves 5 clear page rows, and the sub-pixel 50%-crossing gap is **6.26 px native**. This is ≥6, so it passes, but with only ~0.3 px margin.
  - Re-check 1 measured 7.2 and re-check 3 measured 8.4 on this same placement. P7's inputs were not changed by this rebuild: make_desc_v5.py only adds `by[19]['band'] = 0.34`, and collage_u03_v5.py is dated 21:13Z, before re-check 3. So the spread is measurement method (250 dpi re-raster vs 300 dpi embedded), not movement.
  - Balloon 1 is clear of the book by about 25 px native (crop). Its 207-px "overlap" with keepout[5] is dark wood inside the box margin, not the book.
  - **CONFIRMED, thin margin.** Recommend a code-only bump of P7's keepout[1] bottom (0.43 → 0.445, like P6) at the next rebuild.
- **P25, full re-measure.** The balloon spans x 0.201–0.878, y 0.019–0.325. Its bottom outline is at page row 297, and the carrack plaque top outline is at row 326 in columns 1010–1150 (crop-checked). That is a column gap of about 23 px native and a Euclidean distance of 22.9. Two points under 6 px came from my mask: (1427,272) and (323,114). Crop inspection shows both are dark wood grain or the tray rim inside the keepout margins, not label or plaque ink. The thumbnail gap is ≈21. → **CONFIRMED.** Mine is the larger number, so the pass holds either way.
- **All 25 remaining panels, by code** (nearest neutral label ink, native eu):
  - P1 195.9, P2 193.8, P3 143.9, P4 211.1, P5 304.8, P6 16.7 (re-check 3: 17.2), P8 122.4, P9a 121.7, P10a 120.1, P10 63.2
  - P11 121.2, P12 62.4 (63.4), P13 64.8 (64.8), P14 65.6 (65.5), P15 121.5, P16 100.8, P17 64.5 (64.3), P18 121.5, P20 119.9, P21 63.9 (63.5)
  - P24 54.2, P26 82.8, P27 27.6 to label, P29 78.1, P31 448.7
  - Overlap with label ink is 0 px on every panel.
  - The balloon boxes match the band/placement re-check 3 describes, with all agreeing values within ±1.
  - The brown galleon and carrack plaque gaps (P10a/P11/P16/P18/P27, 10–17 px in re-check 3) are not picked up by the neutral-ink filter. Those panels' inputs are unchanged, so they carry over.

### (3) Page 1
- **Score shown.** "Consolidated: 99%", with the gold progress bar filled to 99% and "99% est. fresh check of v5, then Hadi's 1%". The checklist shows Panels vs frames at 14/15.
- **80% gate line: NOT PRESENT.** No 80% marker or gate line is drawn on the bar or anywhere on page 1. build_pdf_u03_v5.py page-1 code draws only the bar background and the fill (lines 36–37); there is no 80 tick. This fails item (3). It is a page-1 defect and is not counted in the panel tally.
  - Suggested fix: draw a vertical tick at `bx0 + 0.8*(bx1-bx0)` across the bar, labelled "80% visual gate".
- **Page-1 look defects (not panel items):**
  - The orange line "B035.1 picture: frozen, then the tag slides back home · motion PROPOSED" runs past the gold box and is clipped at the right page edge.
  - The "What's left to 99% / 100%" bullets (the FILM DEFECTS bullet) spill below the rounded box and run to the page bottom.

### Per-panel verdicts
- P1–P18 CONFIRMED (unchanged from re-check 3; P7 re-measured at 6.26, thin margin).
- **P19 CONFIRMED** (fixed: both balloons in the top band, 0 overlap, label 76.0, galleon 32.9).
- P20–P31 CONFIRMED (P25 re-measured at 22.9 to the carrack plaque).

**Result: 31/31 CONFIRMED.** No panel is OFF.
- Page 1 fails the "80% gate line" requirement: the score is shown, but there is no gate line. There are also two page-1 text overflows.
- P7 passes at 6.26 px native, which is right at the strict 6 px bar.

## Re-check 5 (rebuild 550d38bd)
Checker: a fifth fresh, independent worker. I did not build v5 or write any check above. Run Sun 2026-12-13 ~20:50–21:10 EST.
Object: unit-03-storyboard-v5.pdf, sha256 550d38bdc50109416dad65339834aeb5cb2f8643b87f800014c85169a8eef721. It has 19 pages, each one embedded 3508×2480 JPEG at 300 dpi, extracted with `pdfimages -j` (no re-raster).
Inputs changed since re-check 4: make_desc_v5.py line 57 sets P7 keepout[1] to [0.22, 0.315, 0.45, 0.445], and build_pdf_u03_v5.py changes page 1 (lines 43–44 and 62). collage_u03_v5.py is still dated 2026-12-13 21:13Z.

### Method
- Panel rects come from `collage_u03_v5.layout()`. Native factor = 1280 / panel width.
- Balloon masks are cream pixels where the page differs from the LANCZOS-resized panels_v5 art. Each mask is closed, hole-filled and grown to the outline. The panel-number tag component is excluded.
- Clearance is measured to label ink: art pixels with gray < 75 and sat < 40, inside each keepout ±15 rows. I report the Euclidean minimum, plus a per-column clear-row gap where noted.
- I viewed 6 images, all ≤900 px or ≤600 px crops.

### (1) P7 (page 3, rect 118,150 1067×600, factor 1.200)
- **Balloon 1:** "What about a yacht?". Interior x 0.129–0.427, y 0.025–0.172.
- **Balloon 2:** "Picture one with a modern design, about as big as the galleon.". Interior x 0.129–0.592, y **0.445**–0.665. In re-check 4 it was y 0.425–0.665, so it moved down about 0.02 of the panel, consistent with the keepout change.
- **Gap to the "Longer history" label:**
  - Euclidean **16.8 px native** (re-check 4: 6.26).
  - Per-column scan over cols 0.22–0.45: the minimum is **13 clear page rows = 15.6 native**, at col 307 (label bottom row 250, outline row 264). This includes the "y" descender. Crop-checked.
- **Gap to the other keepouts:**
  - Tag plaque keepout[0] (x ≥ 0.66): ≥ 68 page px = 82 native, with balloon 2's right outline at about 0.596.
  - keepouts [2], [3], [4]: ≥ 33.6 native (the code minimum over all keepouts for balloon 2 is the label, 16.8).
  - Book keepout[5]: balloon 1's left outline sits ≥ ~25 page px (≈30 native) right of the book edge (crop-checked).
- **Overlap with label ink:** 0 px for both balloons. Balloon 2 covers only empty tray grid, which is scenery, not drawn content.
- **Words and order:** both balloons are exact verbatim substrings of TRANSCRIPT_LOCKED.md. There are 2 balloons, reading order top → bottom. → **P7 CONFIRMED**, now with about a 10 px margin.

### (2) Other panels unchanged (vs re-check 4, native px)
| Panel | Re-check 4 | Now | ±1? |
|---|---|---|---|
| P9 | 22.3 eu | **22.32** eu (balloon y 0.024–0.321) | yes |
| P19 | label 76.0 | **76.51** (balloon 1) / **75.7** (balloon 2). Boxes: 0.024–0.601 × 0.024–0.246 and 0.609–0.934 × 0.024–0.173. Both are in the top band, overlap 0 | yes |
| P22 | 63.6 eu | **63.58** eu | yes |
| P25 | 22.9 to carrack plaque (outline row 297 / plaque row 326) | **22.9**: outline bottom row 297, plaque top row 327, 29 clear rows × 0.789 | yes |
| P30 | 63.7 eu | **63.69** eu | yes |

The balloon interior boxes sit consistently about 0.003–0.005 inside re-check 4's outline boxes on every panel. That is the outline-vs-interior method difference, not movement.

Code checks across all 31 panels:
- `balloons == balloon_text`
- every string is in TRANSCRIPT_LOCKED.md
- no panel has more than 2 balloons

No input other than P7's keepout changed, so the other 25 panels carry over from re-check 4.

### (3) Page 1
- **Score:** "Consolidated: 99%" is shown, with the gold fill at 99%.
- **80% gate:** a black tick sits at x = bx0 + 0.8·(bx1 − bx0) = page col ~3067 (dark cols 3064–3071 measured) across the bar, labelled "80% visual gate". Below it, in green: "80% gate PASS: 31/31 panels have a visual". **Present.**
- **Side lines:** the text right of the bar ends at col **3071**, inside the gold box border at col 3389. The orange "B035.1: frozen, then tag slides home" line is now short and fully inside the box.
- **Page edges:** the outer 10 px on all four edges hold no ink (min gray 255).
- **"What's left":** the last text row is **2077** and the box's bottom border is at rows 2387–2390, so it is inside with about 310 px to spare. The build also asserts `yy < HH - 100`.
- → **Page 1 PASS.**

**Result: 31/31 CONFIRMED. Page 1 PASS.** No panel is OFF. P7 now clears at 16.8 px native (Euclidean) / 15.6 (column), up from 6.26.
