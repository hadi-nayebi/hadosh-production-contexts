# Quadrillion storyboards: notes (boards rev 4, from shot plan revision 6)

**What's here**
- `boards.blend`: one scene per board (93 scenes: K01-K13, then 80 line boards L01-L40b). Each scene has a real camera carrying the plan's position, pitch, yaw and focal length at the board's time, and one Grease Pencil object drawn in world metres.
- `key/K01.jpg`-`K13.jpg`: the §6 key frames at the plan's times (K03 now 0:15.8, K09 1:17.6, K12 2:06.8, K13 2:23.0). `boards/L01.jpg`-`L40c.jpg`: 80 boards, one or more per script line (a/b/c/d/e where the picture changes a lot). JPEG, quality 90.
- `boards.pdf`: contact sheet, 4 boards per page, key frames first, each with its line, time, segment and the line's words.
- `render-log-all.json`: per board the build and render seconds, stroke count and measured values (em of every must-read text, rain threads drawn).

**How to rebuild** (code in `studio/scripts/boards/`)
- `python3 camcache.py` re-runs the governed cameras into `camcache.npz` (about 2 minutes): C4 and C6 from `plan_checks/r5_c4c6`, **C7-C9 from `r6_c7_c9`, C10 from `r6_c10` (with its riding zoom), C12-C13 from `r5_act4`, C14 from `r6_c14`'s set-up** (lands 11 m out, centred 2.25 m north, 24 -> 42 mm). Only needed when a `plan_checks` model changes.
- `python3.13 make_boards.py all` rebuilds the .blend and every board (about 13 minutes); `python3.13 make_boards.py all --only L12,K05` rebuilds named boards (log goes to `render-log-partial.json`).
- `python3 make_pdf.py` rebuilds the PDF; `python3 montage.py OUT ID...` makes a 2-column review montage.
- `studio/scripts/animatic/preview.py T1 T2 ... --sheet NAME` renders any film times of the one world to `/tmp/prev` (a working tool for checking a change before a full render).

## The architecture (unchanged from rev 3)

Every board is a still of **one world in time**: `timeline.world_at(canvas, camera, t)` draws everything that exists at film time t through `campath.cam_at(t)`, the plan's one continuous camera (§3). A board is that function at its time; the animatic is the same function at every 0.1 s, so a board can't disagree with its neighbours or the animatic, nothing is placed per board, and nothing pops inside a board. All event times are on the film clock (WAV + 1.600 s).

## What changed in rev 4 (shot plan revision 6)

**Cameras** (`campath.py`, `camcache.py`)
- C3 is `r6_cams.cam_c3`: side-on to 0:16.9, then the truck 950 m north along the coast while it comes down to 900 m and tilts to -15 deg (to 0:20.0), up to 1,000 m and level with the band of light (0:24.3-0:27.6), and the drift back south to y 0 by 0:35.4.
- C5 uses `r6_rooms_c11`'s keys (2.5 m/s between room 2's read and room 3's). C6 holds 45 mm and yaw 0 to 1:00.0.
- C7-C9 from `r6_c7_c9` (yaw 0 -> 19 deg over 1:00.0-1:04.5, the glide to x +0.70, y -0.06 km, the climb topping out at 25.3 km, the hand-over to C10 at 1:18.3).
- C10 from `r6_c10`: from 25 km, the slow second 1:23.61-1:24.6 (0.45/s, 50 mm held), the zoom riding at 0.6 then 0.25 of the descent's rate, 150 mm at the title. The governed run switches its nearest surface in one step as it drops into the break (1:22.4: speed 494 -> 2,743 m/s in one frame, which §2.5 forbids), and the zoom stopped dead at 150 mm (1:28.7); both are smoothed over 0.2 s inside those windows (Gaussian on the rate, end values kept). The title reaches em 63 at 1:30.60, inside "Need". The run ends at 0.52 m (plan 0.53 m), so the read is at em 66.
- C11 starts 0.375 m above the desk at 150 mm (rise to 1.00 m, 150 -> 65 mm); the tilt's last frames now ease into its hold (it stopped from 8 deg/s in one frame).
- C14 lands 11 m out, centred 2.25 m north, 24 -> 42 mm, yawed 15 deg north 2:07.0-2:10.6 and back by 2:14.4; the push 11 -> 9.5 m (2:16.26) -> 8 m (2:18.6) with the truck 2.25 m south over 2:15.9-2:17.9.
- C15: "river" rises on C1's own curve (300 m at 2:24.22, then one ease to rest at 430 m by 2:25.4); the camera follows by C1's law (8/22 of the height east of it, 0.0507 of it below). The lens eases 42 -> 35 mm over 2:19.66-2:21.26 (the push is at 42 mm, K13 at 35 mm; the plan gives no time for this change, so it rides the rise, which is faster).

