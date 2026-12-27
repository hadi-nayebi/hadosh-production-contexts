# Quadrillion animatic v3: notes (shot plan revision 6, boards rev 4, voice v8 take 01)

**Files**
- `animatic.mp4`: v3. 2:25.4 (4,362 frames), 1280 × 720, 30 fps, H.264 High (CRF 18, a key frame exactly every second: 146 keys, no scene-cut keys), AAC-LC mono 48 kHz, moov first (byte 36). 43.8 MB. The voice starts at film 1.600 s (frame 48); the first word measures at 1.737 s in the mp4 ("Did" is at 0:01.73 on the film clock).
- `animatic.blend`: the edit in Blender's Video Sequencer (scene `animatic`, frames 0-4361 = film frames): 81 image strips (K01 and the 80 line boards, channels 1-2), fade to black 2:24.4-2:25.4 (channel 6), the voice (channel 8), muted reviewer labels (channel 7, not rendered).
- `animatic-sheet.jpg`: 1 fps contact sheet, labelled with film time and the line being spoken. `review/beats_01-05.jpg`: every line at its first word, middle and last word.
- `measurements.json` and `logs/measure_report.txt`: the measured checks below. `logs/measures_v3_*.json`: measured text at 341 sampled times. `logs/grid_v3.npz`: the reviewer's grid metric per 0.1 s.
- `frames/`: the 1,454 moving-board frames (223 MB, JPEG 92, 1536 × 960 with the 1280 × 720 film frame inside) and their render logs.
- `v2/`: the previous cut kept as it was (`animatic-v2.mp4`, `animatic-v2.blend`, `animatic-sheet-v2.jpg`, `review/`, `logs/`, `measurements-v2.json`, `animatic-notes-v2.md`). `v1/` as before.
- Scripts: `studio/scripts/animatic/` (`moving_boards.py`, `build_animatic.py`, `review_frames.py`, `measure_pass.py`, `measure_animatic.py`, `preview.py`).

## What changed from v2

- **Shot plan revision 6 throughout** (boards rev 4; see `02-boards/boards-notes.md` for the world changes). Every frame is still `timeline.world_at(t)` through `campath.cam_at(t)`, the one world and the one camera; no dissolves, no cuts.
- **The revision 6 fixes, checked in the frames** (film times; evidence in the sheet and the beats sheets):

