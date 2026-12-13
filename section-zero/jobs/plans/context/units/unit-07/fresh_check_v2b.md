# Unit 7 storyboard v2 — independent fresh panel check (v2b)

- Checker: fresh independent subagent (did not build the PDF), 2026-12-13 13:10 UTC
- PDF: out/u07_v2.pdf, sha256 18a52a823ebfec74a22b15b929d57ab066273ede7d6a148e5799e7c9f94f1ba3 (verified), 16 pages, panels P1–P20 on pages 2–5
- Method: pdftoppm -r 300 (3508×2480 page px); each panel cropped and zoomed 2–4×; arrowheads counted by eye on zoomed crops, cross-checked with the visual_grounding count tool; balloon clearance measured by script (/tmp/u7b/clear.py): cream balloon fill mask (hole-filled, 4 px dilation for its own outline) → Euclidean distance to the nearest non-background pixel (max channel >70: arrows, glow, labels, props), panel badge excluded; edge = distance to panel bezel. Balloon text compared word for word with TRANSCRIPT_LOCKED.md.
- Rules: FRESH_BRIEF_v2.md rules 1–9 + parent task checks.

## Result: 11 CONFIRMED · 9 OFF · 0 MISSING

| Panel | Beat | Verdict | Reason |
|---|---|---|---|
| P1 | B066 | **OFF** | Only 12 visible arrowheads: the 13th shaft runs up into the stone manor and its head is hidden under the manor prop (rule 1). Text exact ("At the tip of the house arrow, we have a local map again."); 1 balloon; clearance 27 px, edge 21 px; cabin 48 sq m, 75 yr, manor 284 sq m, 135 yr; 3D bending bundle, dark void, origin halo OK. |
| P2 | B066 | **OFF** | Same as P1: 12 visible heads, the manor arrow's head is covered by the stone manor prop. Text exact ("Just like the boats, homes spread out by floor area and age."); 1 balloon; clearance 27 px, edge 10 px; numbers OK. |
| P3 | B067 | CONFIRMED | 13 heads (cabin + cottage = two separate white heads); text exact across 2 balloons, read top first; clearance 14 / 20 px, edge 10 px; "both: 48 sq m, 75 yr" printed once. |
| P4 | B067 | CONFIRMED | 13 heads; "What would tell them apart?" exact; 1 balloon; clearance 11 px, edge 10 px; "both: 48 sq m, 75 yr". |
| P5 | B068 | CONFIRMED | 13 cream heads + pale "material" arrow (excluded); "Give each home a third number: what it's built from." exact; clearance 11 px, edge 10 px. |
| P6 | B068 | CONFIRMED | 13 heads (wood/brick/stone colours); "Wood, brick, or stone changes its price and how long it lasts." exact; clearance 70 px, edge 21 px; legend labels printed once. |
| P7 | B068.1 | **OFF** | 13th head not clearly distinguishable: one pink (brick) head sits behind the cream cabin arrow's head; at 300 dpi only one barb (~half the cone) shows; the count tool finds 12. White split marker excluded. Text exact ("Now the cabin and the cottage pull apart."); clearance 19 px, edge 10 px. |
| P8 | B068.1 | CONFIRMED | 13 heads (count tool 13, eye 13); "And homes built from the same material start to point together." exact; clearance 25 px, edge 10 px; wood/brick/stone printed once each. |
| P9 | B071 | CONFIRMED | B071 text exact; 1 balloon; clearance 10 px, edge 10 px; house bundle converging, shared-origin halo. |
| P10 | B076 | CONFIRMED | "But the differences we saw up close don't vanish." exact; clearance 11 px (to the "brick" label), edge 10 px. |
| P11 | B076 | CONFIRMED | "Each material leaves a small step of its own: a direction for wood, for brick, for stone." exact; clearance 27 px; tip steps have no labels, origin copies labelled once each. |
| P12 | B073 | CONFIRMED | "The boat map left steps too." + "The houseboat's step pointed toward house." exact; 2 balloons; clearance 9 / 28 px, edge 10 px. Note: the two balloons overlap vertically by about 9 px (right one higher), so left-to-right reading order is a little ambiguous; top-first reading is correct. |
| P13 | B073 | CONFIRMED | "The cutter's points toward patrol, and the others toward sport and transport." exact; clearance 15 px, edge 10 px. |
| P14 | B075.1 | **OFF** | The transport step arrow's head lands on the "boatness" label (its tip covers the final "s") (rule 9). "sport" and "transport" sit about 5 px above the bottom bezel. This is the only panel with no "14 · B075.1 …" badge. Text exact; clearance 9 px, edge 10 px. |
| P15 | B072 | CONFIRMED | "From here, boats and houses trace back to one origin." exact; clearance 10 px, edge 10 px. Note: "sport" sits about 5 px from "boatness", tight but they don't overlap. |
| P16 | B078 | **OFF** | 13 labels present, but the speed direction can't be told apart: its short white arrow's head is hidden behind the age (cyan) shaft, with only a white sliver showing, and the age shaft runs through the "speed" label. The floor-area head also overlaps the "a" of "area" (rules 1 and 9). Text exact; clearance 20 px, edge 21 px. |
| P17 | B081 | **OFF** | Same speed defect as P16 (head hidden behind the age shaft, age shaft crosses the "speed" label), and the floor-area head touches "area". Text exact across 2 balloons ("Now the directions regroup." / "Wood and stone come from nature."); clearance 61 / 9 px, edge 10 px. |
| P18 | B081 | **OFF** | Same speed and floor-area label collisions. Text exact ("Boats, houses, and bricks are things people make." / "Size, age, and speed are how we describe them."); clearance 20 / 11 px, edge 10 px. |
| P19 | B082 | **OFF** | Same speed and floor-area label collisions. Text exact ("Patrol, sport, and transport gather too." / "They're things people do."); clearance 18 / 10 px, edge 10–11 px. |
| P20 | B079 | **OFF** | Same speed and floor-area label collisions (the faint "room for many more" arrows are allowed). Text exact ("Together, these directions make our concept space." / "And there's room for many more."); clearance 13 / 12 px, edge 10 / 21 px. |

## Cross-panel notes
- Balloon text: all 13 beats exact, word for word, in locked order (B066, B067, B068, B068.1, B071, B076, B073, B075.1, B072, B078, B081, B082, B079). No balloon text is missing.
- Balloons: every panel has 2 or fewer. Minimum clearance anywhere is 9 px (P12, P14, P17), so all pass ≥6 px. Minimum distance to the bezel is 10 px.
- Numbers: cabin and cottage read 48 sq m / 75 yr everywhere they're printed; manor reads 284 sq m / 135 yr. No contradictions.
- Page order: the lead panel on each page comes earliest in story order. No duplicate panels.
- Lettering: one consistent handwritten face, with no italic or fallback glyphs ("th" and "n" checked at 4× zoom).
- Style: dark void, glowing coloured arrows, origin halo; local bundles bend near the origin, with no axis lines, planes or haze. Arrow surfaces are flat emissive colour (sampled heads read a uniform ≈253,233,175, with no cone shading). This matches Hadi's ✓ example, so it isn't counted OFF, but the arrows are not shaded cones.
- Fix list: (1) P1/P2: move the stone manor off the 13th arrow's head, or put the manor at the head's tip without covering it. (2) P7: separate the brick head from the cabin head. (3) P14: move "boatness" clear of the transport step; restore the badge; lift the bottom labels. (4) P16–P20: re-aim or lengthen the speed arrow so its head shows clear of the age shaft; move the "speed" label off the age shaft; offset "floor area" from its head.
