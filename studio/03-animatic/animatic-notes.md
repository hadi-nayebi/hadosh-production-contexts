# Quadrillion animatic v2: notes (shot plan revision 5, boards rev 3, voice v8 take 01)

**Files**
- `animatic.mp4`: v2. 2:25.4 (4,362 frames), 1280 × 720, 30 fps, H.264 High (CRF 18, a key frame exactly every second: 146 keys, no scene-cut keys), AAC-LC mono 48 kHz, moov first. 43.8 MB.
- `animatic.blend`: the edit in Blender's Video Sequencer (scene `animatic`, frames 0-4361 = film frames).
- `animatic-sheet.jpg`: 1 fps contact sheet, labelled with film time and the line being spoken. `review/beats_01-05.jpg`: every line at its first word, middle and last word.
- `measurements.json` and `logs/measure_report.txt`: the measured checks below. `logs/measures_v2_*.json`: measured text per sample.
- `frames/`: the 1,454 moving-board frames (219 MB) and their render logs.
- `v1/`: the previous cut kept as it was (`animatic-v1.mp4`, `animatic-sheet-v1.jpg`, `review/`, `animatic-notes-v1.md`).
- Scripts: `studio/scripts/animatic/` (`moving_boards.py`, `build_animatic.py`, `review_frames.py`, `measure_pass.py`, `measure_animatic.py`).

## What changed from v1

- **One world, not a board per stretch.** v1 drew each stretch of film with its own board's draw function, so neighbouring boards disagreed (the hero line in three places across lines 2-3, a city with no dormer row, a still L25a) and 0.4 s dissolves hid the seams. v2 draws every 0.1 s with `timeline.world_at(t)`, the same function every board is a still of, through `campath.cam_at(t)`. Every character moves on its own clock, the camera is the one continuous move of §3, and a board change is only a change of label: there are **no dissolves** (the VSE has one strip per board, a straight cut between two frames 0.1 s apart of the same picture).
- **Shot plan revision 5** throughout (see `02-boards/boards-notes.md`): the new cameras, her 6-storey block with rooms 2-4 on the top floor, the power station at (+0.30, −0.75) km, the strip of real public text, Earth at night, the rewind, the R5-25 drawing rules.
- v1's problems 1-11, as they stand now: (1) the band of light climbs 0:25.9-0:27.5, the edge brightens and the first copy lifts on "again" (0:28.11), so 0:26.1-0:28.4 now moves, but 0:16-0:26 is still close to still (problem 1); (2) the re-flow starts from the centred layout and the lines never cross; (3) line 29 opens over the desk, see problem 3; (4) line 34 opens on the facade with the casements in view; (6) her block is the same building in the city; (7) one hero line from rise to rest to split; (8) Earth at night moves (cities, growth, honey points); (9) the tidemark is deep honey (4.0:1) with a glint travelling along it; (10) the underside is soft lobes and the cliff a cumulus face.

## How it was made
- `moving_boards.py --fps 10 --part P --of 4`: 1,454 frames (every 3rd film frame), 4 parallel Blender processes, 1536 × 960 Workbench renders (the film frame lands at exactly 1280 × 720). About 4 s (office) to 14 s (city with full rain) per frame; about 85 min wall in two runs (the first was restarted at 1:01 after code fixes, existing frames kept). No draw failed.
- `build_animatic.py --render`: one image strip per board (67 strips, channels 1-2), fade to black 2:24.4-2:25.4 (channel 6), the voice at frame 48 (film 1.600 s; the first word measures at 1.736 s in the mp4), muted reviewer labels on channel 7 (not rendered). Blender renders a near-lossless intermediate; ffmpeg re-encodes it to the delivery spec. 2 min 20 s.
- `measure_pass.py`: builds the world (no render) at 341 sampled times (every 0.5 s, and every 0.1 s around the reveals) and records each must-read text's em and box. `measure_animatic.py` runs the checks.

## Measured