**The world** (`timeline.py`, `world.py`, `sets.py`)
- **R6-4, R6-5, R6-6 one thickness model**: every thickness change is a quintic (sink 0:12.50-0:13.70, swell 0:14.21-0:16.71; the rewind's sink 1:23.61-1:24.75; Act 4's swell 2:05.3-2:07.6). The deck's top is drawn by the same function at every thickness; the thinner the deck, the more its top is the bright honey film, so at 2.4 m it is a bright sheet from the cliff's foot to the west edge (L05c), never absent. Act 4's spreading film is that same top surface clipped at its front (one quintic ease-out, 2:02.80-2:05.2) with a warm-white leading edge, so the swell grows from it with no change of drawing. The rewind's rain plays backward at half speed (1:23.61-1:25.0), its threads going out from the frame's edges inward.
- **R6-1 the sheets**: words lift from the windows of the coast and the city under the deck (1.2-3.4 km out), turn into sheets of paper-light (height / 7.5 tall: 17-75 px), about 46 released a second, and arrive hanging just under the cliff's foot near the frame centre, so they never cross the strip's text. The cliff face carries cumulus columns lit and shaded in turn (64 m pitch, leaning, round heads) and stronger domes, so the truck registers on the face.
- **R6-2 the strip**: revision 6's row (Arabic, a novel's first line, Chinese, a recipe, Cyrillic, code, Greek, a headline, a forum post, Devanagari, an encyclopedia line) laid out from y -742 m with 0.7 em gaps; baseline 22.5 m above the foot (descenders never clipped). **The em is 60 m, not the plan's 58 m**: with C3 looking down 15 deg, 58 m measured 62.7 px at 0:25.45 on the foreshortened face; 60 m keeps it at 63 px or more.
- **R6-3 the glint**: a warm-white 14 px core with a 7 px white centre and 26 px and 40 px honey glows, along the strip's top edge from the frame's left edge to its right (0:24.95-0:26.2, the centre on "tenth"), leaving a 6 px deep honey tidemark.
- **R6-7 cognitive**: honey points bloom inside the blue clusters from "cognitive" (1:19.36) and grow; this coast's deck returns over 1:19.36-1:20.5 as an opaque honey glow carrying the towns' light pattern (pale-blue dots with honey pooling, a soft-edged patch), the break a lit gap; in the break (1:22.8-1:23.6) the old town's windows are electric pale blue with honey windows blooming as the rain lands, and its street lights are on. At "the industrial revolution" the dozen lit cities are the twelve largest in view.
- **R6-8, R6-9 the station** at (-0.50, -1.10) km, stacks 220 m, three new corridors (north to the old town, north-east along the meadows' south edge, east to the quay); lit and smoking (a plume of soft puffs) only 1:00.9-1:07.8, elsewhere an unlit far silhouette. The stage turns down 1:00.9-1:01.5 (rain to 25 %, windows to 20 %); pulses at 450 m/s; the blocks light outward, the quay last at 1:04.3; on "the token stream" the rain returns over 0.6 s and warms them in the same order to 1:06.4. Rain beyond 600 m fades (threads to 0.07, beads to 20 %), threads stand 22 px apart from above 150 m, and the far curtain cards are fainter, so the far rain stays translucent.
- **R6-10** line 19's rings rise from the lit windows of every facade in view (25-38 px on the near facades, smaller with distance, none under 5 px), nearest first from 0:53.9 to 0:55.2; line 20's sweep lights a third of every block's lit windows cream from the new town to the old town over 1.0 s (far blocks as one brightened point).
- **R6-11** three soft-edged gaps in the deck over the hill crest (x -4.6, -5.6, -6.5 km), a lit hill village under the nearest; seen from above they have a feathered rim; seen from below they read as a lighter patch of underside (a line of sight through a 1-2 km gap from several km away meets the gap's far wall, never the sky). The break's walls are one fine gradient with cumulus domes and lobes hanging from their foot; seen from above they are honey-lit.
- **R6-12 rooms** re-timed (room 2 whole on "text", room 3's pages on "a long document", room 4's beads in his opening on "in", the English whole inside "another"); each answer's beads are seen coming down the thread above its roof before the skylight.
- **R6-13** dictionaries open round the paper on a desk that now runs 1.0 m west of the title, and a reading table to 1.0 m from the board wall (the plan's 1.2 m start would leave 0.2 m of floor between desk and table); nothing stands on the table's last 2.3 m, because a stack there hid the board's lowest line (line 30's sentence) from the camera.
- **R6-14** line 31 drawn in order: an erased patch, the motif (1:42.50-1:43.40), the stacks drawn layer by layer outward round it (1:43.95-1:44.80), every fan glinting from "around attention"; the callout is drawn out of one layer 1:45.2-1:45.9 (it stood on the board from the start in rev 3).
- **R6-15** 36 source windows (two floors of nine on each neighbour), 10 lines a second each, released 1.3 s early so the text pours in through the windows on "a model of language"; the paths are nested so none crosses another; lines brushing the lens are not drawn, and a line flying straight away from the lens faces it.
- **R6-16** a beam of honey light from a third of the roof (1:57.5), the newborn cloud born on it at 1:58.4, held 330 px above centre straight above the building (raised where needed to keep its base 150 px above the horizon line), a four-headed cumulus, 600 m at 2:02.80.
- **R6-17** line 38: the family's window and hers; the son's phone writes back on "use it" (a block of cream lines lifts to window scale); his mother passes a dish on "live through it"; the young man's flat is a lit window only.
- **R6-18, R6-20** her message lifts at 2:16.9, laid out so "river" sits right of the opening over the shaded facade; "river" drifts toward the frame centre only once it is above the roof.
- **R6-19** no background word inside the hero line's screen box plus one em (0:00.55-0:09.4); lanes there are culled.
- **R6-22 relief**: underside lobes with lit bellies, glow pockets brightening where words enter the base (0:04.5-0:09.5), the face's columns, the desk's and table's grain, stone courses and weathered patches on her block's facade.
- **Rank 1-2 artefacts**: the question lifts off her screen over 0.45 s (R2-23); "ham", "bur", "ger" start at 85 % of their glyph width and open (R2-18), and beads shorten up into the base instead of vanishing; the region views draw the land as one projected surface and fade covers by colour, opaque (the translucent pieces showed their cuts as hairlines, R2-19); rain threads under the deck that leave the frame's top edge while the camera looks down are drawn (their top is the underside overhead), so the rewind's climbing rain is in frame below 600 m.
- **New boards (14)**: L05d, L07b, L08c, L17c, L22d, L25e, L26c, L29d, L31b, L31c, L34c, L35b, L38b, L40c.

## Measured must-read text (em on the 1080p frame, at least 63 px)

| Text | Boards (em, px) | Minimum while it is read |
|---|---|---|
| hero line | K01 89.3, L01 90.1, L01b 89.5, L02 87.7 | 87.7 (L02) |
| hamburger at rest | L03a 65.2 | 65.2 |
| strip | L06 65.8, L07b 66.3, L07 65.9, L08 65.3, L08c 64.8, L08b 67.3, L09 67.9, L09b 67.8, L10a 67.5, K04 67.1, L10b 67.0, L11 144.0 | 64.8 (L08c, the glint frame, 15 deg down) |
| her answer | L14b 68.5, K06 68.5 | 68.5 |
| room 2 answer / room 3 summary / room 4 English | L15 68.5, L16 68.5 / L17a 68.5 / L17b 68.5 | 68.5 |
| Spanish | L17a 65.6 | 65.6 |
| paper title | L28 65.7, K10 65.8, L29d 63.1 (L27b 5.3 is the descent, before "Need") | 63.1 (L29d, as the rise starts) |
| board sentences (English, German, French, next-word) | L29b-L31: 67.4-70.3 | 67.4 (L29b) |
| board "cup" | L30b-L31 68.3 | 68.3 |
| callout sentence and "cup" | L32 69.3, K11 69.3 | 69.3 |
| message | L39 109.2 | 109.2 |
| river | L40a 104.8, L40c 91.5, K13 / L40b 89.7 | 89.7 |

Lower values in `render-log-all.json` are text outside its read: the board receding in L33a (47), L33b (28) and L34 (13), the title at L27b and L34. The animatic's measures at 0.1-0.5 s are in `03-animatic/animatic-notes.md`.

## Remaining problems (for the style frames and the production team)

1. **L29d (1:32.6) and the rise from the paper.** The board is right, but in motion the first second of C11's rise (1:32.2-1:33.5, 0.375 m above the desk at 150 mm) is flat beige and brown shapes sliding at about 1,300-1,900 px/s; the title leaves at about 1:32.65. The camera (C11's start height, lens or rise curve), not the drawing, needs to change.
2. **L35b (2:02.8-2:05.2).** The camera is above the film's 600 m, so as the front eases east it passes under the camera and the city and the newborn cloud are covered in about 0.3 s (2:02.9-2:03.2); the board's sheet with its threads is seen only for an instant in motion.
3. **The fade to the industrial age** (honey layer off over 1:14.63-1:15.83, L25a-L25b): a whole-frame fade in 1.2 s that reads as a dissolve.
4. **Region views (L23b-L25e)** are schematic: flat land, lakes as flat dark shapes, the gaps as dark ellipses.
5. **The stream into the 2017 room (L33a-L33b)**: inside the room its cream lines read as streaks across the board, not lines of text.
6. **Figures** are seated puppets; their actions are pose changes.
7. Boards-only: the mid-swell boards show more than half the swell (signature ease); the strip's frame holds five of its eleven snippets whole.

**Rebuild of Dec 27.** The full rebuild started at 21:17 on Dec 26 was cut off after L22c, so L22d-L40c, `boards.blend` and `render-log-all.json` were from the code before 21:12 and `boards.pdf` was rev 3's. All 93 boards, the .blend, the log and the PDF were rebuilt on Dec 27 (05:45) from the current world, including one animatic fix in `sets.py` (`window_2017_close`): the window close-up now starts with the exterior's lit glow on the glass and clears it over 4 m of approach, and its honey tint grows in over the camera's first 0.6 m outside the glass, so the hand-over between the outdoor view and the close-up no longer jumps (1:28.45 and 1:53.65 in the animatic). Boards touched by it: L27b, L33a, L33b, L34.

## Conventions

**The picture**
- The film frame is exactly 1920 x 1080 px inside a 2304 x 1440 board; the camera's sensor is widened to 43.2 mm so the plan's 36 mm frame lands at 1:1 inside the margin.
- Everything inside the frame is a true perspective picture. Word line height = height / 45; glyph-carrying beads 1.15 x height / 45; rain beads 1.15 x height / 48.9, capped at 2.75 m above 117 m; sheets height / 7.5. Pixel sizes are measured, not drawn to look right.
- Occlusion is painter's order: far to near, 2D stroke order, sorted by (layer, -depth).

**The margin (production notes only)**: header (board id, line, time, segment, lens, pitch, yaw, position), camera-move arrows, title-safe and centre ticks outside the frame, a footer with the segment's move and "shot plan rev 6".

**Tonal pass**: muted dusk greys with haze by distance; characters keep their grammar colours (cream #F3E6C8, honey #E8A94A, electric #CFE0F2, ink #3A2E26, deep honey #8A5A14, arcs #B9772A). Placement uses a fixed hash, so every board draws the same city.

**What a board can't show**: motion blur beyond the drawn bead smear, depth of field, glow gradients (stacked translucent shapes), puppet animation (figures are seated silhouettes in pose).

## How Grease Pencil renders here (Blender 5.3, no GPU, software GL via EGL)
- Workbench renders a board in about 4-9 s (2304 x 1440); building its strokes takes 1-8 s.
- Fills need a `fill_id` (contours sharing an id fill as one shape, so text holes work and the hole-free pieces of one surface fill without seams), attributes created before `foreach_set`, GP lights off and the Standard view transform, glyphs re-noded with shapely (non-zero rule), positions stored relative to the camera, every fill clipped 30 px inside the canvas frustum, and large polygons with holes split into hole-free pieces.
- A stroke's `softness` makes most of its width transparent: a glint or glow that must read is drawn as hard strokes, with softness only on its outermost glow.
