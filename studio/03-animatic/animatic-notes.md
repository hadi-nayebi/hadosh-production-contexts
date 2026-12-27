# Quadrillion animatic v4: notes (shot plan revision 7, boards rev 5, voice v8 take 01)

**Files**
- `animatic.mp4`: v4. 2:25.4 (4,362 frames), 1280 x 720, 30 fps, H.264, AAC mono. 46.9 MB. Voice from film 1.600 s, as v3.
- `animatic.blend`: the edit in Blender's Video Sequencer, built by `scripts/animatic/build_animatic.py` from the 1,454 drawings in `frames/` (one every 0.1 s, each the one world at that time, 1536 x 960 with the 1280 x 720 film frame inside) and the voice.
- `animatic-sheet.jpg`: 1 fps contact sheet labelled with time and line. `review/beats_01-05.jpg`: each line at its first word, middle and last word.
- `logs/measure_v4.txt|json`: the rules reviewer's method (unchanged fraction, whole-frame steps, phase speed). `logs/measure_v4_ring.txt|json`: contrast against the ring round the glyphs. `logs/measure_report.txt` (and `measurements.json`): grid stillness, jump test, em, reveals, Otsu contrast for every must-read text.
- `v3/`: animatic v3 kept whole (mp4, blend, sheet, notes, measurements, review, logs), moved with `git mv` (the renames are staged; nothing committed).

**How to rebuild** (code in `studio/scripts/animatic/`; the world in `studio/scripts/boards/`)
- `python3.13 moving_boards.py --part P --of 3 [--t0 A --t1 B --redo]` draws frames (three parts in parallel; skips existing frames unless `--redo`). About 7 s a frame.
- `python3.13 build_animatic.py --render` cuts and renders the mp4 (about 1 min).
- `python3 measure_v4.py`, `python3 measure_v4.py ring`, `python3 measure_animatic.py > ../../03-animatic/logs/measure_report.txt`, `python3 review_frames.py sheet|beats`.

## What changed from v3 (each revision 7 row, as it now plays)