- **Stillness** (mp4 at 10 fps, 320 × 180 grey, share of pixels changing more than 6 levels per 0.1 s): no run of consecutive steps under 1 % longer than 2 s (pass). Median 11.4 % per 0.1 s; 80 of 1,453 steps under 1 %. Runs under 3 % longer than 2 s: 0:16.0-0:25.8 (mean 1.18 %) and 0:33.2-0:35.5 (mean 1.64 %). Sliding 2 s windows whose average is under 1 %: 0:16.1-0:19.6 (lowest 0.68 %) and 0:23.2-0:26.1 (0.81 %). See problem 1.
- **Every line's picture while its words are spoken** (schedule against the v8 line times): 37 of 40 lines 100 %. Line 3 (0:06.68-0:08.67) 70 %: the line arrives at rest on "word" (0:07.28) per plan, so its first 0.6 s shows the end of the rise; line 16 99 %, line 22 95 % (the electron stream starts on its own words, 1:01.64). The beats sheets confirm the picture serves each line except problem 3.
- **Reveals**: "cup": the blank is empty to 1:39.13; a single bead falls into it from 1:39.13 and "cup" is complete at 1:39.6 (frames 1:38.8 blank, 1:39.2 bead, 1:39.5 "cup"). The paper title reaches em 63 at 1:30.67, inside "Need" (1:30.53-1:30.69; plan B4 says from 1:30.65), 64.9 at 1:31.0. "river" stays inside the message until "turn" and is lifted out from 2:19.66 (frame 2:19.5 whole message, 2:19.7 "river" rising).
- **em of must-read text** (≥ 63 px on 1080p, while it is to be read): hero line 66.3-90.3; hamburger at rest 64.6-65.5; strip 64.7 (up to 161 as the camera nears); her answer and rooms 2-4 68.5; Spanish 65.6; paper title 63.6-64.9 from 1:30.67; board sentences 67.4-70.4; "cup" 68.3; callout "cup" 69.3; message 74.2-92.6; river 89.3-92.5. Lower values in the logs are text before its read (the title at 1:28.5) or after it (the board receding through 1:57).
- **Contrast** (WCAG, from the frames inside each measured box, while em ≥ 63; the text read at its stroke core against the box's ground): hero line 5.11:1 minimum (median 5.39), her answer and rooms 2-4 5.63:1, message 5.73:1, river 4.08:1 minimum at 2:19.9 (median 5.05), paper title 14.7:1, "cup" 11.3:1, callout "cup" 7.58:1.
- Spec: 4,362 frames, 145.408 s, 146 key frames, moov at byte 36.

## Remaining problems

1. **Lines 6-8 (0:16-0:26) are close to still.** C3 holds the wall wide at 1 km with a slow drift; the sheets rising from the coast are small at that distance, and the strip builds slowly. It passes the < 1 % run test, but 2 s windows average 0.68-0.81 % and the whole stretch stays under 3 %. Under the client's 3 s rule this reads as nearly still. The fix belongs to the plan (C3's move through lines 6-8, or nearer, larger sheets), not to the boards.
2. **The hero line's first seconds** (about 0:01.8-0:04.5): its lower glyphs overlap the afterglow band under the deck's west edge (the camera is only 1-2° below the line). Measured contrast stays at 5.1:1 or more, but the line visibly crosses a light band.
3. **Line 29 opens on the desk** (about 1:32.6-1:34.0): after the rise from the page the frame is the desk top and floor until the dictionaries enter at 1:34.06. C11's rise and tilt need a framing change (plan_checks).
4. **"river" just after the lift** (2:19.7-2:20.0) is at 4.1:1 minimum while it crosses the window's head and the rain begins; the rain beads leave an elliptical clearing around it.
5. **The region views (1:13-1:23) are schematic** (flat land and sea, the cover as a flat tone, the break's dark land as a black spot near 1:20).
6. **The figures** are seated silhouettes about 70 px tall above the desk; their gestures (look, phone, card, nod, pass the dish) are pose changes, not animation.
7. **Far rising words** read as dashes below about 9 px.
8. Boards-only problems carried here: the "mid-swell" boards show more than half the swell (signature ease); the strip's frame holds five of its eleven snippets whole.
