# Unit 7 storyboard v3, round 2: independent fresh panel check

- Checker: a fresh subagent. I did not build the PDF and I am not the round-1 checker. The only file I edited is this one.
- Time: 2026-12-13 ~17:30 EST
- PDF: out/u07_v3.pdf, sha256 4233e80488bcfcc8ab857f41bdcf92c6840d3c46f1a3eec7a61940eff15bc0c1 (verified, matches expected).
- Method:
  - Pages 2–5 rendered with `pdftoppm -r 300` (3508×2480). Panels were cut to their bezels with the round-1 checker's own cut script (dark-rect components, same rects on every page).
  - **Unchanged panels:** I compared each cut panel pixel for pixel with the round-1 checker's 300 dpi crops of the round-1 PDF. Those crops were in /tmp/fc3 (written 15:53 EST, before round 1 reported), and the panel sizes were identical.
  - **P7/P8 heads:** counted with the visual_grounding count tool, then checked by eye at 3–6× crops (top fan, bottom fan, lower-left incoming bundle).
  - **One-sidedness:** the length of the mean unit vector from the origin to each head tip, in screen px. The origin is the centroid of the brightest halo pixels.
  - **Clearance:** round-1 method. Mask the cream fill, fill its holes, exclude a 6 px ring for the balloon's own outline and shadow, then take the Euclidean distance to the nearest pixel more than 40 levels from the void. The nearest hit was confirmed by eye.
  - **Text:** read against TRANSCRIPT_LOCKED.md.

## Result: 20 CONFIRMED · 0 OFF · 0 MISSING

**Pixel comparison with round 1:** P1–P6 and P9–P20 are byte-identical in pixel values (max diff 0). P7 and P8 changed (mean diff 35 and 78), so I checked them in full. The other 18 panels keep their round-1 verdicts and reasons, which are repeated below in short form.

