# Quadrillion storyboards: notes (boards rev 2, from shot plan revision 4)

**What's here**
- `boards.blend` holds one scene per board (66 scenes: K01-K13, then L01-L40b). Each scene has a real camera carrying the plan's position, pitch, yaw and focal length, and one Grease Pencil object drawn in world metres.
- `key/K01.jpg` to `K13.jpg` are the §6 key frames plus K13. `boards/L01.jpg` to `L40b.jpg` are one board per script line (a/b/c where the picture changes a lot). All boards are JPEG, quality 90 (rev 1's PNGs are deleted).
- `boards.pdf` is the contact sheet: 4 boards per page, key frames first, each with its line, time and segment.
- `render-log-all.json` has, per board, the build and render seconds, the stroke count and the measured values (text sizes, sentence column span, rain threads drawn, seed cloud size).

**How to rebuild** (code in `studio/scripts/boards/`)
- `python3 camcache.py` re-runs the plan's governed cameras (C4, C6, C7-C9, C10, C12-C13) from `plan_checks/` and stores them in `camcache.npz` (about 5 minutes). Only needed when a `plan_checks` model changes.
- `python3.13 make_boards.py all` rebuilds the .blend and every board (about 5.5 minutes); `python3.13 make_boards.py key --only K05` or `lines --only L12` rebuilds one board.
- `python3 make_pdf.py` rebuilds the PDF.

## What changed in rev 2 (shot plan revision 4)

**Times and camera.** Every board is on the film clock of the recorded v8 take (WAV + 1.600 s). `campath.py` now reads the plan's own camera models instead of rebuilding them from keys: C1-C3 from `c1_c2.py` and `c3_c6.py`'s push-in and pull-back; C4 and C6 from `c3_c6.solve_c4` / `solve_c6`; C5 from its keyed Hermite (3.5 m pitch); C7-C9 from `c7_c9.cam`; C10 from `c10.final_rows`; C11 from `c11_c15.py` (rise, tilt, glide, drift); C12-C13 from `c11_c15.sim12`; C14-C15 from its keys. Checked against the plan: K5 47 m, x +1.752 km, +5.8°, 47.0 mm; K6 room 1 at −444 px; K7 216 m, −11.5°, 28.1 mm; K8 x +1.225 km, 181 m; K9 x +44.5 km, 45.3 km; K10 0.48 m, 135 mm; K11 3.81 m from the south wall; K12 x +1.58 km, 450 m. K07 no longer uses its own camera: it is the C6 curve at 0:58.7.

**Board times** (the plan gives the K times; the L times are chosen inside each line at the moment its picture is about): L01 0:02.45, L02 0:05.0, L03a 0:07.6, L03b = K02 0:08.4, L04 0:12.3, L05a 0:14.18, L05b = K03 0:15.5, L06 0:18.6, L07 0:21.5, L08 0:25.73, L09 0:28.35, L10a 0:31.7, L10b = K04 0:35.0, L11 0:36.8, L12 0:40.2, L13 = K05 0:41.3, L14a 0:43.35, L14b = K06 0:45.8, L15 0:47.5, L16 0:49.2, L17a 0:50.6, L17b 0:52.75, L18 0:53.25, L19 0:55.0, L20 0:57.6, L21 1:00.1, L22a 1:02.8, L22b = K08 1:04.1, L23a 1:09.0, L23b 1:11.5, L24 1:13.3, L25a 1:16.5, L25b = K09 1:19.6, L25c 1:22.7, L26 1:25.1, L27a 1:27.0, L27b 1:28.6, L28 1:30.4, L29a 1:35.0, L29b 1:36.6, L30 1:39.8, L31 1:45.2, L32 = K11 1:50.4, L33a 1:53.4, L33b 1:56.0, L34 1:58.8, L35 2:03.0, L36 = K12 2:06.1, L37 2:10.5, L38 2:15.2, L39 2:17.9, L40a 2:20.3, L40b = K13 2:21.7.

**Look rules applied (R4 rows)**
- R4-3: the city ends at y +0.45 km, the deck's north end; north of it the bay's open shore (open ground, no buildings, no words, no feeders). The pylon corridors' northern substation moved inside the city (y +0.40 km).
- R4-4: the break is rounded (300 m corners, walls bulging outward up to 80 m), open only 0:47.0-1:23.1; its inner walls are drawn from the hole side.
- R4-5: one sentence column, "Chapter One. It rained.", centred 60 m north of the river's line; bands 40 % translucent; tidemarks only on completed rows; feathered top while the ribbon is one row. Measured: line 7 −583 to +525 px (gap to the deck end 278 px); K4 −443 to +160 px, deck end +312 px (gap 152 px). The 2024 film (L05a) is a 2.8 px warm-white core with a honey glow to 12 px, the brightest line in the frame.
- R4-6: the paper is US Letter with the title in Times Bold metrics (Liberation Serif Bold, metric-compatible), sized to 67.4 mm wide: its font line height comes out at 7.01 mm, the style's 7.0 mm. K10: 1,020 px wide, 75 px effective line height (106 px × sin 45°); L28 (1:30.4) 72 px.
- R4-7: line 33 is seen from inside (L33a: the drawing filled with honey light; the old town's text streams in through both east windows, under the camera's eye line, into the two stacks) and from just outside (L33b). L34-L35 keep the 2017 window in frame on the C12-C13 pull-back; the seed is a small flat-based cumulus whose height above the window is 0.42 × the camera's distance (radius 0.12 × distance).
- R4-8: L18 shows two rooms: room 4's English read, room 3's new input lifting, new skylight threads at the frame's top edge.
- R4-10: the deck's underside is #8A5A14 (luminance 0.128), hazing toward a dark muted lavender with distance; a soft brighter band along the cliff face (in 25 m steps over 250 m) and faint pockets only where tokens leave or words enter, none behind must-read text.
- R4-11 (rain): every active shaft is a thread from the base to its roof (honey at 30 % opacity, 0.35 × the bead diameter, at least 2 px; far threads quieter), shafts on each roof's footprint (two on a large roof), beads sliding down it at 6 per second in the 1.2 s fall, the bead law capped at 2.75 m above 117 m, the 16 → 24 px size fade, threads at least 16 px apart at the base line (24 px in K8/L22a), and beyond 2.5 km a striated curtain (vertical striations only). A thread is drawn only where it reads as rain from the cloud (see problem 3).
- R4-12: C15 at pitch 0°; "river" about 260 px above centre against the underside; no thread crosses its letters.
- R4-16: dormer openings 2.4 m on a 3.5 m pitch; room 4's Spanish as recognition text. Text sizes: answers 73-74 px, Spanish 81 px. Room 3's big monitor is a dim screen so the summary reads in front of it.
- R4-17: the planet is Earth at night: a thin blue band at the limb, warm dark grey land over a blue-black sea, clusters of lights sized by settlement (cities 30-200 points with a soft glow, towns 3-20), faint strings of lights along curved routes, soft low-contrast decks over each cluster with its lights dimmed through, honey cores at the hearts.
- R4-18: the board's arcs are #B9772A, 6 px (She, into), 10 px (her), 15-17 px (poured, coffee); "cup" deep honey.
- R4-19: K02's whole frame is the shaded underside; small cream lines rise into the lower frame.

**Rendering fix found while redrawing (GP v3, Workbench).** Fills whose vertices touched the canvas frustum's edge rendered with dropped or translucent triangles (the light wedges seen in rev 1's margins and in some frames). All fills are now clipped 30 px inside the canvas (inside the paper margin, so the 1920 × 1080 frame is untouched), and the margin itself is drawn as wide strokes. Large concave screen fills (the planet's sea) are split into convex strips.

## What still can't be drawn as the plan says

1. **L02 (0:05.0): the end of the hero line stands against open sky.** The deck's north end passes behind the last letters of "hamburger near me?" (the edge is at about +330 to +380 px across the glyphs' height; the line ends at +403 px). There the cream stands on the dusk sky (#958FB3), 2.5:1, not on the underside at 4.77:1. Moving the line's lane south by about 60 m, or a slightly lower camera yaw toward the south in C1, would keep it on the underside; the layout should check every frame of lines 2-3.
2. **L40a (2:20.3): "river" only just clears the underside's lower edge.** The plan gives no key for how fast the camera drops below the word after the lift; the boards ease it in over 0.6 s. For roughly the first 0.5 s after "turn" (2:19.66) the word is in front of the afterglow band (1.5-1.8:1), and at 2:20.3 its lower glyph edge sits on the underside's west edge (6.6° up from 36 m, against the word at 7.9°). Needs a stated key, and the style frame should confirm the read.
3. **Near rain can't hang visibly from the underside at level or downward cameras** (K7, K12, L19-L21, L37). Threads of roofs near the camera hang from the base above the frame; where open sky (past the north end, or under the deck's west edge) is behind the point where they enter the frame, they read as rain out of the sky and onto whatever lies behind (the shore, the river). The boards draw a thread only where its top is on the underside in frame or enters the frame over the underside, and, unless the camera looks up under the deck (K5, L12), where its landing roof is in frame. So "rain on every roof in view" holds only for the roofs whose thread can be read; the near roofs in the lower and right part of K7, K12, L20, L21 and L37 show no thread. Style frames should decide (for example landings shown by warming windows only, or a few degrees more pitch).
4. **L12 (0:40.2): every thread runs out of the frame's lower edge.** From 131 m at +12.2°, the frame's lower edge meets the ground 2.8 km out, so no roof within the 2.5 km thread range is in frame. The board shows the first beads leaving the base and the threads going down out of frame.
5. **L33b (1:56.0) can't show the casement leaves.** 0.34 m outside the outer face at 63 mm the frame covers 0.19 m of the 1.0 m opening, so neither the reveal nor the leaves is in frame until about 1:57.1 (line 34). The board shows the office through the opening with the stream passing the camera.
6. **L34 (1:58.8): the roof and the seed are above the frame.** The frame's top edge is at 11.0 m on the facade (the roof is at 11.5 m) and the seed is 12.1 m up, so "honey light rising off the roof" shows as light rising off the windows and out of the top edge (A12 puts the seed's light at the top edge at 1:59.56).
7. **The seed's eastward spread (from 2:02.0) would pass under or through the camera.** At 2:03.0 the seed is at 257 m and the camera at 285 m, while the plan's footprint front would be near x +0.1 km, past the camera (x −0.11 km). The boards keep the lengthening cloud's east front 500 m west of the camera until the seed reaches 600 m (2:04.4).
8. **A12's seed positions don't match `c11_c15.py`.** For the rule (height above the window = 0.42 × distance) the script prints the seed 271 px above centre at 2:03.0 and 358 px at 2:03.92; A12's table says 349 px and 437 px. The boards follow the rule (L35: 271 px).
9. **Line 29's first board was moved.** At 1:33.3 the camera (above the desk's west edge, −32°, 90 mm) sees only the floor: the page is already below the frame. L29a is at 1:35.0, where the board's lower half and the dictionary shelf come in.
10. **K8's lower half is the river meadows.** From 181 m at −3° the nearest ground in frame is 560 m out, inside the 1 km meadows, so the near frame is open grass; the station reads at centre (no thread is drawn in front of it).
11. **The skylight beads in K6 carry no glyph.** The plan's 84 px beads "carrying the answer" are drawn as plain honey beads (0.42 m, no size fade); what each bead's glyph would be is not specified.

