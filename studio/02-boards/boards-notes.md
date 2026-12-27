# Quadrillion storyboards: notes (boards rev 5, from shot plan revision 7)

**What's here**
- `boards.blend`: one scene per board (103 scenes: K01-K13, then 90 line boards L01-L40c). Each scene has a real camera carrying the plan's position, pitch, yaw and focal length at the board's time, and one Grease Pencil object drawn in world metres.
- `key/K01.jpg`-`K13.jpg`: the key frames at the plan's times. `boards/L01.jpg`-`L40c.jpg`: 90 line boards, one or more per script line. JPEG, quality 90.
- `boards.pdf`: contact sheet, 27 pages, 4 boards per page, key frames first, each with its line, time, segment and the line's words. Footers read "shot plan rev 7".
- `make_boards_all.log` (the full run) and `make_boards_partial*.log` (later re-renders): per board the build and render seconds, stroke count and the measured em of every must-read text. `render-log-all.json` is from the full run; boards re-rendered later (listed below) have current values only in the partial logs.

**How to rebuild** (code in `studio/scripts/boards/`)
- `python3 camcache.py` re-runs the governed cameras into `camcache.npz` (about 2 min 20 s). In revision 7: C4 from `r5_c4c6` with the push starting at 0:34.8 and a 2.2 s ease-in; C7-C9 from `r7_c7_c9`; C10 from `r7_c10` to 1:25.0, then the governed arrival (1.4/s, braking from 1.3 m over 1.6 s to 5 %, the zoom to 150 mm); C12 from `r5_act4`; C14 unchanged. Output checked against `plan_checks/out_rev7`: 900 m at 0:36.09, braking from 1:29.87, D 0.576 m and 150 mm at 1:30.6.
- `python3.13 make_boards.py all` rebuilds the .blend and every board (about 13 minutes; run it alone, since it needs about 9 GB). `python3.13 make_boards.py all --only L12,K05 --update-blend` rebuilds the named boards and replaces only their scenes in `boards.blend`.
- `python3 make_pdf.py` rebuilds the PDF. `studio/scripts/animatic/preview.py T1 T2 ... --sheet NAME` renders any film times of the one world to `/tmp/prev`; every change below was checked there on its passage before a board render.

## The architecture (unchanged)

Every board is a still of **one world in time**. `timeline.world_at(canvas, camera, t)` draws everything that exists at film time t through `campath.cam_at(t)`, the plan's one continuous camera. A board is that function at its time, and the animatic is the same function every 0.1 s, so a board can't disagree with its neighbours or with the animatic. All event times are on the film clock (WAV + 1.600 s).

## What changed in rev 5 (shot plan revision 7)

**Cameras** (`campath.py`, `camcache.py`)
- C3: the rise and tilt back run over 0:21.8-0:25.3 (R7-10). The truck runs north 0:16.9-0:24.6 and back south to 0:38.6 (R7-5).
- C4 is offset to C3's x at 0:34.8 and adds its descending push to the truck, so there is no halt (R7-5).
- C5 uses the `r7_rooms` keys. C7-C9 come from `r7_c7_c9` (plume framing, R7-4).
- C10's focal length is interpolated in log space. Its pitch goes -30 -> -42 deg over 1:19.0-1:22.6 and -42 -> -45 deg over 1:24.6-1:25.8, and it hands over to C11 at 1:30.6 (R7-16).
- C11 comes from `r7_c11` (the widening back along the line of sight, R7-3). C12 comes from `r7_act4`, inside the room at z 8.50 m. C14 starts from C12's end with its x offset eased over 2 s.
- The jump scan of `campath` shows it continuous at every hand-over.

