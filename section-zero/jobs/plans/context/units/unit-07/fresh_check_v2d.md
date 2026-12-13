# Unit 7 storyboard v2 — fresh independent panel check (v2d)

- Checker: fresh subagent (did not build the PDF; did not read fresh_check_v2*.md)
- Time: 2026-12-13 ~09:50 EST
- PDF: out/u07_v2.pdf, sha256 8b5f0d7006dfb6a9c0cb9c8d13fef84781d4a383ae76a82de32e805317911dc1 (verified), 16 pages
- Method: pages 2–5 rendered with `pdftoppm -r 300` (3508×2480 px). Each panel cut to its exact bezel. Balloon clearance measured by script: cream balloon mask, holes filled, 5 px ring for the balloon's own outline, then the distance to the nearest picture pixel (arrow, glow, label, prop, badge) at two thresholds (colour diff from the void >40 and >18), plus the distance to the bezel. Heads counted with visual_grounding count, then each cluster checked by eye at 4–8× zoom. Text read against TRANSCRIPT_LOCKED.md.
- Reading order: lead panel, then right column top and middle, then bottom left and bottom middle. Order is P1…P20 = B066 B066 B067 B067 B068 | B068 B068.1 B068.1 B071 B076 | B076 B073 B073 B075.1 B072 | B078 B081 B081 B082 B079, which is the locked beat order. No page's lead panel comes later in the story than the panels after it.

## Result: 20 CONFIRMED · 0 OFF · 0 MISSING

Clearance values are the smallest gap between a balloon and any picture content or the bezel, in 300 dpi page px.

