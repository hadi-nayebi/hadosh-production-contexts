# Quadrillion storyboards: notes (boards rev 3, from shot plan revision 5)

**What's here**
- `boards.blend`: one scene per board (79 scenes: K01-K13, then L01-L40b). Each scene has a real camera carrying the plan's position, pitch, yaw and focal length at the board's time, and one Grease Pencil object drawn in world metres.
- `key/K01.jpg`-`K13.jpg`: the §6 key frames at the plan's times. `boards/L01.jpg`-`L40b.jpg`: 66 boards, one or more per script line (a/b/c/d where the picture changes a lot). JPEG, quality 90.
- `boards.pdf`: contact sheet, 4 boards per page, key frames first, each with its line, time, segment and the line's words.
- `render-log-all.json`: per board the build and render seconds, stroke count and measured values (em of every must-read text, rain threads drawn).

**How to rebuild** (code in `studio/scripts/boards/`)
- `python3 camcache.py` re-runs the governed cameras from `plan_checks/r5_*.py` (C4-C6 `r5_c4c6`, C7-C9 `r5_c7_c9`, C10 `r5_c10`, C12-C14 `r5_act4`) into `camcache.npz` (about 3 minutes). Only needed when a `plan_checks` model changes.
- `python3.13 make_boards.py all` rebuilds the .blend and every board (about 11 minutes of build + render); `python3.13 make_boards.py all --only L12,K05` rebuilds named boards (log goes to `render-log-partial.json`).
- `python3 make_pdf.py` rebuilds the PDF; `python3 montage.py OUT ID...` makes a 2-column review montage.

## The architecture (new in rev 3)

Every board is a still of **one world in time**: `timeline.world_at(canvas, camera, t)` draws everything that exists at film time t (deck, strip, sheets, hero line, rooms, rain, grid, region, office, board drawings, seed, message, river word), through `campath.cam_at(t)`, the plan's one continuous camera (§3). A board is that function at its time; the animatic is the same function at every 0.1 s. So a board can't disagree with its neighbours or the animatic, nothing is placed per board, and nothing pops inside a board (F29). All event times are the plan's §4 times on the film clock (WAV + 1.600 s).

## What changed in rev 3 (shot plan revision 5)

- **Cameras** from `plan_checks/r5_*.py`: C4 arrives 0:43.40, C6 tapers 0:54.94, C10 arrives 1:31.00, C12-C13 to 2:05.99, C14 arrives 2:14.39, the lift on "turn" at 2:19.66. C13 to C14 is bridged 2:06.0-2:07.0 with an eased drift (no hold).
- **Her block**: 6 storeys, rooms 1-4 on the top floor at 4.5 m pitch (window centres y 0, 4.5, 9, 13.5), stone facade, lower floors on the same pitch; rooms have a dark back wall, inward leaves and short wall returns (no floor wedge outside the opening).
- **Power station** at x +0.30 km, y −0.75 km (130 × 60 m hall, four stacks, a tapered plume to the south-west); three pylon corridors meet at it; electrons from 1:01.64, quay lit 1:04.10, the token stream 1:04.67-1:06.40. The plant stays out of frame until 2:03.4 per plan.
- **The strip of real public text** (lines 6-11): eleven snippets in order (recipe, Arabic, Chinese, Devanagari, Cyrillic, Greek, novel, encyclopedia, headline, forum post, code), shaped with HarfBuzz (`shaped.py`), em 58 m (about 65 px); the glint 0:24.95-0:26.2 crossing centre on "tenth", the deep honey tidemark, the band of light 0:25.9-0:27.5, the edge brightening, copies lifting on "again" (0:28.11) and filling 10 2/3 rows by 0:33.2. Only between 0:17.38 and 0:40.
- **The deck**: a quadtree of soft lobed underside cells (no flat fill, F35), cumulus cliff face with a billowed top, the 2024 film; the shrink 0:12.65-0:13.55, film alone to 0:14.21, the swell on "grew" to 0:16.71 with no overshoot; the rewind 1:23.61-1:24.61 and the second swell 2:05.3-2:07.6.
- **Earth at night** (lines 24-25): land, sea, a dozen lit cities at "the industrial revolution" (1:14.63), blue lights growing along coasts and routes on "multiplied" (1:15.85-1:18.35), honey points inside them from "cognitive" (1:19.36), the cover (the deck seen from 40-100 km) fading 1:14.63-1:15.83 and back from 1:19.36.
- **The rewind** (line 26): rain runs back up its threads into the base, the film clears (1:24.61), one thread is left to the 2017 window (1:25.0), which the camera follows down.
- **Act 3**: the office's reading table with open dictionaries (not a shelf); the board writing at em 67-70 px; "cup" only on "next word" (1:39.13); the glint 1:44.79-1:45.95; arcs from 1:47.9; the callout "cup" 1:49.82; the drawing alive 1:52.30; streams from the neighbours' windows along the facade into the two windows (never crossing).
- **Drawing rules R5-25**: rising words are glyph-texture lines (word shapes with ascenders), never bars; no capsule-shaped text in the old town; underside lobes, never flat; L03b's beads hang 1.2 s then sink into the base; text written by people in windows (the young man's reply) is glyph texture.
- **Must-read text** is lettered at its em and measured on the 1080p frame as the on-screen length of one em along the text's up direction (foreshortened). The measuring box now starts at the text's left end whatever its alignment.
- **13 new boards**: L01b, L05c, L08b, L09b, L19b, L22c, L25d, L26a, L26b, L29c, L30b, L34b, L36b; L27a/L27b re-rendered on the new office approach.
- **Fixed after the full render and re-rendered**: L38, L39 (the reply lines were plain bars), L40a, L40b, K13 (the rain behind "river": whole threads were removed, leaving a rain-free rectangle that read as a label box; now the threads stay and only their beads leave an elliptical clearing).