**The world** (`timeline.py`, `world.py`, `sets.py`, `scenes.py`, `gpdraw.py`)
- **R7-1 the newborn cloud**: motes of 6-14 px leave the roof and two windows and lean north-east on the wind. They gather into a flat-based cumulus up and right of the building, wider than tall, and thin out by 2:00. The first drop falls from its base onto the nearest roof. Boards: L34b, L34c, L34d (new), L35.
- **R7-2 the film**: its lit front grows out from the seed. Seen from below it is a ceiling over the roofs; seen from above, an extent widening from the seed. Boards: L35b, L35c (new), L36c (new), L36.
- **R7-3 the paper and the dictionary**: an open English-Russian dictionary, page C (32 real pairs, thumb tabs, running head), beside the paper. Thumb tabs were added to the table's dictionaries too. Boards: L29d, L29e (new), L29a, L29c, L29b.
- **R7-4 the plume**: SW wind, under 270 m. Boards: L22 boards.
- **R7-6 tide and glow in place**: the honey cover draws back from the limb as a tide on "industrial" (1:14.63-1:16.6). On "cognitive" a glow builds in place round the honey points of the coast's towns. The break's walls slope at 35 deg and blend to the deck-top colour by height. Boards: L25a, L25f (new), L25h (new), K09, L25d, L25g (new), L25c.
- **R7-7 the night land, and a tonal relief pass on K09 and every L25 board**: two tones of relief patches, seven rivers, the coast line, and strings of light along coasts and rivers that grow with the electric light. Towns are 5-point clusters with soft halos.
- **R7-8 the stream inside the room**: short word-blocks arc low under the board's edge into the two stacks' bottom layers. Board: L33a.
- **R7-9 the region view**: the coast bends 25 deg north of west over y 6-30 km, forming the bay, with towns every 3-5 km along it. The gap floors are projected along the sight lines over 1:10.4-1:14.7, with ridges, hamlets and road lamps shown only where they can be seen. Boards: L23-L24.
- **R7-10 "about a tenth"**: the whole wall and the strip at its foot are in frame. Boards: L08 (24.9), L08c, L08d (new, 25.45).
- **R7-11 / R7-12 / R7-19 the rooms**: room 2 has rings every 0.25 s over 0:44.45-0:45.70, rising at 3.5 m/s. Room 3's pages lift at 0:46.60. The line 18 card is removed, and two lower windows take answers. Boards: L15b (new), L15, L16, L18.
- **R7-13 the sweep**: answer windows go from luminance 0.10 to 0.65, with a halo three times their size, then settle. Boards: L20.
- **R7-14 the rewind**: each thread's lower end lifts and runs up to the base, its bright tip leading. Boards: L26 series.
- **R7-15 attention**: one motif everywhere, a row of five dots with arcs (widths 8, 6, 8, 7 px), in every stack layer and on the board. Boards: L31, L31b, L31c, L32.
- **R7-17 "river"**: a clear zone of the word's box plus one em, in which threads crossing it are culled whole. Boards: L40a, L40c, L40b, K13.
- **R7-18 the hero line**: the camera lags 3.5 % of the line's height so the glyphs clear the afterglow band. Board: L01.
- **R7-20 ghosting**: 64 eraser-ghost strokes on the board. A bug that drew them with the text size (em 210) is fixed.
- **R7-21**: rings of max(25, 38-13 x ramp) px; the window tint over 1.8 m; the line 38 family scaled 1.32/1.38/1.1 and moved nearer the window; the board stage alive from 1:52.3.
- **Added after the v4 measures (affects these boards; re-rendered)**: a soft dark glow round the cream words over the cloud's underside (the hero line, "hamburger", "river"), made of copies of the glyphs on three rings behind them, to bring them to 4.5:1 or more against the ring round the glyphs. Boards re-rendered for it: K01, K02, K13, L01, L01b, L02, L03a, L03b, L40a, L40c, L40b. The night-to-dusk palette over 1:17.9-1:20.55 follows the clock rather than the descent; L25d was re-rendered for it.

**Boards**
- 10 new: L08d 0:25.45, L10c 0:35.2, L15b 0:45.8, L25f 1:15.6, L25h 1:17.8, L25g 1:21.3, L29e 1:33.3, L34d 2:01.1, L35c 2:03.6, L36c 2:04.9.
- Retimed: L08 0:24.9, L08c 0:25.2, L10b 0:34.4, L25a 1:14.9, L25c 1:22.2, L29a 1:34.2, L29c 1:35.9, L29b 1:36.9, L35b 2:02.95, L36 2:05.2.
- Every board was looked at after its last render (K01-K13, L01-L40c on contact sheets; the region, rooms, board and Act 4 also at full size).

**Text size (em at 1080p, from the render logs)**
- Every must-read text that is being read on its board is at em 63 or more. Hero line 66-90, rooms 68.5, Spanish 65.6, strip 65 and up, board texts 68.9-70.0, message 103-111, river 89.7-111.
- These boards log em under 63 because the text is arriving or receding, not being read:
  - L27b: paper title 5.3, approaching; the title reaches 63 at 1:30.68, on "Need".
  - L29d, L29e: paper title 19-37, behind the dictionary as the lens widens.
  - L29c: board texts 29-30, as the board enters.
  - L29b: the first line is at 63.7 and the last at 62.7 at 1:36.90; all are over 63 from 1:36.95, and the sentence's read starts at 1:38.1.
  - L33a, L33b, L34: 13-48, as the board recedes after its read.

## Remaining problems

- **Board sentences cut at the left edge**: L31b and L31c show the board's sentences cut by the left frame edge (V3-23 not fixed). The layout of the stacks against the sentences, or the truck's start, has to change.
- **Stream inside the room**: on L33a the stream reads as a low band of short blocks.
- **Region and break**: the break valley is bowl-like on L25d and L25g, though translucent. There is a lighter ground square round the city on L25d, and the region's deck top is mostly plain beige.
- **Act 4 film edges**: on L35c and L36c the film's edges seen from below are straight.
- **Capsule overlap**: the overlap at 0:08.1 (V3-24, between L03a and L03b) is not addressed.
- **Stale stroke counts**: `render-log-all.json` has stale stroke counts for boards re-rendered after the full run; the partial logs hold the current values.