- **R7-1 the newborn cloud (V3-01, read as a mushroom cloud)**: no column and no cap. Honey motes, 6-14 px, leave the roof and two windows of the 2017 building and drift up-wind, never a column. They gather into a flat-based cumulus wider than tall, up and right of the building in open sky, 118 px or more above the horizon, and thin to none by 2:00. Looked at frame by frame over 1:57-2:03: it reads as a small cloud forming, not smoke or an explosion, and nothing rises from the power plant toward it.
- **R7-2 the film (V3-02, read as a wipe)**: the camera stays under the film's height (under 360 m). The film's lit front grows out from the seed (`film_extent`), seen from below as a ceiling over the roofs with its front edge in the upper frame and the city below throughout. The camera climbs over the sea to meet it at the cliff line. Largest step over 2:02.8-2:03.6: 6.7 at 23 % of pixels (v3: steps of 15-26).
- **R7-3 the paper (V3-03, dive-halt-whip)**: one continuous move. It brakes onto the title (em 63 at 1:30.68, inside "Need"), then the lens widens and backs off along the line of sight to the open English-Russian dictionary beside the paper (thumb tabs, running head C, real entries), and glides over the reading table to the board. No hold and no whip: where the measure is reliable, phase speed over 1:30.6-1:38.0 is never 0 and never above 720 px/s.
- **R7-4 the plume**: blown by a SW wind and kept under 270 m, so it stays below the deck in every frame of line 22.
- **R7-5 the C3-C4 junction (V3-05, a halt)**: C3's truck south now runs to 0:38.6, and C4's push starts at 0:34.8 with a 2.2 s ease-in. Image speed is 60-120 px/s over 0:33.5-0:35.3 (v3: 0-5 px/s), then the push accelerates into the strip stack.
- **R7-6 the two time shifts (V3-06, read as fades)**: on "the industrial revolution" the honey layer draws back from the limb as a tide (largest step 10.1 at 33 %; v3: 86-90 % of pixels per step). On "cognitive" honey points bloom inside the town lights and the glow builds in place round them (largest step 13.6 at 40 %; the v3 veil was 81-86 %). The descent's night-to-dusk palette change now follows the clock over 1:17.9-1:20.55 instead of the 1.6 s fall from 20 km to 4 km. That fall had caused a whole-frame brightening at 1:19.2 (77 % of pixels) in the first v4 cut.
- **R7-7 the night land (V3-07)**: relief, seven rivers, the coast line, strings of light along coasts and rivers, and towns as clusters. Worst u10 0.39 (v3 0.80).
- **R7-8 the stream inside the room**: short word-blocks arc low under the board's edge into the bottom layers of the two stacks. Only partly met; see remaining problems.
- **R7-9 the region view**: the bay, towns every 3-5 km along the bent shore, and gap floors with ridges, roads and hamlets, lit only where they can be seen. Worst u10 0.35.
- **R7-10 "about a tenth"**: C3's rise and tilt back now run over 0:21.8-0:25.3, so the whole wall and the strip at its foot are in frame on the words.
- **R7-11 "A voice"**: she lifts her phone at 0:44.25; three rings leave her window opening, one every 0.25 s over 0:44.45-0:45.70; "Running late." is whole at 46.41.
- **R7-12 the summary**: the lease's pages lift at 46.60, and the summary is whole at 48.75, before "summary" ends.
- **R7-13 the sweep**: on "answered" a front of light crosses the city in 1.0 s, each answer window a white point with a halo.
- **R7-14 the rewind**: each thread's bright tip climbs its thread to the base. The bead phase is continuous through the reversal; the v4 measure found a phase jump at 1:23.67 and it was removed.
- **R7-15 attention**: one look everywhere, a row of five dots with honey arcs, in every layer of the stacks and on the board.
- **R7-16 the window dive and the braking**: the descent is governed at 1.4/s and brakes from 1:29.87 over 1.6 s to 5 %, reaching 150 mm at the title.
- **R7-17 "river"**: a clear zone (its box plus one em) with no thread, bead or rising word. New in v4, a soft dark glow round its glyphs (below).
- **R7-18 the hero line over the afterglow band**: the camera lags 3.5 % of the line's height so the glyphs clear the band, and the line now has the glow too. Ring contrast is 6.0-6.6:1 over 0:01.9-0:03.2 (v3: 2.73:1 at 0:02.3). From its first frame (0:00.6, lifting off her screen) to 0:01.0 it sits on the dark window interior.
- **R7-19**: no card rises out of room 3. Line 18's jobs are new threads on the roof and the two lower windows answering.
- **R7-20 ghosting and stillness**: the board carries 64 strokes of eraser ghosting; the board stretch's worst u10 is 0.73 (v3: 0.83 there).
- **R7-21**: the end rise, the Spanish read (em 65.6), rings of max(25, 38-13 x ramp) px, the tint over 1.8 m, and larger seated figures (185-212 px) nearer the window.

**New in v4 beyond the rows (found by the v4 measures, then looked at)**
- **A soft dark glow round the cream words** that cross the cloud's textured honey underside (the hero line, "hamburger", "river"). It is made of copies of the glyphs drawn behind them on three rings (0.05, 0.10 and 0.16 em, 16 directions, alpha falling outward; `gpdraw.Canvas.text(halo=...)`, `timeline.HALO`). Before it, the ring round the glyphs measured 3.7:1 (hero line at 0:06.4) and 4.15:1 ("river" at 2:23.2); after it the minimums are 4.88:1 and 5.88:1. At film size it reads as a soft shadow, not an outline or a box.
- **The strip's measure** is logged only once its cap height is revealed. Before that the row is still filling from the cliff's foot and can't be read; the measure had been logging its box over the unrevealed row from 0:17.4.

## Measurements (reviewer's method, on the final mp4)

| measure | v3 | v4 |
|---|---|---|
| unchanged fraction u10, worst 2 s window | 0.83 | 0.77 at 2:17.8 (28 windows over 0.70, of 1,424) |
| night land 1:14-1:19.5, worst u10 | 0.80 | 0.39 |
| region view, worst u10 | | 0.35 |
| Act 4 2:00-2:08, worst u10 | | 0.36 |
| tide ("industrial"), largest step | fade, 86-90 % of pixels | 10.1 at 33 % |
| "cognitive", largest step | veil, 81-86 % | 13.6 at 40 % |
| film, largest step | wipe, steps 15-26 | 6.7 at 23 % |
| C3-C4 junction image speed | 0-5 px/s | 60-120 px/s, then the push |
| whole-frame steps over 60 % of pixels | several | only the window dive, 1:28.6-1:28.9 (76-94 %) |
| grid stillness (near-still or mostly unchanged runs over 1 s) | | none; longest near-still 0.3 s; no jumps |
| hero line, ring contrast | 2.73:1 at 0:02.3 | min 4.88:1 (0:07.1); 0 of 63 frames under 4.5 |
| "river", ring contrast | 3.22:1 | min 5.88:1; 0 of 57 frames under 4.5 |

