# Unit 10 storyboard v2: fresh independent panel check

checker = fresh independent subagent (did not build the panels) · 2026-12-13 18:33 EST · what I checked: all 25 panels_v2/p01–p25.jpg (2048×1152), viewed at full size from a fresh temp copy (/tmp/u10chk_1797204493, so no stale image cache), plus 2× PIL crops of every tight balloon gap and every route node (c_p02, c_p03, c_p04, c_p05, c_p06w, c_p07, c_p07w, c_p08w, c_p09, c_p11, c_p12a, c_p12b, c_p13, c_p15, c_p19, c_p20, c_p23, c_p24, c_p25). Each panel was checked against desc_v2.json "moves", the panels_v2.json overlay log (balloon boxes, area, tags, dimension_count drawn 50 / tips_in_frame 50 / missing []), TRANSCRIPT_LOCKED.md, and the v1 failures in fresh_check_v1.md.

Scripted checks:
- **Locked text:** joining each panel's balloon strings matches the TRANSCRIPT_LOCKED.md line exactly on 25/25 panels. Silent beats B087, B091.5 and B094.2 have no balloon.
- **Balloon limits:** no panel has more than 2 balloons. The largest balloon area is 0.150 (P23), within the 20% limit.
- **Duplicates:** md5 finds no duplicate images.
- **Reading order:** correct on every 2-balloon panel. The first sentence is always top or left, and the P4 v1 reversal is fixed.

Rules applied: lit 3D tubes and cones, no 2D fans or flat discs, halos as core sphere plus thin ring tube, a smooth tangent route at family origins, P21 as a 3D ball, tags beside their targets with leaders, three tagged ness arrows in P12, 50 directions in P22, balloons ≥6 px clear and in reading order, each image once, and the picture matching its line and description.