## Measured must-read text (em on the 1080p frame, at least 63 px)

| text | boards | em (px) |
|---|---|---|
| hero line | K01, L01, L01b, L02 | 87.1-90.1 |
| hamburger at rest | L03a | 65.2 |
| strip (recognition) | K04, L06-L10b | 64.7-66.9 (L11: 139.5, the camera closer) |
| her answer, rooms 2-4 | K06, L14b, L15, L16, L17b, L18 | 68.5 |
| Spanish postcard (recognition) | 0:50.4 | 65.6 |
| paper title | K10, L28 | 64.8 / 64.7 (line height 7.01 mm, width 1024 px) |
| board sentences | L29b-L32, K11 | 67.4-70.2 |
| "cup" | L30b | 68.3 |
| callout "cup" | K11 | 69.3 |
| message | L39 (2:17.9) | 85.1 |
| river | L40a, L40b, K13 | 89.7-91.1 |

Text below 63 px in a board is on purpose: L27b (the title before its read, 5.4 px), L33a-L34 (the board receding after it has been read: 47.8, 28.4, 13.3 px).

## Remaining problems (for the style frames and the production team)

1. **The hero line's first seconds** (about 0:01.8-0:04.5, L01b): the camera is only 1-2° below the line, so its lower glyphs overlap the afterglow band under the deck's west edge 25 km away; plan B1's 6.8° clearance holds only from about 0:05. Measured contrast stays at 5.1:1 or more (animatic notes), but the line visibly crosses a light band.
2. **The hero line enters at 0:00.75**, not the plan's 0:00.9, so that it is at window scale and readable at K01 (0:01.0).
3. **"Mid-swell" K03 (0:15.5) and K12 (2:06.4)** show more than half the swell because the signature ease front-loads it; the plan's wording assumes a linear swell.
4. **The strip shows five snippets whole in frame** (its repeat is 6.75 km against a 1.65 km frame at C3); the other six pass only at the copies' edges.
5. **Seated figures** read at about 70 px above the desk (the whole figure is 112-127 px); faces are a single shape.
6. **The sun band at K09** (Earth at night) is a soft gradient and hard to see; the honey points start at 1:19.36 per §4 although K09's caption says they have "just appeared" at 1:18.9.
7. **Far rising words** still read as dashes at small size (they are glyph texture, but under about 9 px the ascenders are dropped).
8. **L25a, L25d** (the region views) are schematic: flat land and sea shapes; at L25d the cover's break shows dark land as a black spot (correct, but it reads as a blot).
9. **L29a (1:33.2)**: the rise from the page over the desk shows only desk and floor planes (about 1:32.6-1:34.0); the page leaves the frame's bottom edge before the dictionaries enter at the top. Needs a C11 camera change (plan_checks), not a board change.
10. **THREAD_A** (the thread to the 2017 window) can't be "in frame" as the plan says at 1:25.0-1:26.0 from the planned camera; it is placed above the window so that it enters from the top edge.
11. **The rain over the river axis**: behind "river" (K13, L40) there are no roofs (the river and its streets run to the vanishing point), so the rain is thinner in a column behind the word. This is the world's geometry, not a clearing.
12. **The plume** at the station is a three-band taper; it needs the style frame's smoke treatment.

## Conventions

**The picture**
- The film frame is exactly 1920 × 1080 px inside a 2304 × 1440 board; the camera's sensor is widened to 43.2 mm so the plan's 36 mm frame lands at 1:1 inside the margin.
- Everything inside the frame is a true perspective picture. Word line height = height ÷ 45 (rev 5); glyph-carrying beads 1.15 × height ÷ 45; rain beads 1.15 × height ÷ 48.9, capped at 2.75 m above 117 m. Pixel sizes are measured, not drawn to look right.
- Occlusion is painter's order: far to near, 2D stroke order, sorted by (layer, −depth).

**The margin (production notes only)**: header (board id, line, time, segment, lens, pitch, yaw, position), camera-move arrows, title-safe and centre ticks outside the frame, a footer with the segment's move and "shot plan rev 5".

**Tonal pass**: muted dusk greys with haze by distance; characters keep their grammar colours (cream #F3E6C8, honey #E8A94A, electric #CFE0F2, ink #3A2E26, deep honey #8A5A14, arcs #B9772A). Placement uses a fixed hash, so every board draws the same city.

**What a board can't show**: motion blur beyond the drawn bead smear, depth of field, glow gradients (stacked translucent shapes), puppet animation (figures are seated silhouettes in pose).

## How Grease Pencil renders here (Blender 5.3, no GPU, software GL via EGL)
- Workbench renders a board in about 7 s (2304 × 1440); building its strokes takes 1-6 s (up to 23 000 strokes with full rain).
- Fills need a `fill_id` (contours sharing an id fill even-odd, so text holes work), attributes created before `foreach_set`, GP lights off and the Standard view transform, glyphs re-noded with shapely (non-zero rule), positions stored relative to the camera, every fill clipped 30 px inside the canvas frustum, and large polygons with holes split into hole-free pieces (they misfill otherwise).
