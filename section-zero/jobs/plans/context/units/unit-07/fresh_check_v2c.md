# Unit 7 storyboard v2: independent fresh panel check (v2c)

- Checker: fresh independent subagent (did not build the PDF; did not read fresh_check_v2.md / fresh_check_v2b.md)
- Time: 2026-12-13 ~14:05 UTC (09:05 EST)
- PDF: out/u07_v2.pdf, sha256 f4b5111791a5ad25e4e3f5e3ba9f7f711ff9a74cab99bf3d2b35c94f89e2e484 (verified), 16 pages, panels on pages 2–5
- Method: pdftoppm -r 300 (page 3508×2480 px); each panel cropped from the page (big panel 2180×1227 px, small ~1070×605 px) and inspected at 2–6× zoom; arrowheads counted by eye on zoomed crops; balloon clearance measured by script: balloon fill mask (cream pixels, holes filled) dilated 3 px to swallow its own anti-aliased rim, then distance to the nearest outside pixel brighter than max-channel 110 (arrow core / label / prop) and >60 (glow). All values in 300-dpi page px. Text compared word by word to TRANSCRIPT_LOCKED.md.
- Layout note: pages are 1 big lead panel + 4 small panels (not 2x2 as the brief says), and the PDF has 16 pages, not 15. Not scored as a defect.

## Result: 18 CONFIRMED · 2 OFF · 0 MISSING

| Panel | Beat | Verdict | Reason |
|---|---|---|---|
| P1 | B066 | CONFIRMED | "At the tip of the house arrow, we have a local map again." exact; 1 balloon; min clearance 22 px (core), bezel 21 px. 13 heads from one origin, bundle bends at origin, cone heads seen end-on (3D). Small tan head beside cabin arrow is half under the white shaft but tip + barb clearly visible. Manor 284 sq m, 135 yr; cabin 48 sq m, 75 yr. |
| P2 | B066 | CONFIRMED | "Just like the boats, homes spread out by floor area and age." exact; 1 balloon; min 15 px; 13 heads; manor 284/135, cabin 48/75. |
| P3 | B067 | CONFIRMED | "A timber cabin and a stone cottage land close together." + "Same size, same age." exact; 2 balloons; min 15 / 20 px; 13 heads, cabin and cottage two separate white heads; "both: 48 sq m, 75 yr" printed once. Note: tan head next to cabin head is ~half covered by the cabin shaft and pale in its glow (visible wedge ~20×15 px) — still distinguishable. |
| P4 | B067 | CONFIRMED | "What would tell them apart?" exact; 1 balloon; min 12 px; 13 heads (same half-covered tan head note as P3); "?" prop clear; both 48 sq m, 75 yr. |
| P5 | B068 | CONFIRMED | "Give each home a third number: what it's built from." exact; 1 balloon; min 12 px; 13 home heads + pale "material" arrow (allowed); same tan-head note. |
| P6 | B068 | CONFIRMED | "Wood, brick, or stone changes its price and how long it lasts." exact; 1 balloon; min 70 px; 13 heads (blue/yellow/pink, all distinct); wood/brick/stone legend clear. |
| P7 | B068.1 | CONFIRMED | "Now the cabin and the cottage pull apart." exact; 1 balloon; min 26 px; 13 heads (6 upper incl. cabin, 7 lower incl. cottage) + white split marker (allowed); the two close tan heads are distinct. |
| P8 | B068.1 | **OFF** | Text "And homes built from the same material start to point together." exact, 1 balloon, min 25 px. Head count reaches 13 only by counting a pink head (lower-right, panel px ≈ 590,385) whose shaft runs entirely behind the stone (blue) shaft and whose head is ~75% hidden by it: only the tip + one barb show, ~10×13 px vs ~25 px for a full head. A head hidden behind another arrow → not reliably 13 distinguishable heads. Fix: separate that pink arrow from the blue one (or move it in front). |
| P9 | B071 | CONFIRMED | "Pulling back from the house local space, the arrows draw together into the shared direction for house." exact; 1 balloon; min 9 px (house heads at left of balloon). |
| P10 | B076 | CONFIRMED | "But the differences we saw up close don't vanish." exact; 1 balloon; min 12 px ("brick" label/heads). |
| P11 | B076 | CONFIRMED | "Each material leaves a small step of its own: a direction for wood, for brick, for stone." exact; 1 balloon; min 28 px. |
| P12 | B073 | CONFIRMED | "The boat map left steps too." + "The houseboat's step pointed toward house." exact; 2 balloons; min 10 / 28 px. |
| P13 | B073 | CONFIRMED | "The cutter's points toward patrol, and the others toward sport and transport." exact; 1 balloon; min 15 px. |
| P14 | B075.1 | CONFIRMED | "So inside one category, smaller directions sort things into kinds." exact; 1 balloon; min 12 px; badge "14 · B075.1" (short form, present). |
| P15 | B072 | CONFIRMED | "From here, boats and houses trace back to one origin." exact; 1 balloon; min 10 px. Minor note: "sport" label ends ~10 px before "boatness" and reads as "sport boatness". |
| P16 | B078 | CONFIRMED | "Size, age, and speed join them, each with a direction of its own." exact; 1 balloon; min 20 px; 13 labelled directions (brick, wood, house, home, stone, boat, floor area, patrol, sport, size, age, transport, speed), every head clear, no label on an arrow. |
| P17 | B081 | CONFIRMED | "Now the directions regroup." + "Wood and stone come from nature." exact; 2 balloons; min 61 / 9 px ("house" label, ~7 px from its head tip, not on it); 13 heads clear. |
| P18 | B081 | CONFIRMED | "Boats, houses, and bricks are things people make." + "Size, age, and speed are how we describe them." exact; 2 balloons; min 21 / 11 px; 13 heads clear. |
| P19 | B082 | CONFIRMED | "Patrol, sport, and transport gather too." + "They're things people do." exact; 2 balloons; min 19 / 11 px; 13 heads clear. |
| P20 | B079 | **OFF** | Text "Together, these directions make our concept space." + "And there's room for many more." exact, 2 balloons, min 12 / 13 px, 13 labelled heads visible. But a faint grey "room for many more" arrow runs through the "home" label (passes behind its final "e", panel px ≈ 560–570, 150–162): label sitting on an arrow. Also a grey head lies on the patrol shaft just behind the patrol head (head still visible). Fix: nudge the faint arrows (or the "home" label) so no faint shaft crosses a label. |

## Checks passed everywhere
- All balloon text word-for-word matches TRANSCRIPT_LOCKED.md; beats split only across panels of the same beat; panel order follows the locked order B066, B067, B068, B068.1, B071, B076, B073, B075.1, B072, B078, B081, B082, B079; big lead panel never comes later than the small panels on its page.
- ≤2 balloons per panel; smallest balloon clearance anywhere 9 px (P9, P17), bezel ≥10 px.
- Cabin and cottage 48 sq m / 75 yr wherever printed; manor 284 sq m / 135 yr.
- Dark void, glowing coloured arrows, soft origin halo; no flat planes, shaded areas or axis lines; every panel has a number·beat badge; no odd glyphs (checked "th", "n"); no label printed twice; no duplicate panel.
- Style caveat (not scored OFF): the P1–P8 local-space bundles all open into the right-hand half only (up / right / down, nothing heading back or left except P8). They bend at the origin and show perspective (cone heads end-on, varied head sizes), so I passed them, but they still read more like a wide fan than Hadi's all-round 3D sketch.
