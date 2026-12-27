# Quadrillion animatic v3: rules review (fresh reviewer)

Reviewed: `animatic.mp4` (2:25.400, 4,362 frames, 1280x720, 30 fps; drawings change on every 3rd frame, i.e. 10 fps; voice v8 take 01, film = WAV + 1.600 s, first voice onset measured at 1.748 s).

Checked against:
- `/mnt/project-files/quadrillion/review-gate-checks.md` (read whole);
- shot plan rev 6 (`02-boards/shot-plan.md`): intent, camera rows C1-C15, and the text measure (em at least 63 px on the 1080p frame);
- the v2 rules review.

I did not make this cut. Drawing polish was not judged. Only what carries into production was checked: timing, camera, motion, flows, text, and whether each picture serves its line. The editor's notes, `measurements.json` and `logs/measure_report.txt` were checked against my own measures, not trusted.

**Verdict: FIX.** 25 faults: 4 rank-4, 4 rank-3, 14 rank-2, 3 rank-1 (no rank 5).

- **v2's 28 faults:** 9 fixed, 16 partly or mostly fixed, 1 open (R2-10), and 2 replaced by a new rank-4 fault in the same place (R2-20, R2-22).
- **v2's rank-5 frozen wall is gone.** Lines 6-8 now change across the whole frame.
- **The four rank-4 faults are all new reads or old rushes:**
  - the seed cloud reads as a mushroom cloud;
  - Act 4's film wipes the frame;
  - the rise from the paper is still a halt and a whip;
  - the power station's plume sits inside the token cloud.

Ranks (same scale as v1 and v2):
- **5:** a basic fault the client has named before, obvious at first viewing, carried into production by the plan.
- **4:** obvious to a normal viewer, or a gate rule broken in a way the plan or the world function causes.
- **3:** clearly wrong once noticed; must be fixed before layout, or the animatic can't check that part of the plan.
- **2:** an artefact of this animatic or the boards, easy to fix; must not carry over.
- **1:** cosmetic.

## How it was measured

