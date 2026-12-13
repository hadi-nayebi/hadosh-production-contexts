# Unit 7 storyboard v3: independent fresh panel check

- Checker: fresh subagent. I did not build the PDF, did not edit any file except this one, and read no fresh_check_v2*.md verdicts (v2d for format only).
- Time: 2026-12-13 ~16:15 EST
- PDF: out/u07_v3.pdf, sha256 a50df1bbe025e407b528e28dba21535b736f4bfb0ecda11b9adc72025bf5deb3 (verified, matches expected), 16 pages, A4 landscape.
- Method: pages 2–5 rendered with `pdftoppm -r 300` (3508×2480 px). Each panel was cut to its exact bezel by finding the dark-rect components. The layout is the same on every page: lead 2180×1227, right top and right middle 1068×601, bottom left and bottom middle 1082/1083×609. Heads were counted with the visual_grounding count tool on P1–P8 and P16, P17 and P20, then every cluster was checked by eye at 2–8× crops. I also checked how far each local space opens all round (rule 8b) from the head angles around the origin: heads left of the origin, the largest angular gap, and the mean-resultant length, where 0 is even all round and 1 is one-sided. Balloon clearance was measured by script. I masked the cream balloon fill and filled its holes. I excluded a 6 px ring for the balloon's own outline and shadow. Then I took the Euclidean distance from the fill edge to the nearest picture pixel more than 40 levels from the void (17,24,32): arrows, glow, labels, props and badges. I also took the distance to the bezel. Every nearest hit at 9–12 px was inspected by eye and is a real label or head, not shadow. The balloon's dark outline is about 2–3 px wide, so the gap from the outline's outer edge is about 3 px less than the numbers given. Text was read against TRANSCRIPT_LOCKED.md.
- Reading order: P1…P20 = B066 B066 B067 B067 B068 | B068 B068.1 B068.1 B071 B076 | B076 B073 B073 B075.1 B072 | B078 B081 B081 B082 B079. This is the locked beat order, and no lead panel comes later in the story than the panels after it.

## Result: 18 CONFIRMED · 2 OFF · 0 MISSING

Clearance = the smallest gap between the cream balloon fill and picture content, then the gap to the bezel, in 300 dpi page px.