| Panel | Beat | Verdict | Reason |
|---|---|---|---|
| P1 | B066 | CONFIRMED | Text exact ("At the tip of the house arrow, we have a local map again."), 1 balloon. 13 heads from one origin, bending near it. Smallest gap: 21 px to content, 21 px to bezel. Manor 284 sq m, 135 yr. Timber cabin 48 sq m, 75 yr. Badge "1 · B066". AT LIMIT: the cream head just above the white cabin arrow shows only its upper barb. Its tip sits on the white shaft's top edge, so about 50% is visible. |
| P2 | B066 | CONFIRMED | Text exact ("Just like the boats, homes spread out by floor area and age."), 1 balloon. 13 heads. Gap 13.4 px to content, 10 px to bezel. Numbers correct. Badge present. AT LIMIT: the same cream head is about 50% visible under the white cabin shaft. |
| P3 | B067 | CONFIRMED | 2 balloons ("A timber cabin and a stone cottage land close together." / "Same size, same age."), both exact. 13 heads. The cabin and cottage white heads are two separate, fully visible heads. Gaps 12.6 and 12.6 px, bezel 11 px. "both: 48 sq m, 75 yr". Badge present. AT LIMIT: the cream head above the white cabin arrow is about 50% visible. Measured: tip within about 1 px of the white edge, about 8 px of the barb visible. |
| P4 | B067 | CONFIRMED | "What would tell them apart?" exact, 1 balloon. 13 heads, two separate white heads. Gap 11.2 px, bezel 11 px. "both: 48 sq m, 75 yr". "?" marker. Badge present. AT LIMIT: cream head about 50% visible over the white cabin shaft. |
| P5 | B068 | CONFIRMED | "Give each home a third number: what it's built from." exact, 1 balloon. 13 heads plus the allowed pale "material" arrow. Two separate white heads. Gap 11.0 px, bezel 11 px. No numbers printed. Badge present. AT LIMIT: cream head about 50% visible. |
| P6 | B068 | CONFIRMED | "Wood, brick, or stone changes its price and how long it lasts." exact, 1 balloon. 13 coloured heads, bending at the origin. Gap 69 px at the >40 threshold (the 4 px value at the >18 threshold is the balloon's own shadow at the bezel corner). Bezel 21 px. The wood/brick/stone key sits clear of every arrow. Badge present. AT LIMIT: the upper cyan head over the yellow cabin shaft shows only its upper barb, about 50%. |
| P7 | B068.1 | CONFIRMED | "Now the cabin and the cottage pull apart." exact, 1 balloon. 13 heads, all fully visible, plus the allowed white double-headed split marker. Cabin (cream) and cottage (cyan) heads are far apart. Gap 25 px, bezel 10 px. Badge present. |
| P8 | B068.1 | CONFIRMED | "And homes built from the same material start to point together." exact, 1 balloon. 13 heads. The tool counted 14 by mistake; a hand count at 8× gives 13. The two pink heads in the stone-side cluster overlap, as do the two cyan heads, but each rear head is about 60% or more visible with a dark seam, and the rear cyan tip is visible. Gap 18 px, bezel 11 px. Labels wood/brick/stone are off the arrows. Badge present. |
| P9 | B071 | CONFIRMED | Full B071 line exact, 1 balloon. House bundle converging, origin halo. Gap 9.0 px (8.0 at the >18 threshold), bezel 11 px. "the shared origin" label is clear. Badge present. |
| P10 | B076 | CONFIRMED | "But the differences we saw up close don't vanish." exact, 1 balloon. Small wood/brick/stone steps at the house tip. Gap 11.7 px, bezel 11 px. Badge present. |
| P11 | B076 | CONFIRMED | "Each material leaves a small step of its own: a direction for wood, for brick, for stone." exact, 1 balloon. Steps carried to the origin. Gap 26.9 px (the 4.2 value at >18 is the bezel-corner shadow), bezel 21 px. Badge present. |
| P12 | B073 | CONFIRMED | 2 balloons ("The boat map left steps too." / "The houseboat's step pointed toward house."), exact. Gaps 9.0 px (to the "brick" label) and 28 px, bezel 10 px. "toward house" step drawn. Badge present. |
| P13 | B073 | CONFIRMED | "The cutter's points toward patrol, and the others toward sport and transport." exact, 1 balloon. Gap 14.6 px, bezel 11 px. Patrol/sport/transport steps with labels off the arrows. Badge present. |
| P14 | B075.1 | CONFIRMED | "So inside one category, smaller directions sort things into kinds." exact, 1 balloon. Gap 11.7 px, bezel 11 px. Badge "14 · B075.1" (small style). |
| P15 | B072 | CONFIRMED | "From here, boats and houses trace back to one origin." exact, 1 balloon. Gap 9.0 px, bezel 11 px. One origin with halo. Badge present. |
| P16 | B078 | CONFIRMED | "Size, age, and speed join them, each with a direction of its own." exact, 1 balloon. 13 labelled heads, all fully visible, no label on any arrow. Gap 20 px, bezel 21 px. Badge at top right, 86 px from content. |
| P17 | B081 | CONFIRMED | 2 balloons ("Now the directions regroup." / "Wood and stone come from nature."), exact. 13 visible heads, labels clear. Gaps 60 px and 9.0 px (7.1 at >18, to the "house" label), bezel 10 px. Badge "17 · B081". |
| P18 | B081 | CONFIRMED | 2 balloons ("Boats, houses, and bricks are things people make." / "Size, age, and speed are how we describe them."), exact. 13 heads. Gaps 20 and 10 px, bezel 11 px. Family labels sit off the arrows. Badge present. |
| P19 | B082 | CONFIRMED | 2 balloons ("Patrol, sport, and transport gather too." / "They're things people do."), exact. 13 heads. Gaps 18 and 10 px, bezel 10 px. The "things people do" label is about 7 px above the "transport" label and about 25 px from the transport head: tight, but not on it. Badge present. |
| P20 | B079 | CONFIRMED | 2 balloons ("Together, these directions make our concept space." / "And there's room for many more."), exact. 13 coloured heads, all visible. At 5× zoom, home, patrol, sport, brick, floor area, stone and wood are clear of the faint grey "many more" arrows. The grey arrow nearest "home" is about 8 px away. Gaps 10 and 11 px, bezel 11 px. Badge present. |

## Checks across all panels
- Balloons: at most 2 in every panel. The smallest balloon-to-content gap anywhere is 7.1 px (P17, >18 threshold); every other gap is at least 8 px. Every balloon is at least 10 px from the bezel.
- Numbers: the timber cabin is 48 sq m / 75 yr everywhere it is printed (P1, P2). Cabin and cottage read "both: 48 sq m, 75 yr" (P3, P4). Stone manor is 284 sq m / 135 yr. No contradiction.
- Style: every panel has a dark void, glowing coloured arrows and a soft origin halo. No flat planes, shaded areas or axis lines. Local spaces P1–P8 bend near the origin. Cone heads foreshorten into diamonds and vary in size, so the arrows read as 3D geometry.
- Lettering: the handwritten balloon font renders "th" and "n" normally. No italic fallback, no label printed twice, no covered labels. No duplicate panels: P1/P2 and P3/P4 share a camera but differ in balloons and markers (P2 axis note, P4 "?").

## Risks the next build should fix (not counted as OFF)
1. P1–P6: one head in the cabin/cottage stack is half covered by the bright shaft beside it. It is the cream head over the white cabin arrow in P1–P5, and the cyan head over the yellow shaft in P6. Its tip sits on the shaft edge, so only one barb shows (about 50% visible). That is exactly the "about half" threshold. A stricter reading would make P1–P6 OFF. Nudging that head about 6–8 px away from the shaft would clear it.
2. All arrows are lit by emission only, with no shading. The 3D read comes only from the cone heads, perspective thickness and bending. P17–P19 are small, so their arrows read thinner and flatter than in P16.
3. P19: "things people do" is crowded about 7 px above "transport".