- **Decode.** The whole film was decoded to 320x180 grey (`/tmp/rv3/all.raw`). Drawings change only between frames 3k-1 and 3k: the 1-frame mean difference is 7.30 on that phase and 0.03 on the other two. So every motion metric runs on the 10 fps drawing sequence (1,454 drawings).
- **Unchanged fraction (the brief's measure).** For every 2.0 s window (21 drawings), the share of pixels whose range over the window stays under 6 levels (u6) and under 10 levels (u10). Runs where more than 60 %, 70 % or 80 % of the frame is unchanged are listed.
  - I also ran the v2 method: change over 0.5 s, more than 8 levels, plus a 4x4 grid of cells counted active above 2 %.
  - And the per-0.1 s step: mean difference, plus the share of pixels changing by more than 6 levels.
- **Jumps.** Step difference above 6 and above 2.5x the local median (±1 s), with more than 30 % of pixels changing. Every step over 15 was also listed and looked at.
- **Image motion.** Phase correlation at 1280x720 on the drawing pairs, converted to px/s at 1080p. It is reliable on pans and on the board, aliased on the periodic ruler rows (0:36-0:38), and weak on zooms.
- **Pictures.** 0.5 s contact sheets (`/tmp/rv3/sh/s*.jpg`) and 10 fps tiles of every flagged stretch (`/tmp/rv3/t/*.jpg`). Full-resolution frames are in `/tmp/rv3/f/`.
- **Text and contrast.** Full-resolution crops; WCAG luminance of the text core against the local box.
- **Narration gaps** from the words JSON. Voice sync was spot-checked by audio onset at "Three", "Attention" and "turn": all within 0.07 s of the JSON.

Evidence frames (scratch, not in the repo):

| Fault | File in `/tmp/rv3/` |
|---|---|
| Mushroom read (V3-01) | `f/o120.5.png` |
| Wipe (V3-02) | `t/film.jpg` |
| Paper rise (V3-03) | `t/paper.jpg`, `t/win.jpg` |
| Plume in the deck (V3-04) | `f/o63.0.png`, `f/o65.6.png`, `t/elec.jpg` |
| Halt before the dive (V3-05) | `t/dive.jpg` |
| Fades (V3-06) | `t/fade.jpg`, `t/t79.jpg` |
| Night land (V3-07) | `f/night.png` |
| Stream streaks (V3-08) | `t/strm.jpg`, `t/t118.jpg` |
| Rooms | `t/voice.jpg`, `t/lang.jpg` |
| Rings | `f/o54.6.png`, `t/rings.jpg` |
| Line 23 scale | `f/o72.3.png` |
| Rewind | `t/rew.jpg`, `f/o84.0.png` |
| End rise and "river" | `t/riv.jpg`, `f/r*.png` |
| Figures | `t/endw.jpg` |
| Glint | `f/glint_25.5.png` |
| Hero line | `f/hero.png` |
| Split | `t/split.jpg` |
| Sink and swell | `t/filmA.jpg` |
| Strip and sheets | `f/s22.png` |
| Callout | `f/v108.png` |

## Gate summary

| Gate rule | Result |
|---|---|
| Stillness (over 2 s with no visible change) | **Pass by the gate's wording.** No 2 s window has more than 83 % of the frame unchanged (u10), and none over 77 % at u6. The grid metric never has a run under 8 cells longer than 0.9 s. Mostly-unchanged stretches (over 70 % of the frame unchanged in every 2 s window) remain at the night land 1:15.5-1:19.1 (3.6 s, up to 80 %) and on the board 1:37.1-1:45.8 (8.7 s, up to 83 %). The night land fails its line (V3-07). The board keeps a continuous pan and frequent events, so it is a watch item (V3-09). |
| Move-stop-move | **FAIL.** 0:34.9-0:35.7: the C3 pan eases to a halt, then the C4 dive starts (V3-05). The plan says this must not happen. The title hold at 1:30.75-1:32.05 is a planned reading hold, but the move out of it is a whip (V3-03). No world-level jumps: v2's sink and swell pops are gone. |
| Rushed or choppy | **FAIL.** <br>• Rise from the paper, 1:32.1-1:35.4 (V3-03). <br>• Film front, 2:02.8-2:03.2 (V3-02). <br>• Growth of the lights, 0.9 s (V3-07). <br>• Window dive, 1:28.5-1:30.1 (V3-17). <br>• Roof crossing at the end, 2:20.8-2:21.2 (V3-10). <br>The 10 fps drawing rate is not counted. |
| Cuts | **Pass for hard cuts:** none, and no blended frames. But three whole-frame changes read as transitions: <br>• the fade to night, 1:14.8-1:15.4; <br>• the honey veil, 1:19.2-1:20.1; <br>• the film wipe, 2:02.8-2:03.2. <br>(V3-02, V3-06) |
| Scale logic / streams | **FAIL** on cause and effect: the station's plume sits inside the token deck (V3-04). Elsewhere the streams pass: <br>• the sheets rise from the city into the strip (0:17-0:24); <br>• rain falls on every roof in view; <br>• answers fall into the rooms; <br>• the 2017 stream comes from the old town's windows into both windows, from both sides, without crossing (1:56.5-1:59). <br>The speech rings are faint (V3-14). Inside the room the stream turns to streaks (V3-08). |
| Side notes / stickers / captions | **Pass.** No labels, years or counters. Every text is diegetic: the question, the room answers, the strip, the title, the board, the message. |
| Text size, title-safe, contrast | **Pass with notes.** Spot measures agree with the editor's em values: <br>• callout handwriting ascender about 55 px at 1080p, about em 70; <br>• strip, hero line, title, message and "river" all at em 63 or more. <br>Contrast is 4.5:1 or better on every must-read item. Two residuals: <br>• "river" measures 4.5-4.8:1 against the underside, and about 3:1 where rain threads pass behind its letters (V3-21); <br>• the hero line's glyph bottoms cross the pale band at 0:02.2-0:02.7 (V3-19). <br>Recognition text runs past the frame edges in two places: the strip ribbon by design (V3-25), and the board's first sentences at 1:41-1:47 (V3-23). |
| Reveals before their words | **Pass.** <br>• "cup" first appears at 1:39.4, on "word" (1:39.43). <br>• The title is at reading size inside "Need". <br>• "river" lifts on "turn": the message is whole at 2:19.7 and lifted at 2:19.8. <br>• "Running late." is whole at 0:46.3, 0.1 s before "text": negligible. <br>• "I arrive on Tuesday." is whole by 0:51.8, inside "another". |
| Narration pauses | **Pass** (same take as v2). Longest gaps are 0.88 s (0:38.60), 0.86 s (1:23.61) and 0.85 s (1:59.56), all act breaks. Then 0.80 s at 0:28.44 and 0.75 s at 1:13.64, the planned hush. |
| Picture complements line | **FAIL**: V3-01, V3-04, V3-06, V3-07, V3-08 and V3-03. Most other lines now land well: <br>• lines 1-11 (the rise, split, sink and swell, strip, glint, ruler, dive); <br>• the rooms; <br>• lines 19-20; <br>• the rewind; <br>• the board sequence (lines 25-27); <br>• the message and "river". |

## Faults

| ID | Time | Rank | Fault | Evidence |
|---|---|---|---|---|
| V3-01 | 1:58.7-2:02.8 | **4** | **The newborn cloud reads as a mushroom cloud over the city.** A honey column rises from the 2017 building's roof and a billowed cap forms on top of it, standing over a dense city at dusk with the horizon behind. That is the silhouette of a nuclear blast, held for about 4 s under "Today, it is the T in ChatGPT" and "In this series...". In a film about a "cognitive revolution", a normal viewer's first read is a bomb. This replaces v2's sun read (R2-20). The plan itself causes it (R6-16: "the column of honey light from the roof, the seed born on it, a billowed cumulus straight above the building"), so it carries into layout unless the plan changes. Possible fixes: no stem, or a cloud that gathers from the stream's light; a cap that is not a dome on a stalk; a camera that is not looking level at it over the roofs. | `f/o120.5.png`; `t/t118.jpg` (1:58.3-1:59.9); `sh/s120.jpg` (2:00-2:02.5). |
| V3-02 | 2:02.8-2:03.2 (then to 2:05.8) | **4** | **Act 4's film wipes the frame instead of spreading in it.** The film's front is a hard horizontal edge. It sweeps up the frame in four drawings and covers the city, the column and the cap. From 2:03.2 to 2:05.8 the frame is the sheet's flat top under the sky. R6-5's spreading sheet, with threads hanging to the roofs, is seen only in its first instants. It reads as a wipe transition, which the client's no-cuts rule is meant to exclude, and it is rushed (the city is gone in 0.4 s). The camera height against the front's path (C13) causes it. This is the editor's own problem 3, and replaces v2's haze read (R2-22). | Step differences of 11.2, 14.9, 25.7 and 23.0 at 2:02.8-2:03.2 (local median 4.0), with 31-42 % of pixels changing. `t/film.jpg`. |
| V3-03 | 1:30.75-1:35.4 | **4** | **Dive, halt, whip** (v2 R2-10, open). Three stages: <br>• **The halt.** The camera arrives on the title fast (steps 16.7-18.0 at 1:29.8-1:30.0), then holds completely still for 1.3 s: step ≤0.35, under 1.6 % of pixels, 6-7 grid cells. That hold is the planned reading hold. <br>• **The whip.** The rise leaves the hold with no ease: step 0.2 at 1:32.0 → 37 → 44 by 1:32.6. The title slides down and out in 0.6 s (gone by 1:32.7). From 1:32.7 to 1:33.6 the frame is flat cream, grey and brown shapes whose layout changes completely between drawings (steps 25-55, 22-50 % of pixels). <br>• **The tilt.** From 1:33.6 to 1:35.4 the pages slide up at about 1,300-1,400 px/s (1080p), far over the plan's 700 px/s cap at the frame centre. The "open dictionaries" read as loose sheets scattered on a bare brown desk, which fills 60-70 % of the frame at 1:34.5-1:35.4. <br>All of this plays under "building AI models that could understand and translate language". The client has named rushed and choppy motion before. The cause is the camera (C11: start height 0.375 m at 150 mm, the rise curve with no ease out of the hold); the editor's problem 1 says so. | `t/paper.jpg` (1:31.9-1:35.4); `t/win.jpg`. Step table: 1:32.4 16.9, 1:32.5 37.2, 1:32.6 44.4, 1:33.2 55.5, 1:33.8 39.2. Phase correlation: 1:33.6-1:34.8 at 1,334-4,155 px/s (the high values aliased), 1:35.0-1:36.8 at 600-730 px/s. |
| V3-04 | 1:01.5-1:07.6 | **4** | **The power station's plume sits inside the token cloud.** In every frame of line 22 the stacks rise past the deck's pale base band, and the white plume billows inside the honey underside. In 3D the plume may be under the deck, but on screen the electron source is feeding the token cloud. That is the one link the plan forbids ("its plume ... fades below 300 m, never touches a cloud"; v1 F22). It also muddles the line's comparison: "If the electron stream was a general form of energy, the token stream is...". The cause is C7's low camera (180-255 m, pitch −11.5° → −3°) against 220 m stacks under a 600 m base. The rest of the electricity now reads: the station is lit, the feeders along the streets are pale blue, the pulses travel (v2 R2-21 mostly answered). | `f/o63.0.png` (1:03.0: plume between y 140 and 200, above the deck base band at y 200-240); `f/o65.6.png`; `t/elec.jpg` (1:02.1-1:07.5, every frame). |
| V3-05 | 0:34.9-0:35.8 | 3 | **Move-stop-move between C3 and C4.** The pan over the ruler eases to a halt, then the push-in starts: <br>• 0:35.0-0:35.5: steps of 1.38, 0.87, 0.69, 0.79, 0.24 and 1.19, with 0.3-5.6 % of pixels changing; <br>• phase-correlated motion 0-5 px/s at 0:35.0-0:35.6; <br>• then the dive accelerates to step 30 by 0:36.1. <br>So the camera visibly lands and then sets off again, between "people." and "The same words". The plan says "C4 begins its descent before the east speed reaches zero", and it says the C3 pull-back never stops (2.24 m/s). But at 1,100 m that pull-back is invisible, so on screen the frame stops. The client's rule is one continuous motion. | Step table 0:34.0-0:36.3 (above); `t/dive.jpg` (0:34.9-0:35.7 near-identical drawings). |
| V3-06 | 1:14.8-1:15.4; 1:19.2-1:20.1 | 3 | **Act 3's two time shifts are whole-frame fades.** <br>• **On "the industrial revolution":** the honey layer fades off the whole frame in five drawings (steps 12.8-24.2 against a median of 4.5, 88-90 % of pixels each). <br>• **On "cognitive":** a uniform veil (mauve, then honey) washes up over the whole frame in about 0.9 s (steps 15.5-17.3, 81-86 % of pixels). The planned honey points (R6-7) are visible for only about 0.4 s (1:19.5-1:19.9), as a dozen small dots, before the veil covers them. <br>Both are continuous, but both read as dissolves, not as tokens appearing or vanishing in the world. A fade that moves across the land, or points that grow and merge, would carry "time passing" and "a new layer born". This is editor's problem 4, plus v2 R2-09, which is only partly answered. | `t/fade.jpg`, `t/t79.jpg`; jump list (1:14.8-1:15.3 is the editor's own flagged run). |
| V3-07 | 1:15.4-1:19.2 | 3 | **"Multiplied humanity's physical power" shows a near-empty dark frame.** <br>• The lights do grow on "multiplied" (1:15.85), but only for 0.9 s: the count of bright pixels goes 40 → 502 (x12) between 1:16.0 and 1:16.9. <br>• Then nothing grows: 502-554 to 1:19.0. <br>• At its fullest the lit land is about 1-2 % of the frame, in scattered clusters, with no strings along coasts, rivers or railways. <br>• 77-80 % of the frame is unchanged in every 2 s window from 1:15.6 to 1:19.0. Two full frames 2 s apart differ on 6.8 % of pixels. <br>The plan's growth runs 1:15.85-1:18.35 and ends on "the familiar picture of Earth at night". The animatic never reaches that picture, so the film's key comparison (industrial power multiplied, then cognitive power) has no visible "multiplied". | `f/night.png` (1:16.6 over 1:18.6); bright-pixel counts per 0.3 s (in the review log); u6 run 1:15.6-1:19.0 up to 0.771. |
| V3-08 | 1:53.4-1:56.0 | 3 | **Inside the room, "vast collections of text" turns the model into scratches.** The stream enters as long horizontal cream streaks that pile across the lower half of the board. They cover the stacks, the motif and the sentence the viewer has just learned to read, and they read as a glitch or scratches, not as lines of text entering a model. Outside (1:56.5-1:59) the same stream reads well: a dense fan from many old-town windows into both 2017 windows, from both sides, not crossing. So v2's R2-13 count fault is mostly answered, but inside it is replaced by a legibility fault (the editor's problem 6). | `t/strm.jpg` (1:53.5-1:55.9), `t/t118.jpg`. |
| V3-09 | 1:37.0-1:51.6 | 2 | **The board is the quietest long passage.** For 13.5 s, 60-83 % of the frame (flat board and wall) is unchanged in every 2 s window (u10). Per 0.5 s step only 5.6-17 % of pixels change. What moves: <br>• the camera pans without stopping, at 50-263 px/s (phase correlation, response 0.8-1.0); <br>• there is an event every 1-3 s ("cup" 1:39.4, motif 1:42.5, stacks 1:44, callout 1:45.5, arcs 1:48-1:49.5, "cup" 1:50). <br>So it passes the gate and does not read as frozen. The weakest stretch is 1:37.1-1:39.3: 2.2 s with only a 51-93 px/s drift and nothing drawn. In production the board needs secondary life (chalk dust, a lamp, a figure, a hand) so it is not a white field. | u10 0.76-0.83 at 1:40.0-1:43.0; phase-correlation table 1:36.7-1:51.9. |
| V3-10 | 2:19.85-2:20.0; 2:20.8-2:21.2 | 2 | **End rise** (v2 R2-14, partly fixed). The rise now lasts about 1.4 s (2:19.8-2:21.2), with the facade scrolling at 600-1,170 px/s. Two faults remain: <br>• the roof crossing at 2:20.9-2:21.2 runs at about 2,000-2,600 px/s (steps 10.3-14.1, 45-52 % of pixels), over the plan's 1,469 px/s cap; <br>• the rest of the message ("Meet me by the / at six.") collapses into the laptop in two drawings (0.2 s) as "river" lifts. | `t/riv.jpg`; step table 2:20.4-2:21.4; phase correlation on the lower half. |
| V3-11 | 0:45.6-0:47.6 | 2 | **Room 2's "A voice" has no input, and room 3's "long document" reads as a slab** (v2 R2-17, partly fixed). <br>• No sound-rings rise from room 2. The answer's beads simply arrive at 0:45.9, and "Running late." forms by 0:46.3. <br>• On "a long document" (0:47.15) the fan of pages is a tilted white bar, then a curled U shape at 0:47.3. It does not read as a dozen pages. | `t/voice.jpg`. |
| V3-12 | 0:49.6-0:50.1 | 2 | **The Spanish postcard is on screen for about 0.5 s**, in a handwriting face with a small x-height (v2 R2-11 and R2-26). The English now lands inside "another" (0:51.6-0:51.8), so the timing fault is fixed. Recognition text owes no reading time by plan, but half a second may not let a viewer see that it is Spanish. | `t/lang.jpg`. |
| V3-13 | 0:52.4-0:53.2 | 2 | **An unexplained white card rises out of room 3's window** over "And it all adds up", then leaves the frame top. Nothing in the line or the plan's row accounts for it, so it reads as a stray object. | `t/lang.jpg` (0:52.4-0:53.2). |
| V3-14 | 0:53.9-0:55.5 | 2 | **The speech rings are faint** (v2 R2-12, partly fixed). They now rise from many windows of the near facades, as planned. But they are about 15-20 px at 720p (22-30 px at 1080p, under the plan's 25-38 px) and thin, so "millions of hours of speech" barely registers against the rain. | `f/o54.6.png`. |
| V3-15 | 1:10.5-1:12.6 | 2 | **"At this scale" shows a flat beige plain with three dark holes** (v2 R2-08, partly fixed). The deck gaps now appear from 1:11, inside the line. But no edge, coast or lit land gives the plain an extent until the planet view, so the deck's size is carried only by the camera's rise. | `f/o72.3.png`. |
| V3-16 | 1:23.6-1:25.2 | 2 | **The rewind is mostly readable** (v2 R2-04, mostly fixed). The camera slows, the far wall visibly slumps (1:23.2-1:23.8), there is no one-step vanish, and the rain fades from the edges. But the beads climbing their threads are about 15 px at 720p and can't be read as rising, so the stretch reads as a slowed dive while the rain goes out, more than as "time running back". | `t/rew.jpg`, `f/o84.0.png`. |
| V3-17 | 1:28.5-1:30.1 | 2 | **Fast dive through the 2017 window** (editor's problem 2). It is continuous now; the v3 pop is fixed. Steps are 16.4-19.6 at 1:28.6-1:28.8 with 75-94 % of pixels changing, and 16.7-18.0 at 1:29.8-1:30.0. | `t/win.jpg`. |
| V3-18 | 1:53.9-1:54.2 | 2 | **The warm tint covers the room in about 0.3 s** (v2 R2-19, mostly fixed). The step is 12.6 against a local median of 4.4, with 30 % of pixels changing. The editor's fix (tint over 0.6 m) has softened it, but it still reads as the light switching on. | Jump list; `t/strm.jpg`. |
| V3-19 | 0:02.2-0:02.7 | 2 | **The hero line's glyph bottoms sit on the pale afterglow band** while the line re-flows (v2 R2-16, partly fixed). "near me?" is the worst at 0:02.3. The editor's contrast log samples the hero line only from 0:07.0, so this stretch is unmeasured there. | `f/hero.png` (0:02.3, 0:02.6). |
| V3-20 | 2:14.4-2:16.3 | 2 | **Line 38's figures are about 140-150 px at 1080p**, against the plan's 185-212 (v2 R2-25, partly fixed). The son's reply block (from 2:15.0, on "use it") and the dish (2:15.8-2:16.4, on "live through it") are there, but they are small. | `t/endw.jpg`. |
| V3-21 | 2:21.0-2:24.4 | 2 | **"river" is at the contrast limit** (v2 R2-27, mostly fixed). It measures 4.5-4.8:1 against the underside's median. Where honey rain threads pass behind its letters, it drops to about 3:1 against the local 85th percentile. | `f/r141.0.png`, `f/r142.0.png`, `f/r143.5.png`. |
| V3-22 | 1:32.7-1:35.4; 2:03.2-2:05.8; 1:10-1:14 | 2 | **Flat fills posing as surfaces** (v2 R2-24, partly fixed). The wall face now carries columns and caps (R6-22). But three surfaces are still flat fills: <br>• the desk; <br>• the film's top plain; <br>• the deck top's beige plain with blobs. <br>Style frames must give them form. | Sheets. |
| V3-23 | 1:41-1:47 | 1 | **The board's first sentences are cut by the frame's left edge while still on screen.** This is recognition text outside title-safe. It is not being read at that point. | `sh/s100.jpg`. |
| V3-24 | 0:08.1 | 1 | **"ham bur ger" capsules overlap for one drawing.** "near me ?" now sink into the base (v2 R2-18, mostly fixed). | `t/split.jpg`. |
| V3-25 | 0:19.5-0:35.4 | 1 | **The strip ribbon runs past both frame edges**, so its end glyphs sit outside title-safe. This is by design for a ribbon longer than the frame. It is noted only because recognition text keeps the title-safe rule. | `f/s22.png`. |

## The editor's v3 claims, checked

| Claim | Check |
|---|---|
| R6-1: 16 of 16 cells active 0:17.5-0:22.5; the wall no longer frozen | **True.** No 2 s window in 0:16.9-0:27.6 is more than 60 % unchanged. At 0:22 the face's columns, the strip at the centre, and the sheets (20-75 px, rising from the city) are all visible (`f/s22.png`). |
| No dissolves, no cuts | **True for blending and hard cuts.** But the fades at 1:14.8 and 1:19.2 and the film wipe at 2:02.8 read as transitions (V3-02, V3-06). |
| Stillness passes, longest mostly-unchanged run 0.7 s | **True on the grid metric.** By the unchanged fraction, the night land (up to 80 %, 3.6 s) and the board (up to 83 %, 8.7 s at over 70 %) are the stillest stretches. The editor names lines 14-17 and 30-31, but not the night land. |
| Jumps: only the fade (1:14.9-1:15.3), the rise (1:32.57) and the film front (2:03.07-2:03.17) | **Mostly true.** I also flag: <br>• 1:54.0 (the tint, V3-18); <br>• the 0:35 halt, which is not a jump but a stop (V3-05); <br>• the 1:19.2-1:20.1 veil, steps 15-17 on 81-86 % of pixels, which the local-median test hides because the median is high there (V3-06). |
| R2-02 and R2-03 pops gone | **True.** Sink and swell are continuous (0:12.9-0:16.3), and there is no jump at 2:05. |
| R6-3 glint on "tenth" | **True.** A white streak about 130 px long (720p) at the strip's top centre at 0:25.5, with a honey tidemark trailing it (`f/glint_25.5.png`). |
| R6-7 honey points on "cognitive" | **Partly.** About a dozen points are visible for about 0.4 s, then covered by a whole-frame veil (V3-06). |
| R6-8/R6-9 station lit and smoking 1:01.5-1:07.6 | **True, but its plume sits inside the deck on screen** (V3-04). |
| R6-12 room timings | **True** for "Running late." on "text", room 3's summary after the pages lift, and room 4's English inside "another". The voice input has no picture (V3-11). |
| R6-15 dense stream, never crossing | **True outside.** Inside, it reads as streaks (V3-08). |
| R6-16 column and cumulus straight above the building | **True, and it is the cause of the mushroom read** (V3-01). |
| R6-18/R6-20 "river" rises on C1's curve, no whip | **Partly.** No whip at the window, but the roof crossing exceeds the cap (V3-10). |
| R6-19 no dashes in the hero line's box | **True.** The nearest dash is just over 1 em right of "me?" at 0:03.5. |
| Reveals ("cup", title, "river") | **True** (verified on 10 fps tiles). |
| em and contrast table | **Consistent** with my spot measures. The hero line's 0:02.2-0:02.7 stretch is not sampled (V3-19). |
| Remaining problems 1-9 | **Honest.** Problems 1-4 match V3-03, V3-17, V3-02 and V3-06. **Missed:** <br>• the mushroom read (V3-01); <br>• the plume in the deck (V3-04); <br>• the halt before the dive (V3-05); <br>• the 0.9 s growth then static night land (V3-07); <br>• the white card (V3-13). |

## v2 fault status

| v2 | Rank (v2) | Status in v3 | Note |
|---|---|---|---|
| R2-01 frozen wall 0:16.6-0:26.2 | 5 | **Fixed** | The whole frame changes; nothing over 60 % unchanged in any 2 s window across lines 6-8. |
| R2-02 "300x" sink/swell pops | 4 | **Fixed** | Continuous 0:12.9-0:16.3; no jump. |
| R2-03 Act 4 swell pops | 4 | **Fixed** | No jump at 2:05. The film's arrival is now a wipe (V3-02). |
| R2-04 rewind unreadable | 4 | **Mostly fixed** | The slump reads; the beads climbing do not (V3-16, rank 2). |
| R2-05 tidemark not an event | 3 | **Fixed** | Glint at 0:25.5. |
| R2-06 strip reads as foreign scripts | 3 | **Fixed** | The novel, recipe, code, headline and forum post are in frame. |
| R2-07 rain curtain / dome | 3 | **Fixed** | Rain reads as threads (1:05.6); the break reads as a hole in the deck (1:09.5). |
| R2-08 line 23 shows no scale | 3 | **Partly** | Gaps from 1:11; no extent (V3-15, rank 2). |
| R2-09 no honey points on "cognitive" | 3 | **Partly** | Points for about 0.4 s, then a whole-frame veil (V3-06, rank 3). |
| R2-10 line 29 opens on bare desk, rushed slide | 3 | **Open** | Now a halt and a whip (V3-03, rank 4). |
| R2-11 translation misses its words | 3 | **Mostly fixed** | English inside "another"; Spanish about 0.5 s (V3-12, rank 2). |
| R2-12 speech rings too few | 3 | **Partly** | Rings from many windows, but faint (V3-14, rank 2). |
| R2-13 "vast" shown as a trickle | 3 | **Mostly fixed** | Dense outside; streaks inside (V3-08, rank 3). |
| R2-14 end camera whip | 3 | **Partly** | About 1.4 s rise; roof crossing over the cap (V3-10, rank 2). |
| R2-15 dashes cross the hero line | 3 | **Fixed** | None inside the box plus 1 em. |
| R2-16 hero line on the pale band | 2 | **Partly** | 0:02.2-0:02.7 (V3-19). |
| R2-17 voice pose only; lease leaves early | 2 | **Partly** | Lease timing fixed; no voice input; fan reads as a slab (V3-11). |
| R2-18 split artefacts | 2 | **Mostly fixed** | One-drawing overlap (V3-24, rank 1). |
| R2-19 in-world pops | 2 | **Mostly fixed** | 1:15.65, 1:28.35 and the seams are gone; the 1:53.9 tint remains (V3-18). |
| R2-20 newborn cloud reads as a sun | 2 | **Replaced, worse** | Now reads as a mushroom cloud (V3-01, rank 4). |
| R2-21 electron stream weak | 2 | **Mostly fixed** | Feeders, pulses and the lit station read; the plume sits in the deck (V3-04, rank 4). |
| R2-22 film reads as haze | 2 | **Replaced** | Opaque sheet now, but it wipes the frame (V3-02, rank 4). |
| R2-23 question pops in at the window centre | 2 | **Fixed** | It lifts off the laptop (0:00.7-0:00.9). |
| R2-24 flat fills | 2 | **Partly** | V3-22. |
| R2-25 line 38 figures small | 2 | **Partly** | About 140-150 px against 185-212 (V3-20). |
| R2-26 handwriting x-height | 2 | **Partly** | The board is fine; the Spanish is brief and small (folded into V3-12). |
| R2-27 "river" 4.08:1 | 2 | **Mostly fixed** | 4.5-4.8:1; about 3:1 behind the threads (V3-21). |
| R2-28 strip descenders clipped | 1 | **Fixed** | Descenders clear the strip's lower edge. |

Totals: 9 fixed (R2-01, 02, 03, 05, 06, 07, 15, 23, 28), 16 partly or mostly fixed, 1 open (R2-10), 2 replaced by a new rank-4 fault (R2-20, R2-22).

## What to fix before layout (in order)

1. **V3-01, the mushroom read.** Re-stage the seed in the plan (R6-16):
   - no stalk under a dome;
   - let the seed gather from the stream's light over the building, or rise as a soft, flat-based cumulus with no column;
   - don't frame it level over the roofs against the horizon.
2. **V3-02, the film's arrival.** Keep the front in frame as it spreads: camera height or front path in C13. The sheet and its threads to the roofs must be seen forming, not wiped across the lens.
3. **V3-03, out of the title.** Ease the rise out of the reading hold, start C11 higher or wider so the first second shows the desk and books as objects, and hold the tilt to the plan's 700 px/s.
4. **V3-04, the plume.** Keep the plume visibly below the deck base in frame: lower stacks or plume, a higher camera, or a pitch that keeps the base band above the plume.
5. **V3-05, the halt at 0:35.** Start C4's push while C3's pan is still visibly moving.
6. **V3-06 and V3-07, the industrial and cognitive changes.** Make the honey layer's exit and return move across the land rather than fade the whole frame. Run the lights' growth over the planned 2.5 s, to a recognisably lit land.
7. **V3-08, the stream inside the room.** Draw it as lines of text arriving into the drawing, not as streaks over it.
8. **The rank-2 and rank-1 items** before style frames.