Stretches with u10 windows over 0.60:
- 0:24.1-0:26.3 (0.64, the strip and the band of light)
- 0:47.5-0:53.4 (0.73, rooms 3-4)
- 1:36.8-1:45.6 (0.73, the board) and 1:46.4-1:52.1 (0.69)
- 2:14.0-2:16.7 (0.73) and 2:17.0-2:20.3 (0.77, the two windows and the message)

**Reveals**: "cup" is first measured at 1:39.6 (nothing before "next word" at 1:39.13). The title reaches em 63 at 1:30.68, inside "Need" (1:30.53-1:30.69), and stays at em 72-75 through 1:31.6. "river" appears first on "turn" at 2:19.7, at em 111 (minimum 89.3).

**Size**: every must-read text is at em 63 or more over its read.

| text | em (px) |
|---|---|
| hero line | 66.2-90.3 |
| hamburger | 64.6 |
| her answer and the rooms | 68.5 |
| Spanish | 65.6 |
| strip | 65.0 and up |
| board texts | 68.9-70.0 while read; below 63 only as the board recedes after its read, 1:52-1:57 |
| message | 103-111 |

**Contrast**:
- **Otsu** (every logged frame with em 63 or more): every text is 4.9:1 or more (river 4.92, hamburger 6.55, hero line 6.06, rooms 5.6, message 5.7, board 5.6-11.6, strip 6.35, paper title 14.8).
- **Against the ring round the glyphs**: the hero line, river, rooms, Spanish, message, paper title, hamburger and "cup" are 4.5:1 or more in every frame. The board's sentences dip under 4.5:1 in 18 frames (remaining problem 1).

## Remaining problems (open, for the next round)

1. **The left frame edge cuts the board's sentences** as the camera trucks along the board (1:41-1:47, boards L31b and L31c; V3-23 is not fixed). The ring contrast dips to 2.6-4.4:1 in 18 frames (1:44.4-1:45.1, 1:46.8-1:47.3 and 1:49.9-1:50.0), where the text's box crosses the frame edge and the desk corner or the stacks' ghosting enters the ring. Fixing it needs either a board layout (`sets.py`) with room for the sentences left of the stacks, or a later start to the camera's truck; both touch the plan.
2. **The window dive, 1:28.6-1:28.9**, is still a whole-frame change (steps of 14-18 at 76-94 % of pixels) as the camera passes through the window at the governed 1.4/s. R7-16 accepted this speed.
3. **The widening, 1:32.3-1:36.8**, has large continuous steps (14-26 mean, 20-41 % of pixels) during the zoom-out and glide. Phase correlation is unreliable during the zoom (response under 0.1), so its speed isn't proven against the one-third-of-frame rule.
4. **The C4 push into the strip stack, 0:35.5-0:38.5**, reaches steps of 35-39 at 59-60 % of pixels as it accelerates (the plan's 2.2 s ease-in). It is continuous, but right at the limit of the whole-frame test.
5. **Stillness**: the rooms (0:47.5-0:53.4) and the closing windows (2:14-2:20.3) are the stillest stretches, at u10 0.73-0.77.
6. **The stream inside the room** still reads as a low horizontal band of short blocks rather than lines arriving (R7-8 only partly met).
7. **The break valley and the region**: from 2-5 km (1:20.5-1:22) the break valley still reads as a bowl, though it is translucent and deck-coloured. A lighter ground square shows round the city over 1:19-1:21, and the region's deck top is mostly plain beige with faint lights.
8. **Act 4's film** shows straight trapezoid edges seen from below (2:03.5-2:04.5), and the town halos read slightly as bubbles.
9. **"river"'s underside mist cap** (the second half of R7-17) isn't drawn; only the cull of threads and words is.
10. **The capsule overlap at 0:08.1** (V3-24) is not addressed.
11. **The end rise's roof crossing** measures up to 849 px/s by phase correlation (at 2:20.0).
