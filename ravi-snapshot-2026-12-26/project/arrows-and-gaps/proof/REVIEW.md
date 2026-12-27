# Arrow-standard proof review (review worker, Dec 23, 2026, ~14:58 EST)

Read-only. Checked against Hadi's words (Dec 23, 14:26) and the Arrows section of section_zero_standards. Looked at every proof at full size, zoom and phone width (390–400 px), and measured b1 from the full frame.

**Overall: FLAG.** The standard works. Heads are about twice as big and read as direction on a phone in a, b2, b3 and c, tips stay on their points, colours are unchanged, and the Unit 5 arcs have no seams. One real problem (b1, the arrow pointing away) and three small ones need fixing before rollout.

| Proof | Verdict | Evidence |
|---|---|---|
| a · Unit 3 tray map, f2700 | PASS, 1 flag | Cones about 2× (~37×28 px, per the numbers file). They read as direction at phone size. Tips now land on the ring dots (before, they stopped short). Colours are the same: honey-brown and teal. **Flag:** the houseboat and speedboat heads (bottom centre) touch and merge into one blob on a phone. The kayak and canoe heads nearly touch. |
| b1 · Unit 5 toward/away, f1290 | **FAIL on the away arrow**, pass otherwise | The toward arrow (mint, bottom) is right. Its shaft thickens toward the lens and it ends in a clear cone with a ~20 px base: visible, not exaggerated. The fan of rays is about 2×, reads clearly, and its tips stay on the dots. **The away arrow (tan, top) still ends in a ~10–12 px rounded lump, almost the same as before.** Seen end-on from behind, the cone shows only its base disc. On a phone it looks like the round data dots on the other arrows, so it reads as a pin, not a direction. The only cue left is that the shaft is slightly thicker at its near (lower-left) end, which is too subtle. |
| b2 · Unit 6 fleet rays, f1410 | PASS, 1 flag | Heads 2×, and the cone bases show as ellipses, so they read as 3D. Clear on a phone. **Flag:** the yellow arrow points almost at the lens. Its head is a round glowing bulb, and the glow washes out the cone shading. The shaft still gives direction, so this is minor. |
| b3 · Unit 6 house rays, f2190 | PASS, 1 flag | Far heads are now clearly visible. The centre yellow ray is thicker (it's nearer), which is the correct cue. **Flag:** that same yellow head reads as a light bulb (same glow issue as b2). The bigger heads now partly cover two house icons (the pink and teal on the right). The tips still sit on their dots, so check that's acceptable in motion. |
| c · Unit 5 bend arcs, f1800 | PASS, 1 flag | Arcs, shafts and heads share one factor, with no visible seams or steps. Heads are 2× and tips are on their dots. No head is over half its arrow. **Flag:** the two short rays at the right of the fork (blue and green) and the cyan/green pair at the bottom left overlap into clusters on a phone. |

Checks that pass in every proof: no colour or alpha change, shading makes cones read as cones (not flat triangles) except where the glow drowns them, the ½-arrow ceiling holds, and no head is a balloon.

## b1 away arrow: does it read as a direction? No.

**Minimum fix:** add one on-screen rule to kit/arrows.py and keep everything else (world thickness, tip fixed, colours):

1. **Visible-length floor for the head.** When a head's projected length on screen is under about 1.0× its projected base width (the arrow is pointing almost straight at or away from the lens), lengthen the cone in world space, growing backwards from the fixed tip, until it shows at least about 1.0× base and at least about 14 px long. Keep the ½-arrow ceiling. That brings the point back into silhouette without changing its thickness, so "thinner going away" still holds.
2. **Shade the back of the cone darker than its side** (the base disc about 25–35% darker, no new colour). From behind, it then reads as the bottom of a cone, not a dot.

Re-proof with b1 only, one frame. If it is still a disc after (1) and (2), the honest answer is that a pure end-on arrow can't show direction. Then the fix is in that scene's layout: turn the arrow or the camera a few degrees. That's a per-scene call, not a kit rule.

## Small fixes to fold into rollout (no extra proof needed)
- **Overlapping heads** (a: houseboat/speedboat; c: the right-hand and bottom pairs): where two heads would overlap on screen, pull the smaller one back below the 30 px base cap, so the heads touch at most and don't merge.
- **Glow on toward-camera heads** (b2, b3 yellow): cap the bloom/emission on the head so the cone shading survives. Colour stays the same.
- Recheck in motion that the bigger b3 heads covering house icons don't hide a house while it's being talked about.

Bottom line: show Hadi a, b2, b3 and c as they are. Fix b1 (visible-length floor + darker back) and re-render that one frame before the package goes out.

## b1 v2 re-review (review worker, Dec 23, 2026, about 15:10 EST)

Read-only. Looked at the new b1 full, -zoom and -phone images, the old b1-v1 images, the enlarged phone crop `work/raw/phone-away-v1-v2.png`, and the addendum in ARROW-STANDARD-NUMBERS.md.

**Verdict: PASS, with one flag for Hadi's eye.** The away arrow is no longer a dot. b1 can go in the package.

| Check | Result | Evidence |
|---|---|---|
| Away arrow (tan, top) reads as direction at phone size (390 px) | **Pass, marginal** | Phone crop: v1 is a round blob; v2 has a pointed tip aimed up and right along the shaft line, with the darker base behind it. In the -phone image it reads as a small arrowhead, not a pin. It is the smallest head in the frame (~5 px on phone), as expected for an arrow going away. |
| Toward arrow (mint, bottom) still right | Pass | Zoom: the shaft thickens toward the lens and ends in a clear, shaded cone. It is larger than the fan heads but in proportion to its nearer distance; not exaggerated. |
| Tip unchanged | Pass | Both tips sit at the same screen points in BEFORE and AFTER (zoom); the cone grew backwards over the shaft. Addendum and selftest also confirm the tip is fixed. |
| Head ≤ half its arrow | Pass | Away head ~16.5 px on a ~470 px arrow; toward head ~27 px on a ~460 px arrow. Fan heads are well under half. |
| Colours unchanged | Pass | Tan, mint and every fan colour match BEFORE by eye; only shading on the cones differs. |
| Darker back disc, same hue | Pass | Zoom/phone crop: the back of the away cone is a darker tan, not a new colour (30% darker, per code and selftest). |

**Flag:** b1's toward/away pair are demo arrows added to prove the rule; they are not in the delivered Unit 5. The real test of end-on arrows is the rollout renders.

**14 px floor vs 20 px film-wide vs per-scene turn — recommendation: keep 14 px film-wide; handle any truly end-on arrow per scene.**
Reason: at 14 px the away arrow already reads as a direction on a phone. Raising the floor to 20 px would make every away-pointing head as big as near ones, which breaks the "thinner going away" depth cue Hadi asked for and edges toward exaggeration. Where a real scene's arrow still reads weakly, turning that arrow or the camera a few degrees fixes the cause without changing the film-wide rule. Rollout review checks every arrow with facing below −0.6 at phone size.