| Panel | Beat | Verdict | Reason |
|---|---|---|---|
| P1 | B066 | CONFIRMED | Pixel-identical to round 1 (max diff 0). Round 1: text exact, 13 heads all fully visible, resultant 0.24, numbers 284/135 and 48/75, clearance 28.6 px, bezel 21. |
| P2 | B066 | CONFIRMED | Pixel-identical. Round 1: 13 heads fully visible, clearance 14.8 px, bezel 10. |
| P3 | B067 | CONFIRMED | Pixel-identical. Round 1: 2 balloons exact, 13 heads, "both: 48 sq m, 75 yr", clearance 14.3 and 13.0 px. |
| P4 | B067 | CONFIRMED | Pixel-identical. Round 1: text exact, 13 heads, clearance 12.0 px. |
| P5 | B068 | CONFIRMED | Pixel-identical. Round 1: 13 home heads plus the allowed material arrow, clearance 18.0 px. |
| P6 | B068 | CONFIRMED | Pixel-identical. Round 1: 13 heads, all-round 3D, clearance 24.0 px, bezel 57. |
| P7 | B068.1 | CONFIRMED | **Text:** "Now the cabin and the cottage pull apart." exact, 1 balloon. **Heads:** 13, all fully visible (tool 13; eye-check at 3–6× shows every cone separate, none on another shaft): 4 cream upper-left, 5 pink right, 4 cyan down. The white split marker is gone, so nothing extra is counted. **Opens all round:** resultant 0.160 (≤ 0.25 passes; round 1 measured 0.42). 6/13 heads left of the origin, 8/13 above it. The largest gap is 84°, in the lower-left where the incoming house bundle sits, the same as P1's 82°. **3D look:** lit, shaded tubes with highlights and shaded cones, plus a soft origin halo. **Props:** the timber cabin sits at the top by the cream group and the stone cottage at the bottom by the cyan group, at opposite ends. The labels "timber cabin" and "stone cottage" are uncovered. **Clearance:** 32.0 px to the nearest cream head, bezel 10. |
| P8 | B068.1 | CONFIRMED | **Text:** "And homes built from the same material start to point together." exact, 1 balloon. **Heads:** 13, all fully visible (tool 13, eye-checked); same geometry as P7. **Opens all round:** resultant 0.157, 6/13 left, max gap 84°. **Materials grouped:** cream (wood) all upper-left, pink (brick) all right, cyan (stone) all down. There is no interleaving, which fixes the round-1 brick/stone mix. **Labels:** "wood", "brick" and "stone" sit by their groups and are uncovered. The badge at the top left clears the balloon. **Clearance:** 13.0 px to the "wood" label (eye-confirmed), bezel 10. |
| P9 | B071 | CONFIRMED | Pixel-identical. Round 1: text exact, clearance 30.1 px. |
| P10 | B076 | CONFIRMED | Pixel-identical. Round 1: text exact, clearance 11.0 px. |
| P11 | B076 | CONFIRMED | Pixel-identical. Round 1: text exact, clearance 26.9 px. |
| P12 | B073 | CONFIRMED | Pixel-identical. Round 1: 2 balloons exact, clearance 9.0 and 29.6 px. |
| P13 | B073 | CONFIRMED | Pixel-identical. Round 1: text exact, clearance 15.0 px. |
| P14 | B075.1 | CONFIRMED | Pixel-identical. Round 1: text exact, clearance 11.4 px. |
| P15 | B072 | CONFIRMED | Pixel-identical. Round 1: text exact, clearance 9.0 px. |
| P16 | B078 | CONFIRMED | Pixel-identical. Round 1: 13 labelled directions, clearance 20.0 px. |
| P17 | B081 | CONFIRMED | Pixel-identical. Round 1: 2 balloons exact, 13 heads, clearance 61.0 and 11.0 px. |
| P18 | B081 | CONFIRMED | Pixel-identical. Round 1: 2 balloons exact, clearance 20.0 and 10.0 px. |
| P19 | B082 | CONFIRMED | Pixel-identical. Round 1: 2 balloons exact, clearance 18.2 and 10.0 px. |
| P20 | B079 | CONFIRMED | Pixel-identical. Round 1: 2 balloons exact, 13 heads plus the allowed faint arrows, clearance 11.0 and 12.0 px. |

## Checks across all panels
- **Balloons:** every panel has 2 or fewer. The minimum clearance on the re-rendered panels is 13.0 px (P8, to "wood"). The minimum over all 20 panels is still 9.0 px from the cream fill (P12 and P15, unchanged, about 6–7 px from the outer outline). Every balloon is at least 10 px from the bezel.
- **Reading order and duplicates:** P7 and P8 share their arrow geometry but differ in balloon, props and labels. This is the same pattern as P1–P5, which was accepted, so they are not duplicates. Page order is unchanged.
- **Lettering:** "th" and "n" render normally in both new balloons.

## Risks
- **Incoming house bundle, P7/P8:** the multi-coloured bundle in the lower-left ends in blunt stubs mid-void, about 160 px from the origin. In P1–P6 it runs off the frame edge. It reads as cut-off shafts rather than a bundle arriving from the house tip. No head is involved and no rule names it, but Hadi may see it as a glitch. Suggest extending it to the frame edge, as in P6.
- **Bend and depth, P7/P8:** the bend near the origin is weaker than in P6. Cream and pink leave almost straight and only cyan curves, and all 13 shafts are of similar screen length with little foreshortening. The space passes 8b numerically (0.16), but it is the flattest-looking house local space in the unit. Watch rule 2 ("bend near the local origin into 3D directions") if Hadi reviews it closely.
- **Grouping in P7:** materials are already grouped in P7, while its narration only says the cabin and cottage pull apart. That is acceptable as a two-panel beat, but the "start to point together" motion is not shown as a change between P7 and P8.
- **Unchanged tight spots:** P12/P15 at 9.0 px from the fill. P10/P14/P15 wood and brick step heads overlap at the house tip, as noted in round 1.