| Row | What the animatic now shows | Checked at |
|---|---|---|
| R6-1 | After the swell the camera trucks north and comes down over the coast: the city and its rising sheets fill the lower half, the strip builds at the frame centre (its text revealed from the foot up as the band fills, 0:17.4-0:24.3), the face's columns slide sideways. Grid metric: 16 of 16 cells active in every 0.5 s step 0:17.5-0:22.5, never fewer than 11 to 0:27.6 (v2: at most 4 cells, near-still 0:16.6-0:26.2) | 0:18-0:27 |
| R6-2 | The new row: a novel's first line, a recipe, code, a headline, a forum post with Arabic, Chinese, Cyrillic, Greek, Devanagari | 0:20-0:24, 0:36-0:38 |
| R6-3 | The glint runs along the strip's top edge, near the centre on "tenth", leaving its tidemark | 0:25.4 |
| R6-4 | The 2024 film is a bright honey sheet across the width while the deck is 2.4 m thick; no frame where it vanishes. The reviewer's R2-02 jumps at 0:13.55 and 0:14.25 are gone (no jump flagged) | 0:13.4-0:16.3 |
| R6-5 | Act 4's film spreads east as an opaque honey sheet with a light leading edge, then swells side-on; R2-03's jumps at 2:05.15 and 2:05.35 are gone. See problem 3 for the sweep at 2:03.0 | 2:02.6-2:07 |
| R6-6 | The rewind: the far wall slumps, the rain lifts back up its threads, the film clears and one thread is left; the camera slows through it | 1:23.6-1:25.4 |
| R6-7 | Honey points in the blue clusters, the deck returning as a honey glow, the old town's blue street lights with honey windows under the far wall | 1:19.4-1:23.6 |
| R6-8, R6-9 | The station in frame, lit and smoking 1:01.5-1:07.6; the rain dims at 1:00.9, the corridors pulse and the blocks light outward, the rain returns and warms them on "the token stream" | 1:00.9-1:07.6 |
| R6-10 | Sound-rings from the near facades' windows (line 19); the cream sweep across the city (line 20) | 0:54-0:58 |
| R6-11 | Gaps in the deck show as dark soft patches toward the horizon | 1:10.7-1:12 |
| R6-12 | "Running late." whole on "text" (0:46.4); room 3's summary after the pages lift on "a long document"; room 4's beads gather and "I arrive on Tuesday." is whole inside "another" | 0:44-0:52 |
| R6-13 | Dictionaries round the paper and on the table; bare desk no longer opens line 29. See problem 1 for the first second of the rise | 1:32.6-1:35.4 |
| R6-14 | The attention motif first on an erased patch, the stacks drawn round it, the glint on "around attention" | 1:42.5-1:45.0 |
| R6-15 | The neighbours' text pours in along the facade and through both windows, dense, never crossing | 1:53-1:58 |
| R6-16 | The column of honey light from the roof, the seed born on it, a billowed cumulus straight above the building, its base well above the horizon | 1:57.5-2:02.8 |
| R6-17 | Two windows (hers and the family's); the son's reply lifts on "use it"; the dish passed on "live through it" | 2:14.5-2:16.3 |
| R6-18, R6-20 | "river" sits right of the opening over the shaded facade, rises up the facade and on to the aerial on C1's curve (no whip) | 2:19.7-2:24 |
| R6-19 | No rising-word dashes inside the hero line's box while it rises, rests and splits | 0:00.9-0:09.3 |
| R6-21 | The gate now measures the reviewer's way (see "Measured") | |
| R6-22 | Lobes and glow pockets on the underside, columns on the face, grain on the desk and table | throughout |

- **Two pops found in v3's first build and fixed** (board world, `scripts/boards/sets.py`, `window_2017_close`). In both, the camera crossing between the outdoor set and the window close-up changed the whole frame in one 0.1 s step.
  - 1:28.45 (the descent into the 2017 window, 10 fps step 27.4 against a local median of 8.9, 59 % of pixels): the window jumped from the exterior's lit glow to the room. Now the close-up starts with the same glow on the glass and clears it to the room over the next 4 m of the descent (to 1:29.1).
  - 1:53.65 (pulling back out of the office, step 14.5 against 5.3, 75 % of pixels): the honey tint on the glass covered the frame in one step. It now grows in over the camera's first 0.6 m outside the glass (to about 1:54.4).
  - The 55 frames drawn by that set (1:28.5-1:30.1, 1:53.5-1:57.2) were redrawn (`logs/frames_redrawn_window_close.json`), and the boards were rebuilt after it (see `02-boards/boards-notes.md`).

## How it was made
- `moving_boards.py --fps 10 --part P --of 4`: 1,454 frames (every 3rd film frame) in 4 Blender processes, about 3 s (office) to 14 s (city with full rain) per frame. The run was cut off at 733 frames. All 733 were checked and kept: every one is a complete JPEG, drawn after the last change to the board world's code (21:17:41 on Dec 26). The other 721 rendered in a resumed run (22.5 min). The resumed run now shares out only the frames still to draw, and it writes each frame's log line as it goes, so a cut loses nothing. No draw failed. The 733 frames' JSON logs were lost in the cut; their text logs show no failure.
- `build_animatic.py --render`: Blender renders the edit to a near-lossless intermediate; ffmpeg re-encodes it to the delivery spec (about 2 min).
- `measure_pass.py`: the world built (no render) at 341 times (every 0.5 s, every 0.1 s around the reveals), each must-read text's em and box. `measure_animatic.py` runs every check. Its contrast check now also covers the strip, the hamburger, the Spanish and every board text.

## Measured

- **Stillness, the reviewer's method** (`review-rules-v2.md`). Method: the mp4 decoded to 320 × 180 grey, the 10 fps drawing sequence, change measured over 0.5 s. A step is near-still when the whole frame changes under 4 % and at most one grid row is active, and mostly unchanged when fewer than 8 of the 16 grid cells are active.
  - **Pass: no run over 2 s of either kind.** The longest near-still run is 0.3 s and the longest mostly-unchanged run 0.7 s; no run of either kind is over 1 s.
  - 58 of 1,449 steps are mostly unchanged, all in runs under 1 s.
  - Mean active cells: 13.8 of 16. v2's frozen wall had at most 4 for 9.6 s.
  - The stillest lines are 14-17 (mean 7.7-8.5 cells: the facade holds while the windows change) and 30-31 (8.1-10.2: the board). See problem 5.
- **Stillness, v2's metric** (share of pixels changing more than 6 levels per 0.1 s): no run under 1 % or under 3 % longer than 2 s (v2: 0:16.0-0:25.8 and 0:33.2-0:35.5 under 3 %). Median 18.7 % (v2 11.4 %). The stillest 2 s window averages 3.3 % (2:14.2; v2 0.68 %).
- **Single-step jumps** (10 fps step above 6 and above 2.5 × the local median, with more than 30 % of pixels changing). v2's jumps at 0:13.55, 0:14.25, 2:05.15 and 2:05.35 are gone, and so are v3's own two (fixed above). **Still flagged: three events, all of the plan's camera or timing, not the drawing:**
  - 1:14.9-1:15.3: the honey layer fading off Earth on "the industrial revolution" (1.2 s, 74.63-75.83). Five steps in a row, each step 12-24 against 4.4, 87-90 % of pixels. It is a continuous whole-frame fade, not a pop, but it is fast (problem 4).
  - 1:32.57: the rise from the paper (step 37.0 against 13.5, 42 %), problem 1.
  - 2:03.07 and 2:03.17: the film's front sweeping under the camera (25.6 and 22.9 against 3.9 and 3.3, 37 % and 31 %), problem 3.
- **Every line's picture while its words are spoken**: 38 of 40 lines 100 %. Line 3 70 % (by plan the line comes to rest on "word", 0:07.28, so its first 0.6 s shows the end of the rise); line 16 99 %.
- **Reveals**:
  - "cup": the blank stays empty until "next word". Nothing is measured before 1:39.13, and the word is first measured whole at 1:39.6.
  - The paper title reaches em 63 at **1:30.62**, inside "Need" (1:30.53-1:30.69; plan: 1:30.60), and holds 64.6-66.4 after.
  - "river" is read inside the message until "turn" (2:19.66) and lifts from 2:19.7 on the 0.1 s grid.
- **em of must-read text** (at least 63 px on 1080p while it is to be read):
  - hero line 66.3-90.3; hamburger at rest 64.6-65.5
  - strip 64.8-69.2 from its first read (up to 166 as the camera nears for line 11)
  - her answer and rooms 2-4 68.5; Spanish 65.6
  - paper title 63-66.4 from 1:30.62
  - board sentences 67-70.6 and "cup" 68.3 while read (1:35.4-1:52); callout "cup" and sentence 69.3
  - message 105.6-111.1; river 89.3-111.1
  - Lower values in the log are text before its read (the title at 1:28.5) or after it (the board receding from 1:52, em 14.5 at 1:57).
- **Contrast** (WCAG, from the frames inside each measured box while em ≥ 63; text at its stroke core against the box's ground). All pass 4.5:1:
  - hero line 5.11:1 minimum (median 5.39); hamburger 5.11:1
  - strip 6.49:1 minimum from its first read at 0:19.5 (median 8.8). From 0:17.5 to 0:19.0 it reads 1.4:1, because the band is still filling and the glyphs are mostly hidden; line 7 starts after that.
  - her answer and rooms 2-4 5.62:1; Spanish 8.10:1
  - paper title 14.8:1; board sentences 11.5:1; board "cup" 6.56:1; callout sentence 5.63:1; callout "cup" 7.36:1
  - message 5.73:1; **river 4.69:1 minimum** (2:21.0, median 5.24; v2 4.08:1)
- Narration: the same take; longest gaps 0.88 s (0:38.60), 0.86 s (1:23.61), 0.85 s (1:59.56), all act breaks.

## Remaining problems

1. **The rise from the paper is abstract and rushed for about a second (1:32.2-1:33.5).** C11 starts 0.375 m above the desk at 150 mm, so the first second of the rise fills the frame with flat beige and brown shapes: the paper's edge, the desk, a dictionary page seen a few cm wide. They slide at roughly 1,300-1,900 px/s (1080p), with one flagged jump at 1:32.57. The paper's title leaves the frame at about 1:32.65, so R2-10 ("the paper slides off in 0.5 s") is only half answered. From 1:33.6 the dictionaries read as books. The fix is in the camera (C11's start height, lens or rise curve in `plan_checks`), not in the drawing.
2. **Fast close-up pass in the window descent (1:28.4-1:29.1).** The pop is fixed, but the camera crosses the last metres to the window at about 8 m/s at 140 mm, so the step differences stay 12-19 per 0.1 s; it reads as a fast dive.
3. **Act 4's film covers the frame in about 0.3 s (2:02.9-2:03.2).** The camera is above the sheet's altitude, so as the front eases east it passes under the camera and sweeps across the whole frame. The city and the newborn cloud are gone in three drawings, and from 2:03.2 to 2:05.8 the frame is the film's top surface only. R6-5's sheet with its threads hanging to the roofs is seen only for the first instants. The plan's camera height or the front's path needs to keep the front in frame.
4. **The fade to the industrial age (1:14.6-1:15.8)** takes the whole frame from dusk tan to night in 1.2 s, as planned (`cover_alpha`, 74.63-75.83). It is continuous, but it reads as a dissolve. A longer fade, or one that moves across the land, would read as time passing.
5. **Lines 14-17 and 30-31 hover near "mostly unchanged"**: a mean of 7.7-10 active cells of 16, with dips under 8 lasting up to 0.7 s. Only the windows or the board change while the facade or the wall holds. They pass the gate, but they are the stillest stretches.
6. **The stream of text into the 2017 room (1:53-1:58)** is dense and correct by count, but inside the room its cream lines read as horizontal streaks across the board rather than lines of text.
7. **Region views (1:13-1:23) are still schematic**: flat land, the lakes as dark flat shapes, the gaps as dark ellipses.
8. **Figures** are seated puppets. Their actions (phone, dish) are pose changes, legible only at the window scale of 2:14-2:16.
9. **The 10 fps drawing rate** is an animatic artefact (the reviewer does not count it); fast moves (problems 1-3) step visibly because of it.