Still open from rev 1 and not a board question: the paper's title must be measured on the 2017 PDF before `paper_2017.blend` is built (§7).

## Conventions

**The picture**
- The film frame is exactly 1920 × 1080 px inside a 2304 × 1440 board; the camera's sensor is widened to 43.2 mm so the plan's 36 mm frame lands at 1:1 inside the margin.
- Everything inside the frame is a true perspective picture. Text, beads and capsules are built at their law sizes (word line height = height ÷ 48.9; glyph-carrying beads 1.15 × height ÷ 48.9; rain beads the same, capped at 2.75 m above 117 m). Pixel sizes are measured, not drawn to look right.
- Occlusion is painter's order: far to near, 2D stroke order.

**The margin (production notes only)**: header (board id, line, time, segment, lens, pitch, yaw, position), red camera-move arrows (crane at the sides, push/pull at the corners, truck at the bottom, tilt and yaw curves, travelling backward at the lower right), title-safe and centre ticks outside the frame, a footer with the segment's move.

**Tonal pass**: muted dusk greys with haze by distance; characters keep their grammar colours (cream #F3E6C8, honey #E8A94A with a warm-white centre, electric #CFE0F2, ink #3A2E26, deep honey #8A5A14, arcs #B9772A). Placement uses a fixed hash, so every board draws the same city.

**What a board can't show**: motion blur beyond the drawn bead smear, depth of field (K10's f/11 blur is drawn as soft grey texture), glow gradients (flat translucent shapes), and puppet animation (figures are seated silhouettes in pose).

## How Grease Pencil renders here (Blender 5.3, no GPU, software GL via EGL)
- Workbench renders a board in about 3 s (2304 × 1440); building its strokes takes 0.2-4 s.
- Fills need a `fill_id` (contours sharing an id fill even-odd, so text holes work), attributes created before `foreach_set`, GP lights off and the Standard view transform, glyphs re-noded with shapely (non-zero rule), positions stored relative to the camera, and every fill clipped 30 px inside the canvas frustum (see above).