| Panel | Beat | Verdict | Notes |
|---|---|---|---|
| P1 | B087 | CONFIRMED | 13 lit tube arrows with shaded cones from one glowing origin: green 3, gold 3, blue 3, pink 3, plus a thicker white boatness. No sphere build. Silent, no balloon. The wood, size, sport, houseness and boatness tags each sit at a tip with a leader. Note: one pink arrow leaves the frame at the bottom (~x995,y1152), so its head is not visible. |
| P2 | B087.1 | CONFIRMED | Close on boatness, which fills the frame. 1 balloon with exact text. The pink arrowhead glow at ~x905,y1140 clears the balloon by ~15 px (c_p02). The boatness tag hangs from the cone tip with a leader. |
| P3 | B087.2 | CONFIRMED | Boatness alone in bright white from a new side, gold siblings behind it. 2 balloons in order (top-left, then mid-right). The white shaft clears balloon 2 by ~40 px (c_p03). The tag sits at the cone tip. |
| P4 | B087.3 | CONFIRMED | v1 order fault fixed: "But a text calculator…" is the top balloon and "Boat, plus ness." sits below it. The 3D addition reads: gold boat arrow, teal ness cone at its tip, white boatness to the end of ness. The green arrowheads clear balloon 1 by ~20 px (c_p04). Boat, ness and boatness tags have leaders to their arrows. |
| P5 | B087.4 | CONFIRMED | Two glowing shaded token cubes (boat gold, ness teal-rim) with a plus between them, concept arrows faint behind. 2 balloons in order, both clear (the pink arrows clear the "ness" tag and balloon 2 by >30 px; c_p05). Notes: the boat and ness tags sit directly under their cubes but have no leader lines; the ness cube still washes near-white. |
| P6 | B090 | OFF | Rule 10: desc says the camera "drops low beside the boat direction, looking along it toward home… other families are far away". Instead, the frame is a wide broadside view. The boat line runs flat left to right across ~830 px (x510→1340, y590→530) with no foreshortening, and all the neighbouring families crowd around the center at x0–1230. Also visible: a tube-radius step (a collar) on the boat line at ~x1000,y578 (c_p06w). What works: the teal ness arrow stands at the boat tip, the tags have leaders, and the balloons are clear. |
| P7 | B090.1 | OFF | The halo is now real 3D (glowing core sphere plus a thin lit ring tube, no flat disc), and the boat tag has a leader to the line. But rule 3 fails: the route leaving the core (~x1020,y575) tapers like a funnel from ~70 px to a ~15 px neck at ~x1230,y645, then restarts as a ~35 px tube with a ~12° kink (c_p07, c_p07w). It reads as a broken joint, not a smooth tangent curve. |
| P8 | B091 | CONFIRMED | Real halo: core sphere plus a thin ring tube seen edge-on (c_p08w). The boat line curves smoothly into the origin. Siblings spread up, upper-left, upper-right, down-right and left around the origin, not one wedge. The "inventions" tag sits left of the sphere with a short leader. The "boat" tag sits below the line with a leader and no longer covers the cone. Balloon clear. |
| P9 | B091.1 | CONFIRMED | Ring-tube halo, no disc. The house line bends smoothly out of the origin and carries its teal houseness arrow. The house, houseness and boatness tags are each beside their tip with a leader. 2 balloons in order. The boat shaft clears balloon 2 by ~25 px (c_p09). |
| P10 | B091.2 | CONFIRMED | The combined teal ness arrow at the bent origin is tagged "ness" with a leader. The boatness and houseness tags sit at their own visible teal arrows (the v1 floating tag is fixed). The two white lines leave the origin as siblings; this is not a route corner. 2 balloons in order, clear of the gold arrowhead (~50 px) and the boatness cone (~40 px). |
| P11 | B091.3 | CONFIRMED | Halo 2 is a ring tube plus core, no disc. The route passes through the ideas origin almost straight (no V). The "ideas" tag hangs just below the core on a short leader, off the route. The balloon clears the gold shafts by ~25 px (c_p11). |
| P12 | B091.4 | CONFIRMED | Ring-tube halo, no disc. All three small teal ness arrows are drawn, one at each white tip (new, useful, clever), each tagged beside it with a leader. 2 balloons in order. The clever line clears balloon 1 by ~30 px (c_p12a). The gold shafts clear balloon 2 by ~25 px (c_p12b). |
| P13 | B091.5 | OFF | Silent; the bigger ness arrow at the ideas origin and the arriving ness arrows read well. Rule 3 fails at the inventions origin (~x1530,y450): the white route changes from ~33° (from the ideas origin at ~x860,y880) to ~14° (toward ~x2000,y330) at a hard creased joint. The deflection is ~18° with no fillet and no sphere covering it (c_p13), so it is not a tangent curve. |
| P14 | B094 | CONFIRMED | Low skyscraper view looking up at tall lit teal tubes with cones. Their convergence is perspective, not a lean error. 2 balloons in order, both clear. The "ness" tag is beside the top cone with a leader. |
| P15 | B094.3 | CONFIRMED | Side view: the ness arrows stand parallel along the ride, and the nodes read smoothly. 2 balloons in order. The gold arrowhead at ~x1690,y705 clears balloon 2 by ~15 px (c_p15). The "ness" tag is next to the arrow with a leader. Note: the top-left teal shaft (~x830,y0–195) is cut by the frame with no head visible. |
| P16 | B094.2 | CONFIRMED | Silent pull-back: the ideas and inventions branch with teal and salmon neighbours. The route bends only ~6° at the nodes, which reads smooth enough. |
| P17 | B088 | CONFIRMED | The whole route is lit white from the center through ideas and inventions to boat, other families dim. The node bends are gentle. The balloon is clear (salmon/teal arrowheads >30 px). The boat tag is above the tip with a leader. |
| P18 | B088.1 | CONFIRMED | Boat direction lit end to end, other families dim. The bends are slight. The balloon is clear. The boat tag is above the tip with a leader. |
| P19 | B088.2 | CONFIRMED | The global origin glows, with small glowing copies along every stem. 2 balloons in order. The purple arrowhead clears balloon 1 by ~40 px and the pink line clears both balloons by ~45 px (c_p19). The "center" tag has a leader into the origin. |
| P20 | B088.3 | CONFIRMED | Glowing phantom-origin spheres at every family node. The nature, ideas and inventions tags each sit beside their sphere with a leader. The balloon clears the pink line by ~25 px (c_p20) and the gold arrowhead by ~45 px. |
| P21 | B088.4 | OFF | Rules 4 and 10. desc says "seven directions spread apart all around it in a 3D ball". Only 6 directions are readable. The tips at ~(385,210), (605,135), (1190,100), (1500,225), (1520,355) all lie in the upper half-plane between ~22° and ~150°; the sixth goes to (495,915) at ~214°. The 7th is only a stub knob hidden under the origin glow at ~(1045,605). Projected lengths are all similar (~490–720 px) and no arrow points clearly toward or away from the camera, so the group reads as a flat sunburst/spray in the picture plane, not a ball. The ~215°–360° sector (lower right) is empty apart from the incoming stem. The bends near the origin are present and good, and the tag now sits off the origin. |
| P22 | B088.5 | CONFIRMED | Full tree, every direction lit, nine glowing origins, counter reads 50. Hand count per family (salmon ~6, green ~8, purple ~7, blue ~5, teal ~5, ideas ~6, inventions ~7, pink ~6) is ≈50, consistent with the log (drawn 50 / tips in frame 50 / missing none). No tip is cut by the frame. The balloon clears the salmon arrowheads by ~55 px. |
| P23 | B088.6 | CONFIRMED | Boat direction lit through each phantom origin; a dashed straight line runs from the center to the boat tip. 2 balloons in order, both clear. The boat tag is above the tip with a leader. Note: ~14–15° polyline corners at the ideas node (~x1020,y600) and the inventions node (~x1295,y483), mostly covered by the origin spheres (c_p23). A fillet would read smoother. |
| P24 | B088.7 | CONFIRMED | v1 gap fault fixed: the purple arrowhead at ~x955,y693 now clears the balloon by ~45 px (c_p24). The full tree settles, and the teal parallel ness arrows on the gold families are re-highlighted. The "token space" tag is a top-right caption for the whole view (no single target). |
| P25 | B094.1 | CONFIRMED | Hold on the full token-space tree from a new angle. The gold arrowhead at ~x1355,y765 clears the balloon by ~40 px (c_p25). No tags. |

