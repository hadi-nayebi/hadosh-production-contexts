# Quadrillion animatic v5: notes (shot plan revision 8, boards rev 6 + the v5 fixes, voice v8 take 01)

**Files**
- `animatic.mp4`: v5. 2:25.4 (4,362 frames), 1280 x 720, 30 fps, H.264, AAC mono, 43.9 MB. Voice from film 1.600 s, as v4.
- `animatic.blend`: the edit in Blender's Video Sequencer (`scripts/animatic/build_animatic.py`), built from the 1,454 drawings in `frames/` (one every 0.1 s, each `timeline.world_at(t)` through `campath.cam_at(t)`) and the voice.
- `animatic-sheet.jpg` (1 fps, labelled) and `review/beats_01-05.jpg` (each line at its first word, middle and last word).
- `measurements.json`: every measure below (grid stillness, em, reveals, Otsu contrast, the reviewer's method, ring contrast, G8, G9, and v4's figures for comparison).
- `logs/`: `measure_v5.txt|json` (reviewer's method), `measure_v5_ring.txt|json` (ring contrast), `measure_report.txt` (grid stillness, em, reveals, Otsu), `camera_stop_v5.txt|json` (G8), `local_jump_v5.txt|json|jpg` (G9), `build.log`.
- `v4/`: animatic v4 kept whole.

**How to rebuild** (code in `studio/scripts/animatic/`, the world in `studio/scripts/boards/`)
- `python3.13 moving_boards.py --part P --of 3` draws missing frames; `--ranges 17.35-40,99-121` (new in v5) redraws only those film-time ranges. About 8 s a frame.
- `python3.13 build_animatic.py --render`, then `python3 measure_v5.py`, `python3 measure_v5.py ring`, `python3 measure_animatic.py`, `python3 review_frames.py sheet|beats|holds`.
- G8 / G9: `python3 anim_camera_stop.py ../../03-animatic/animatic.mp4 --out ../../03-animatic/logs/camera_stop_v5` and `anim_local_jump.py ... --out .../local_jump_v5` from `scripts/plan_checks/` (`--out` keeps the outputs inside `03-animatic/`).

## What changed from v4

### Revision 8, row by row (as drawn in boards rev 6 and now playing)
- **R8-1 to R8-6 (camera stops)**: the revision 8 camera (`campath.cam_at`, identical to `r8_camstop.cam8` outside the seams below). G8 on v5: **no stop, no uneased start** (v4: 13 stops, 4 uneased starts).
- **R8-7 Act 4's film**: the film is the seed's base spreading as a lobed disc; from below translucent honey in nested layers, from above a bright sheet. v5 also takes the rim line off the film seen from below and makes its heads and hanging lobes irregular and faint (fix 12).
- **R8-8 "cognitive"**: honey grows in the lights of every town; no cloud until 1:21.0; the valley condenses in place round the camera; this city is region land and lights above 2.4 km.
- **R8-9 rising words**: words drawn by their em (real words, word-shaped blocks, motes); the son's reply "Bus 12 / at 7:40." at window scale.
- **R8-10 window dive**: the room is drawn through the opening at every distance; the dive's largest whole-frame step is now 12.1 at 27 % of pixels (v4: 76-94 % of pixels).
- **R8-11 no halo**: no glyph copy, glow or shadow behind any text; the underside behind cream text is darkened in its clear zone. Every must-read text passes 4.5:1 against the ring round its glyphs without it (table below).
- **R8-12 the room's text**: two streams of real words into the stacks' bottom layers.
- **R8-13 lines 23-24**: shaded walls through the break, translucent region glow, soft gaps, natural coast.
- **R8-14 the board**: three eraser strokes after "cup"; nothing is cut by the frame edge (v4's board sentences at 2.6-4.4:1 where they crossed the edge are gone: English, French and the next-word sentence now 6.5-7.7:1 at their lowest).
- **R8-15 one-drawing pops**: sheets absorbed into the strip; the deck's light pattern goes with the tide's edge; capsules fit their pieces and flatten over 0.4 s.
- **R8-16 the rewind**: 1.25 s withdrawal on the plan's curve.
- **R8-17, R8-18, R8-19**: no bead outside a thread; dark facade column and soft parapet; smooth sky, the cliff's base as cloud, no grey blobs on the parapet.

### Found by the v5 measures, fixed in the world, then redrawn (all after boards rev 6; the boards were re-rendered with them)
1. **Camera seams** (`campath.SEAMS8`). A 30 fps scan of `cam_at` found jumps where segments hand over: pitch 0.6 deg at 0:34.8 (a 10 px vertical jump of the strip stack, a 64 % whole-frame step), x 1.37 m at 0:43.4 (C4's table ends short of C5's distance), an 870 m/s halt and a 140 m step in y at 1:18.3, z 9.4 m at 2:00.4, speed steps at 2:03.0, 2:03.9 and 2:05.5 (up to 1,350 -> 560 m/s in two frames) and 2:10.4, and the zoom starting at 15 mm/s in one frame at 1:25.0. Each is bridged by a quintic Hermite per channel matching position, velocity and acceleration at both ends (windows of 0.33-1.4 s, none holding a board's time). The scan now finds none.
2. **G8 stop 1:13.2-1:13.4** (8.8 px/s: the far lights reversed direction as the zoom ended and the pitch down built): the pitch turn at 1:11.8 carries -4 deg/s^2 (`A_TURN_C9`; keys unchanged). Slowest step there now 26 px/s.
3. **Whole-frame jump at 1:10.0** (97 % of pixels; G2's failure and G9's only whole-frame jump): the break's walls switched from shaded to lit as the camera rose through the deck top. Their shade now blends with the camera's height over the top +-400 m (`world.break_walls`), which also removes the switches at 1:22.5-1:23.1 and 1:24.2-1:24.8. The valley keeps its colours through 1:23.6 (it changed fill when its drawing mode changed).
4. **The rain vanished for two drawings at 1:06.9** (19 threads, then 0, between 324 and 294): the thread test's sight line met the base far past the deck's edge as the frame's top edge tilted through level (`world.thread_reads`).
5. **Rising words** (G9: dozens of words vanishing or appearing in one drawing): each word fades in over its first 0.32 s and is absorbed over its last 0.4 s (it vanished at 590 m and reappeared at 8 m); the size, distance and clear-zone culls are soft; real words, blocks and motes cross-fade (em 18-23 and 7-9 px). The word-shaped blocks are longer, with letter stems (mostly ascenders, never opposite each other): at film size v4's blocks read as small crosses or aeroplanes. The old town's streams keep their line count while thinning (a falling count re-spaced every line in one drawing) and cross-fade word-shape to words in the room.
6. **Town lights at region scale** (G9 1:15.5, 1:16.3): towns lit in an order re-sorted from each drawing's camera and appeared at full brightness; the order is now fixed (by apparent size from the camera at 1:16.5) and each town fades over 0.33 s of the growth; the routes between towns are fixed and drawn as bright as their dimmer town. Side effect: this city's own block lights show from the dozen onward (v4 dropped them whenever the city sat in the frame's lower band).
7. **Contrast**: the strip's code snippet `x = 42;` is set in FreeMonoBold (same advance; FreeMono's hairlines measured 3.4-4.1:1 in 44 of 167 frames, and v4 had 63 of 160 under 4.5, unreported); the board's honey writing is `TXT_HONEY` #6A481B (luminance 0.078) for the callout words and both "cup"s (callout "cup" 3.29 and callout sentence 4.38:1 before; now 7.07 and 5.70:1); the callout words turn honey over half their arc instead of in one drawing.
8. **Window texts**: the answers shrink onto their devices geometrically to 0.4 and are absorbed over 0.8 s (they shrank 1.7 x in one drawing and vanished at 0.15 scale); "Llego el martes." grows over 0.45 s from "Words" and rises out fading over 0.6 s (it left in one drawing; its full-size read is now 0:49.8-0:50.15); the son's reply grows over 0.64 s and shrinks over 0.8 s, held 1.2 s.
9. **The hero line's capsules**: "near", "me", "?" hand over to their capsules over 0.3 s (they switched in one drawing); "hamburger" over 0.3 s (was 0.2 s).
10. **The board**: the glint on "around attention" eases in and out (it switched on and off); each layer lights over 0.33 s.
11. **The cliff's lobes and lumps** shrink and fade with the deck's thickness below 40-60 m (they vanished in one drawing when the face reached 3 m at 0:13.7 and 2:05.7).
12. **Act 4's film from below**: no rim line, heads at 0.3 and irregular, hanging lobes irregular at 0.25 (with the rim and a regular row of heads it drew a saucer's crown).

## Measurements (on the final mp4; v4 from `v4/` and `plan_checks/out_rev8/`)

| measure | v4 | v5 |
|---|---|---|
| G8 camera stops / uneased starts | 13 / 4 | **0 / 0** (PASS); 8 of 1,453 steps under 10 px/s, never two in a row |
| G8 one-drawing lurches | 18 | 13, each explained below |
| G9 local events / whole-frame jumps | 198 / 0 | 185 / 0; every event looked at; none an unexplained pop of a subject |
| unchanged fraction u10, worst 2 s window | 0.77 (28 windows over 0.70) | 0.77 at 1:42.1, the erased board (39 over 0.70; none over 0.80) |
| grid stillness runs over 1 s (near-still / mostly unchanged) | none | none; longest 0.4 / 0.8 s; no jumps |
| whole-frame steps over 60 % of pixels | window dive 1:28.6-1:28.9 (76-94 %) | 0:35.7-0:35.9 (61-62 %), 2:11.4-2:11.6 (61-62 %): open, below |
| window dive, largest step | 17.7 at 87 % | 12.1 at 27 % |
| tide / "cognitive" / film, largest step | 10.1 at 33 % / 13.6 at 40 % / 6.7 at 23 % | 7.9 at 18 % / 10.4 at 32 % / 4.5 at 16 % |
| C3-C4 junction image speed | 60-120 px/s | 60-134 px/s |
| contrast against the ring round the glyphs (lowest) | measured with the halo: hero 4.88, river 5.88, strip 2.98 (63 frames under 4.5), board English 2.59, callout "cup" 3.39 | **no halo; 0 frames under 4.5**: hero 4.84, hamburger 4.84, river 4.58, board "cup" 5.76, callout sentence 5.70, callout "cup" 7.07, rooms 5.00-5.28, her answer 5.04, message 5.07, Spanish 5.29, son's reply 5.53, board sentences 6.50-7.71, strip 7.16, paper title 14.32 |
| em (1080p) while read | all 63+ | all 63+: hero 66.2-90.3, hamburger 64.6, rooms 68.5, Spanish 65.6, strip 65.0+, board 68.9-70.0, message 101-118, river 89.3-118, son's reply 85.0-93.5; under 63 only while arriving or receding (the paper title approaching, the board entering 1:35.4-1:36.9, the board receding from 1:52) |
| reveals | ok | "cup" first at 1:39.6 (none before 1:39.13); title em 63 at 1:30.68 inside "Need"; "river" first on "turn" (2:19.7); the Spanish visible only from 0:49.4 ("Words" 0:49.36) |

Stretches with u10 windows over 0.60: 0:07.0-0:09.7 (0.62), 0:47.5-0:53.3 (0.72, rooms 3-4), 1:36.8-1:45.3 (0.77, the board) and 1:46.2-1:51.1 (0.70), 2:14.1-2:16.8 (0.69), 2:17.3-2:20.1 (0.68).

**G8 lurches** (all continuous camera moves; the scan of `cam_at` finds no step anywhere): 0:01.8 (the crane up past the parapet), 0:07.0 (the hero line splitting: the tracker moves to the capsules), 0:10.2 and 0:12.4 (the pull-back over the sea; the truck north leaving its ease), 0:42.0 (C4's parapet crossing, R8-18), 1:14.4 (today's lights fading to the dozen: the tracked lights disappear), 1:57.3 (the pass out of the window reveal), 2:02.8 (the film growing from the seed), 2:11.0 and 2:13.7 (C14's roof crossing, R8-18), 2:19.7-2:20.2 (the end rise past the parapet).

**G9 named movers** (the classes of the 185 events): the rising words fading in and out on their paths, and the rooms' words passing near the lens; the hero line growing off her screen (1.16 x per drawing) and its capsules forming and flattening (0.3 / 0.4 s); the deck's top sinking past eye level (0:12.8-0:13.8) and its edges moving with the tilts (0:17-0:29) and the strip's copies lifting; beads on threads and the speech rings; the beads gathering into each answer (0.3 s) and the answers shrinking (0.8 s); the lease's pages lifting out of frame; roof and parapet crossings (0:42, 0:54, 2:11-2:14, 2:20-2:22); edges leaving the frame on fast camera moves (1:24.9-1:36: the window dive, the paper, the dictionary); the eraser and its strokes; the glint and the layers lighting (eased); this city's valley walls rising out of frame at 1:23.5-1:23.8; Act 4's film front spreading north out of frame and the swell's face rising (2:04.8-2:05.7); the characters' key poses (the old man's card at 0:50.2, the family's dish), which are animatic key poses, in-betweened in production.

## Looked at for misreads (frame by frame)
- **"cognitive"**: the honey grows inside the town lights as points (1:19.4-1:21), never one bright point and no eruption. But from 1:21.5 to 1:22.6 the forming valley reads as a hole in a beige plateau with a bright rim, seen from inside: a viewer could read a crater, and its pale rim heads read as scattered scales rather than cumulus (open).
- **Words**: real words read as words; the 8-20 px blocks now read as small lines of text; no ships or hooks. The old town's streams outside the 2017 office (1:56-1:58) are dense bands of word-shapes and still read partly as white streaks.
- **Act 4's sheet**: from 2:03.0 to 2:04.6, seen from under its height and outside it, the disc is an ellipse in the sky with the seed's head in the middle. Without the rim line and with broken heads it reads as a hazy cloud layer from 2:04.0, but at 2:03.0-2:03.6, while it is small, it still reads as a saucer with a dome (open). From above at the vantage (2:05-2:07) the sheet over the coast reads as a flat honey plateau or tray, the swell's face a white band (open).
- **The window dive**: no dissolve; the room is in the opening at every distance.
- **The region**: the hill gaps read as dark pits or bowls (1:13-1:15), and the town halos as soft bubbles.

## Remaining problems
1. **Two whole-frame steps of 61-62 % of pixels** (G2 limit 60 %): the C4 push into the strip stack at 0:35.7-0:35.9 (continuous, the plan's 2.2 s ease-in; the bold code strokes add about 2 % of changing pixels to v4's 59-60 %) and C14's roof crossing at 2:11.4-2:11.6 (R8-18 accepted 1,661 px/s). Both are continuous camera moves; meeting 60 % needs a slower push or crossing in the plan.
2. **Act 4's film from below is an ellipse in the sky** (a saucer while small, 2:03.0-2:03.6) and **a plateau or tray from above** (2:05-2:07): the camera is outside and below the disc. Only a camera under the disc (a ceiling) or a plan change removes the shape.
3. **The forming valley at 1:21.5-1:22.6 can read as a crater** from inside.
4. **The hill gaps read as pits** at region scale; **the town halos as bubbles**.
5. **The clear zone round the hero line** shows near the horizon (0:02-0:03) as a soft darker patch (boards rev 6, unchanged).
6. **Stillness**: the erased board (1:36.8-1:51.1) and the closing rooms (2:14-2:20) are the stillest stretches (u10 0.68-0.77, under the 0.80 limit).
7. **The camera seams change the plan's camera** in nine short windows (listed above), and the C9 turn now carries an acceleration; the plan's own check scripts (`r8_camstop.py`) do not have them. The director should take `campath.SEAMS8` and `A_TURN_C9` into the plan.
8. **Character poses switch in one drawing** (key poses; production in-betweens them).
9. **Thin contrast margins**: the hero line and "hamburger" 4.84:1, "river" 4.58:1.