| Panel | Beat | Verdict | Reason |
|---|---|---|---|
| P1 | B066 | CONFIRMED | Text exact, 1 balloon. 13 heads from one origin, all fully visible and separate at 2–4×, none on another shaft. Opens all round: 6/13 heads left of the origin, resultant 0.24, max gap 82° (where the incoming house shaft sits). The tubes are lit and shaded and the cones are shaded. Bending near the origin. Manor 284 sq m, 135 yr; cabin 48 sq m, 75 yr. Clearance 28.6 px, bezel 21. |
| P2 | B066 | CONFIRMED | Text exact, 1 balloon. 13 heads, all fully visible; same geometry as P1. Numbers correct. Axis note "floor area: how far it leans / age: which way round" is a caption, not an axis line. Clearance 14.8 px, bezel 10. |
| P3 | B067 | CONFIRMED | 2 balloons ("A timber cabin and a stone cottage land close together." / "Same size, same age."), both exact. 13 heads, all fully visible. "both: 48 sq m, 75 yr". Clearance 14.3 and 13.0 px (the right-pointing head next to the "Same size" balloon), bezel 10. |
| P4 | B067 | CONFIRMED | "What would tell them apart?" exact, 1 balloon. 13 heads, all fully visible; the top head is complete inside the bezel. "both: 48 sq m, 75 yr", "?" marker. Clearance 12.0 px, bezel 10. |
| P5 | B068 | CONFIRMED | "Give each home a third number: what it's built from." exact, 1 balloon. 13 home heads plus the allowed pale "material" arrow (the tool counted 14 including it). The material arrow does not cover any home head. Clearance 18.0 px, bezel 10. |
| P6 | B068 | CONFIRMED | "Wood, brick, or stone changes its price and how long it lasts." exact, 1 balloon. 13 coloured heads (wood/brick/stone), all fully visible, opening all round as in P1; lit, shaded tubes. The key sits clear of the arrows. Clearance 24.0 px, bezel 57. |
| P7 | B068.1 | **OFF** | Rule 8b: the local space opens mostly to one side, like a wide fan. 11 of 13 heads point right, up or down from the origin, and only 2 are left of it (one upper-left, one lower-left). Resultant 0.42, against 0.24 for P1–P6. The upper-left and left quadrants are nearly empty. Everything else passes: "Now the cabin and the cottage pull apart." exact, 1 balloon; 13 heads, all fully visible, plus the allowed white split marker; clearance 24.0 px, bezel 10. The tubes are thinner and less shaded than P1–P6, but shading is visible. |
| P8 | B068.1 | **OFF** | Rule 8b: same one-sided fan as P7, with the same geometry. 2/13 heads left of the origin, resultant 0.42. Secondary point: the pink (brick) and cyan (stone) arrows still interleave in the lower-right group, so "homes built from the same material start to point together" reads only for wood. Otherwise: text exact, 1 balloon; 13 heads, all fully visible; labels clear; clearance 15.5 px, bezel 10. |
| P9 | B071 | CONFIRMED | Full B071 line exact, 1 balloon. The house bundle converges and the shared origin has a halo. Clearance 30.1 px, bezel 10. |
| P10 | B076 | CONFIRMED | "But the differences we saw up close don't vanish." exact, 1 balloon. Small wood/brick/stone steps at the house tip. Clearance 11.0 px (to the "brick" label), bezel 10. |
| P11 | B076 | CONFIRMED | "Each material leaves a small step of its own: a direction for wood, for brick, for stone." exact, 1 balloon. Steps at the tip and copies at the origin, all heads clear. Clearance 26.9 px, bezel 21. |
| P12 | B073 | CONFIRMED | 2 balloons ("The boat map left steps too." / "The houseboat's step pointed toward house."), exact. "toward house" step drawn. Clearance 9.0 px (to the "brick" label; about 6–7 px from the balloon's outer outline) and 29.6 px, bezel 10. |
| P13 | B073 | CONFIRMED | "The cutter's points toward patrol, and the others toward sport and transport." exact, 1 balloon. Patrol/sport/transport steps with labels off the arrows. Clearance 15.0 px, bezel 10. |
| P14 | B075.1 | CONFIRMED | "So inside one category, smaller directions sort things into kinds." exact, 1 balloon. Clearance 11.4 px, bezel 10. Small-style badge "14 · B075.1". |
| P15 | B072 | CONFIRMED | "From here, boats and houses trace back to one origin." exact, 1 balloon. One origin with halo. Clearance 9.0 px (to "brick"; about 6–7 px from the outline), bezel 10. |
| P16 | B078 | CONFIRMED | "Size, age, and speed join them, each with a direction of its own." exact, 1 balloon. 13 labelled directions, 13 heads all visible, no label on an arrow. Clearance 20.0 px, bezel 21. |
| P17 | B081 | CONFIRMED | 2 balloons ("Now the directions regroup." / "Wood and stone come from nature."), exact. 13 heads (counted 13). Clearance 61.0 and 11.0 px (to the "house" label), bezel 10. |
| P18 | B081 | CONFIRMED | 2 balloons ("Boats, houses, and bricks are things people make." / "Size, age, and speed are how we describe them."), exact. 13 heads. Family labels are off the arrows. Clearance 20.0 and 10.0 px (to "floor area"), bezel 10. |
| P19 | B082 | CONFIRMED | 2 balloons ("Patrol, sport, and transport gather too." / "They're things people do."), exact. 13 heads. Clearance 18.2 and 10.0 px (to "floor area"), bezel 10. |
| P20 | B079 | CONFIRMED | 2 balloons ("Together, these directions make our concept space." / "And there's room for many more."), exact. 13 thick coloured heads (counted 13) plus the allowed faint grey "many more" arrows; every coloured head and label stays readable at 2×. Clearance 11.0 and 12.0 px, bezel 10. |

## Checks across all panels
- Balloons: at most 2 per panel. The minimum balloon-to-content clearance overall is 9.0 px (P12 and P15, to the "brick" label), measured from the cream fill. Every balloon is at least 10 px from the bezel.
- Numbers: cabin 48 sq m / 75 yr (P1, P2); "both: 48 sq m, 75 yr" (P3, P4); manor 284 sq m / 135 yr. No contradiction.
- Heads (8a): every head in P1–P8 is fully visible. The v2 half-hidden cream head over the cabin shaft is gone; P1–P6 have clean, separate heads.
- Style: dark void, glowing shaded tubes with cone heads, soft origin halo. No flat planes, haze or axis lines.
- Lettering: the handwritten balloon font renders "th" and "n" normally. No italic fallback. No labels doubled or covered by a balloon.
- Duplicates: none. P1–P5 share a camera but differ in balloons, props and markers (P4 is also reframed).

## Risks
- P7/P8 (the OFF verdicts): the fix is geometry. Re-aim about 4 of the right-side heads into the empty upper-left and left quadrants, keeping 13 and keeping the cabin/cottage split readable. For P8, also group pink with pink and cyan with cyan so "point together" holds for brick and stone.
- The tightest clearances are 9.0 px from the cream fill in P12 and P15. That is only about 6–7 px from the balloon's outer outline, so any reflow or font change could breach the 6 px rule.
- P10/P14/P15 material-step heads (wood and brick) appear as overlapping pairs of small heads at the house tip. Rule 8a is scoped to local spaces P1–P8, so this was not judged, but under a strict reading they are not fully separate.
- P20 grey "many more" arrows cross the boat shaft and come near the patrol head. Readable now, but busy.