CONFIRMED 21 / OFF 4

## Exact fixes for OFF panels

- **P6 (B090)**: Re-render with the camera low beside the boat line and looking along it toward home. Place the camera ~1–2 units above and slightly to the side of the boat tip, aimed back down the boat direction toward the center, so the line recedes into depth (strong foreshortening) and the center families sit small and far in the distance. Keep the teal ness arrow perpendicular at the boat tip in the foreground with its tags. Remove the radius step at ~x1000,y578 by giving the boat tube one constant radius (or a smooth taper) across the segment joint.
- **P7 (B090.1)**: Fix the route geometry between the inventions core (~x1020,y575) and ~x1230,y645. Use one continuous tube of constant radius (no funnel/neck) that leaves the core tangent to the incoming boat line and joins the next segment with a Hermite/fillet blend, so there is no pinch and no ~12° kink at x1230. Keep the halo (core plus thin ring) as it is.
- **P13 (B091.5)**: Fillet the white route at the inventions origin (~x1530,y450): replace the hard ~18° joint with a tangent-continuous Hermite curve over ~10–15% of each adjacent segment. Or, as in P20, put the glowing phantom-origin sphere at that node so the bend reads as one passing through an origin, but the tube itself must still be tangent-continuous.
- **P21 (B088.4)**: Make all seven directions visible and spread them as a 3D ball. (a) Give the hidden 7th direction (stub at ~x1045,y605) a full visible length, pointing down-right into the empty lower-right sector (tip around x1350–1600, y750–950). (b) Re-aim or orbit the camera ~30–40° so at least two directions show clear depth: one toward the viewer (short projected shaft, large cone face) and one going away behind the origin (small, partly occluded cone). (c) Keep the Hermite bends near the origin and the "inventions" tag position (right of origin, ~x1115–1335,y550–600), checking that the new lower-right arrow stays ≥6 px from the tag. The balloon at left (x0.02–0.31, y0.335–0.634) must stay ≥6 px clear of the lower-left arrow at ~x495,y915.

Non-blocking notes for the next pass (not OFF):
- P5: add short leaders to the boat and ness tags; tone down the white wash on the ness cube.
- P1 and P15: one arrowhead in each is cut by the frame edge.
- P23 (and mildly P16–P18): fillet the polyline corners at the nodes.

## Recheck P6/P21 after camera re-render (fresh worker, 2026-12-13 ~19:05 EST)

| Panel | Beat | Verdict | Notes |
|---|---|---|---|
| P6 | B090 | OFF | Still a broadside view, not low beside/just above the boat line looking along it toward home: the white boat line runs flat and near-horizontal ~830 px from the central origin (~x1020,y575) to the tip (~x1850,y520) with no strong foreshortening or recession into depth, and the neighbouring families (purple upper-left, pink lower-left, green upper-right, teal lower-right, gold vertical) are large, bright and fill/crop at the frame edges rather than sitting far and dim. The boat head at the tip reads as a glowing ball/teardrop, not a cone. What works: no hairpin, the teal ness arrow stands perpendicular at the tip in the foreground, the ness/boat tags sit beside their targets with leaders, and the 2 balloons are in reading order and clear of content. |
| P21 | B088.4 | CONFIRMED | All 7 bright inventions directions are individually readable around the phantom origin (~x1020,y575): left, upper-left, a short small-coned one going away upper-left-of-center, two upper-right, down-right/SE, and a large-coned one down-left toward the viewer — spread into every quadrant with no empty quadrant and clear toward/away depth. The left shaft bends smoothly into the origin. The unrelated brown/gold/green/purple arrows behind are much thinner and dimmer and do not confuse the count of 7. The inventions tag sits left/below the origin, off the origin and bend zone, with a leader; the single transcript balloon at lower-left is clear of all shafts. |

