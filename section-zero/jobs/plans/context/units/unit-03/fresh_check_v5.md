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