Recheck tally: CONFIRMED 1 / OFF 1 (P21 confirmed, P6 still off)

## Recheck P6 second camera (fresh worker, 2026-12-13 ~19:15 EST)

| Panel | Beat | Verdict | Notes |
|---|---|---|---|
| P6 | B090 | OFF | Camera fix lands: low beside/just above the boat line looking along it toward home, with the boat tip and perpendicular teal ness arrow large in the right foreground, the white line tapering/receding to the distant inventions origin at left, no hairpin, other families thinner/dimmer in the background toward the edges, 2 balloons in reading order clear of content, and ness/boat tags beside their targets with leaders. Still off on one named criterion: the white boat head does not read as a cone — it is a blown-out rounded dome/teardrop (curved upper silhouette, no conical facets or shading, unlike the crisp teal ness cone beside it), so the boat arrowhead shape remains illegible. |

## Recheck P6/P7/P13/P21 round 3 (fresh worker, different from builders, 2026-12-13 ~19:29 EST; P6 cone-profile camera, P7/P13/P21 round-2 renders)

| Panel | Beat | Verdict | Notes |
|---|---|---|---|
| P6 | B090 | CONFIRMED | Low beside/above the boat line looking toward home: large faceted white cone at x1565–1785,y745–925 in the right foreground, shaft receding and thinning to x0,y~450, other families smaller/dimmer at left x0–950, no broadside line or hairpin. Teal ness cone/tube stands perpendicular at the boat tip x1770–1860,y675–920. "ness" tag x1685–1800,y650–705 and "boat" tag x1700–1825,y930–990 sit beside targets with leaders. Two balloons in reading order across y~25–180, clear of content by >6 px. |
| P7 | B090.1 | OFF | Halo passes (core sphere + thin ring, no disc), boat tag leader, balloon clear. Route pinches to ~5 px at the ideas junction x~1345,y~590 between ~18 px and ~15 px segments — funnel/neck joint where leaf tubes cross the white route. |
| P13 | B091.5 | OFF | Silent, ness arrows readable, no fan/disc. White route narrows ~27 px to ~8 px at the inventions node x~1515,y~745 with creased silhouette, no sphere covering the joint. |
| P21 | B088.4 | CONFIRMED | Seven bright inventions directions readable around phantom origin x~1020,y~575, tips ~(400,520), (645,175), (850,335), (1345,130), (1405,225), (1555,845), (880,915) — every quadrant; short small-coned arrow going away, large cone toward viewer; left shaft bends smoothly near origin; inventions tag off origin with leader; balloon clear >6 px. |

Recheck tally: CONFIRMED 2 / OFF 2 (P7/P13 node pinch → phantom-origin sphere at that node, PROMPTS amendment 7)

## Recheck P7/P13 round 4 (fresh worker, different from builders, 2026-12-13 ~19:43 EST; phantom spheres at ideas/inventions nodes)

| Panel | Beat | Verdict | Notes |
|---|---|---|---|
| P7 | B090.1 | CONFIRMED | Halo at ~(1015,575): glowing core sphere with thin lit ring tube, no flat disc. White route passes through core and ideas phantom-origin sphere ~(1405,600) as one continuous tube with smooth tangent, monotonic perspective thinning only — no funnel/neck pinch or kink at core, ideas, or right node ~(1840,635). "boat" tag at ~(700–815,575–625) sits beside line with leader. Single balloon ~(30–880,25–325) clears all content by >>6px. |
| P13 | B091.5 | CONFIRMED | Silent, no balloon. White route is tangent-continuous through ideas sphere ~(850,845) and inventions sphere ~(1495,750), monotonic perspective thinning only — no creased V joint and no pinch at either node. Teal ness arrows at ~(845,225), ~(1195,500), (1495,575) readable lit tubes with cones; real 3D throughout, no 2D fan or flat disc. |

Final tally: 25/25 CONFIRMED (21 round 1 + P6/P21 round 3 + P7/P13 round 4), 0 OFF.
