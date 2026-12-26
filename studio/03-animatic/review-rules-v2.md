# Quadrillion animatic v2: rules review (fresh reviewer)

Reviewed: `animatic.mp4` (2:25.408, 4,362 frames, 1280x720, 30 fps; drawings change every 3rd frame, i.e. 10 fps; voice v8 take 01, film = WAV + 1.600 s). Checked against `/mnt/project-files/quadrillion/review-gate-checks.md` (read whole), the client's standing notes, shot plan rev 5 (intent and the text measure: em at least 63 px on the 1080p frame) and the v1 rules review. Drawing polish was not judged; only what carries into layout and production was: timing, camera, motion, flows, text, and whether each picture serves its line. The editor's notes and measurements were checked, not trusted.

**Verdict: FIX.** 1 rank-5, 3 rank-4, 11 rank-3, 12 rank-2, 1 rank-1 (28 faults). Of v1's 39 faults, 20 are fixed, 14 are partly fixed, 5 are still open (detail in the table at the end). The biggest fault in v1, the near-frozen wall in Act 1, is still there: it has moved earlier and got longer (9.6 s).

Ranks (same scale as v1): **5** a basic fault the client has named before, obvious at first viewing, carried into production by the plan. **4** obvious to a normal viewer, or a gate rule broken in a way the plan or the world function causes. **3** clearly wrong once noticed; must be fixed before layout or the animatic can't check that part of the plan. **2** an artefact of this animatic or the boards, easy to fix, must not carry over. **1** cosmetic.

## How it was measured

- **Decode.** The whole film decoded to 320x180 grey (`/tmp/rv2/all.raw`). The drawings change only on frames 2, 5, 8... (1-frame mean difference 5.7 on that phase, 0.03 on the others), so every motion metric runs on the 10 fps drawing sequence.
- **Stillness.** (a) share of pixels changing by more than 6 levels per 0.1 s (the editor's p3 metric, reproduced); (b) share changing by more than 8 levels over 0.5 s, and how many cells of a 4x4 grid change by more than 2 %. A stretch counts as near-still when the whole frame changes under 4 % per 0.5 s and at most one grid row (4 cells) is active. (c) Full-resolution frame pairs 2 s apart, diffed per 40 px band of rows.
- **Pops.** 10 fps step mean difference above 2.5x the local median (±1 s) and above 6, then each one looked at in a 10 fps tile.
- **Image motion.** Phase correlation per 0.1 s step (unreliable on zooms and flat frames; used only on pans).
- **Text and contrast.** Full-resolution PNG crops; WCAG relative luminance from text pixels against the local box.
- **Narration gaps** from the words JSON.
- **Evidence images** (scratch, not in the repo): `/tmp/rv2/sh/sheet_*.jpg` (0.5 s sheets, 20 s each), `/tmp/rv2/t_*.jpg` (10 fps tiles: `t_open`, `t_split`, `t_pull`, `t_shrink`, `t_dive`, `t_desc`, `t_voice`, `t_lang`, `t_up`, `t_night`, `t_earth`, `t_rew`, `t_win`, `t_tilt`, `t_born`, `t_swell`, `t_riv`), `diff20_22.jpg`, `strip_build.jpg`, `glint.jpg`, `hero_crops.jpg`, `voice_full.jpg`, `elec2.jpg`, `dome.jpg`, `streams.jpg`, `seed.jpg`, `end135.png`, `river.jpg`, `r55.png`, `wb.png`, `span.png`, `crop_strip22.png`, `honeypts.png`, and `an3.txt` (per-second motion log).

## Gate summary

| Gate rule | Result |
|---|---|
| Stillness (>2 s with no visible change) | **FAIL.** 0:16.6-0:26.2 (9.6 s): the upper 80 % of the frame does not change (R2-01). No other stretch fails. |
| Move-stop-move | **FAIL** at world level. The deck jumps between today's slab and the 2024 film in one 0.1 s step, four times: 0:13.55, 0:14.25, 2:05.15, 2:05.35 (R2-02, R2-03). The camera itself has no stop or reversal: v1's push-stop-pull in C3 is fixed. |
| Rushed or choppy | **FAIL**: the rewind plunge at 1:23.6-1:25.0 (R2-04), the paper slide at 1:32.2-1:32.8 (R2-10), and the end-camera whip at 2:19.7-2:19.95 (R2-14). The 10 fps drawing rate is an animatic artefact and is not counted. |
| Cuts | **Pass**: there are no dissolves and no hard cuts, so the "one world" rebuild works as claimed. Single-step pops remain in the drawing (R2-02, R2-03, R2-04, R2-19). |
| Scale logic / streams | **FAIL**: R2-12 ("millions of hours of speech" shown as two or three faint rings) and R2-13 ("vast collections of text" shown as three to six dashes). Streams into the 2017 windows now have a source in frame (v1 F09 fixed). Rain feeds every roof in view (F20 fixed). |
| Side notes / stickers / captions | **Pass**: no labels, years or counters. Room answers and messages are diegetic. |
| Text legibility | **Pass with notes.** Must-read text meets em 63 where checked: strip cap 43.5 px at 1080p, about em 62 (within measuring error of the editor's 64.7); whiteboard x-height about 25 px; hero line, rooms, title and message all pass. Contrast is mostly 5:1 or better. Residuals: R2-16 and R2-27 (brief contrast dips), R2-15 (dashes crossing the hero line), R2-26 (handwriting x-height). |
| Narration pauses | **Pass** (same take as v1): longest gaps are 0.88 s at 0:38.60, 0.86 s at 1:23.61 and 0.85 s at 1:59.56, all act breaks; then 0.80 s at 0:28.44. |
| Picture complements line | **FAIL**: R2-05 to R2-13. |

## Faults

| ID | Time | Rank | Fault | Evidence |
|---|---|---|---|---|
| R2-01 | 0:16.6-0:26.2 (and 0:26.6-0:28.4) | **5** | **The wall is a frozen picture for 9.6 s across lines 6-8** ("To understand the scale, consider this... estimated at three hundred trillion tokens. That's about a tenth of Google's monthly volume."). About 80 % of the frame is the flat wall face, with no visible change. The only motion is in the bottom strip:<br>• the sheets rising from the coast are 3-5 px specks;<br>• the strip fills 0:18.5-0:20.1, then holds.<br>The band of light (0:26.0-0:26.6) is the only event in the upper frame before the first copy is visible (about 0:28.5), and 0:26.6-0:28.4 is quiet again. This is v1 F01/F02 moved earlier and made longer. The editor's own problem 1 says so. The "< 1 % run" test the notes cite passes only because the strip and specks move. | p3 under 2 % from 0:17.4 to 0:25.8 (mean 1.13 %), and under 3 % from 0:16.0 to 0:25.8. Grid metric: near-still 0:16.6-0:26.2, at most 4 of 16 cells active, all in the bottom row. Full-res diff 0:20.0 → 0:22.0: rows 40-600 have 0.0 % of pixels changing by more than 15 levels; all the change is in rows 600-720 (`diff20_22.jpg`). Image motion 1-6 px/s (`an3.txt`). `strip_build.jpg`, `sh/sheet_0.jpg`, `sh/sheet_20.jpg`. |
| R2-02 | 0:13.55; 0:14.25 | 4 | **The "300x in two years" picture jumps instead of moving** (v1 F13, still open). The wall sinks smoothly from 0:12.4 to 0:13.5. Then, in one 0.1 s step, its whole top surface (about a third of the frame) vanishes, leaving a 1 px line. At 0:14.25 the slab reappears at its pre-vanish thickness in one step, and only then swells. So the shrink and the swell both pop at their key frames, on the key comparison of Act 1. At 2.4 m thick, the 2024 film should still read as a sheet over the city, not disappear. | 10 fps step difference of 24.7 (median 1.9) at 0:13.5→13.6 and 24.8 at 0:14.2→14.3, with 45 % of pixels changing in each. `t_shrink.jpg`. |
| R2-03 | 2:05.15; 2:05.35 | 4 | **The same pop in Act 4's swell.** At 2:05.15 the honey haze over the city vanishes in one step. At 2:05.35 the thin film becomes a thick slab in one step. The side-on swell after it (2:05.4-2:07.6) is now visible (v1 F07 mostly answered), but it starts from a jump. Same root as R2-02, probably the world function's sink/swell curve near the film state. | Step differences of 11.5 (median 2.2) and 26.2 (median 2.0), with 47 % of pixels changing in each. `t_swell.jpg`. |
| R2-04 | 1:23.6-1:25.0 | 4 | **"Time runs back" still can't be seen** (v1 F03, open). The timing is fixed: it starts after "power". But the camera plunges through the break looking straight down. The scale roughly doubles every 0.1 s, from cloud height to rooftops in 1.4 s. Within that:<br>• the honey wall disappears in one step at 1:24.15;<br>• the city changes from grey blocks to brick in about 0.2 s;<br>• the threads go out during the plunge.<br>No viewer can read "the deck sinks to a film and the rain climbs back up". It reads as a fast dive. | Step difference of 16.3 at 1:24.1→24.2, with 48 % of pixels changing. `t_rew.jpg` frames 1:24.0-1:24.4. |
| R2-05 | 0:25.0-0:26.2 | 3 | **The tidemark on "a tenth" is still not an event** (v1 F17, open). No glint is visible anywhere along the strip during "tenth" (0:25.45). A thin dark line appears at the strip's top at about 0:26.0, after the word. | `glint.jpg` (5 fps crops, 0:24.8-0:28.2). |
| R2-06 | 0:19.5-0:38.5 | 3 | **"All public text written by people" reads as five foreign phrases.** The frame holds only the Arabic, Chinese, Devanagari, Cyrillic and Greek snippets. The Arabic and Greek are cut by the frame edges. Every row of the ruler repeats the same five. The novel line, encyclopedia line, headline, forum post, recipe and code that make the plan's "all kinds of writing" never enter frame in Act 1. A normal viewer sees exotic scripts, none of which they can read, not "everything ever written in public". The editor lists this as a boards-only problem, but it is the camera framing, so it will carry. | `crop_strip22.png`; `sh/sheet_20.jpg` 0:29-0:38. |
| R2-07 | 1:05.5-1:09.6 | 3 | **Common sense: on "the token stream is a general form of intelligence", the rain becomes an opaque striped curtain** that hides the city past the meadow. Then, rising through the break, it reads as a brown striped dome under a honey sky (1:08-1:09.6). It reads as an object, not as rain under a cloud. The deck it falls from isn't recognisable in these frames. | `dome.jpg` (1:06.5, 1:08.0, 1:09.0); `sh/sheet_60.jpg`. |
| R2-08 | 1:10.4-1:12.9 | 3 | **Line 23 ("...processing language at this scale") still shows no scale** (v1 F21, partly fixed). For the whole clause the frame is a uniform peach cloud top to the horizon. There are no lights under it and no gaps over sea or hills. The dark gaps arrive only from 1:13.0, on "Think about it". | `dome.jpg` (1:10.5, 1:12.0); `sh/sheet_60.jpg`. |
| R2-09 | 1:17.4-1:19.6 | 3 | **On "the start of a cognitive revolution" the picture doesn't change.** The planned warm honey points inside the blue lights are absent: 0 warm pixels at 1:19.4, during "cognitive". The night field only drifts until 1:19.6. Then the token layer returns as a flat peach shape sweeping up from the bottom, which reads as land or dawn, not as cloud. | Warm-pixel count (R−B > 60, R > 150): 0 at 1:18.0 and at 1:19.4 (`honeypts.png`); `t_earth.jpg`. |
| R2-10 | 1:32.2-1:34.0 | 3 | **Line 29 still opens on bare desk** (v1 F10, partly fixed; editor's problem 3). The paper slides off frame in about 0.5 s (1:32.2-1:32.8), which is rushed. Then the frame is flat brown desk with dark bands passing for 1.2 s, and completely featureless for 1:33.3-1:33.9. This is during "building AI models that could understand". The dictionaries arrive at 1:34.0. | Step differences of 31.3, 24.8 and 25.2 at 1:32.7-1:33.0 (median 7.9); `t_tilt.jpg`. |
| R2-11 | 0:49.4-0:52.2 | 3 | **Line 17's translation misses its words.** "Llego el martes." shows at 0:50.2 and has risen out of the window by 0:50.8, so it is readable for about 0.5 s in a handwriting face. During "are read in another" (0:50.93-0:51.85) the window is empty. "I arrive on Tuesday." forms at 0:52.0-0:52.2, after the line has ended, over "And it all adds up". | `t_lang.jpg` 0:50.2-0:52.2; `span.png`. |
| R2-12 | 0:53.6-0:55.8 | 3 | **Scale: "millions of hours of speech become text" is shown as two or three faint sound-rings,** about 15 px at 720p, over a city in rain. The plan's wave of rings rising from many windows (R5-12) can't be seen, so the animatic can't check it. | `r55.png` (rings at about x 960/1240, y 365/385). |
| R2-13 | 1:53.1-1:58.0 | 3 | **Scale: "learn from vast collections of text" is shown as three to six cream dashes** drifting into the room and along the facade. The source and the path are now right (v1 F09 and F34 fixed), but the amount says "a trickle", not "vast". | `streams.jpg` (1:53.6, 1:55.8, 1:56.6, 1:57.4, 1:57.9). |
| R2-14 | 2:19.7-2:19.95 | 3 | **The end camera whips from window to aerial in about 0.25 s.** It rises about two frame heights in two drawing steps, and the rest of the message ("Meet me by the / at six.") disappears with it, so it reads as a jump. The opening's matching rise (0:01.9-0:02.4) moves about a quarter-frame per step; this one is about four times faster. The "river" lift itself is on "turn" (2:19.66): correct. | Step differences of 14.0-16.5 at 2:19.6-2:20.0, with 49-57 % of pixels changing; `t_riv.jpg`, `river.jpg`. |
| R2-15 | 0:02.5-0:05.3 | 3 | **Rising-word dashes cross the must-read hero line** (v1 F33, partly fixed). White glyph-texture dashes pass behind and through "hamburger near me?" through most of line 2. This breaks the gate's "no line or particle crosses text". | `hero_crops.jpg` (0:02.6, 0:03.0, 0:03.5, 0:04.0, 0:04.5). |
| R2-16 | 0:02.2-0:02.7 | 2 | **The hero line's glyph bottoms sit on the afterglow and lavender bands** during the re-flow (v1 F16, mostly fixed). Local box contrast is 2.5:1 at 0:02.3. Where glyph bottoms overlap the peach band it is about 1.4:1. It lasts about 0.5 s (v1: about 2 s). From 0:03.0 it is 4.8-5.0:1. | WCAG measure on `f/o2.3.png`, `f/o2.6.png`, `f/o3.0.png`; `hero_crops.jpg`. |
| R2-17 | 0:45.6-0:46.8 | 2 | **Line 15: the voice is only a phone-to-ear pose, and the lease flies off early.** No sound-rings rise from room 2 on "A voice". The lease's fan of pages flies up and out of frame 0:46.2-0:46.8, before "a long document" (0:47.15). Its fast travel causes the step pops at 0:46.5-46.7. | `t_voice.jpg`; `voice_full.jpg`. |
| R2-18 | 0:08.1-0:08.2; 0:09.05 | 2 | **Split artefacts.** "ham·bur·ger" capsules overlap each other and "near" for two drawings. "near", "me" and "?" vanish in one step at 0:09.05 instead of sinking into the base (v1 F30, partly fixed: "ham bur ger" do sink). | `t_split.jpg`. |
| R2-19 | 1:15.0-1:15.65; 1:28.35; 1:53.65 | 2 | **In-world pops and drawing artefacts** (v1 F29 class, at new places):<br>• 1:15.65: the remaining land shapes vanish in one step;<br>• 1:15.0-1:15.6: white vertical hairlines (seams) cross the land;<br>• 1:28.35: the window's flat honey fill is replaced by the room in one step;<br>• 1:53.65: the whole room's light switches from grey to warm in one step. | `t_night.jpg`, `t_win.jpg`, `t_born.jpg`. Step differences: 25.0 at 1:28.3→28.4 (median 5.7); 11.6 at 1:53.6→53.7 (median 4.1, 71 % of pixels changing, no motion). |
| R2-20 | 1:59.0-2:03.0 | 2 | **Common sense: the newborn cloud reads as a setting sun.** A honey half-disc sits on the horizon line at dusk for 4 s. The stack-smoke confusion of v1 F22 is fixed. | `seed.jpg`; `sh/sheet_100.jpg` 1:59.0-1:59.5. |
| R2-21 | 1:01.6-1:04.6 | 2 | **The electron stream reads, but weakly** (v1 F08, mostly fixed). The station is large and left of centre and the pulses are visible. But the corridors are 2-3 px lines running along the horizon, the lamp wave is subtle under the still-dominant honey rain, and the plume is drawn as a white sail. | `elec2.jpg`. |
| R2-22 | 2:03.5-2:05.1 | 2 | **"The film spreads east" reads as brown haze or smog** settling on the city, not as a cloud layer forming. | `sh/sheet_120.jpg`; `t_swell.jpg`. |
| R2-23 | 0:00.8-0:01.0 | 2 | **The question pops in at the window centre** at 0:00.9 (it scales in over 0.1 s) rather than lifting off her screen. Her Enter press is drawn (v1 F37, partly fixed). | `t_open.jpg`. |
| R2-24 | 0:11.5-0:29; 2:06-2:08.5; 1:32.8-1:34.0 | 2 | **Flat fills posing as surfaces** (v1 F35, still open). The underside now has lobes, but the wall face is a flat gradient with faint billows, and the desk is a flat brown. Style frames must give these form. | Sheets. |
| R2-25 | 2:14.4-2:16.6 | 2 | **Line 38's figures are about 95-105 px at 1080p**, under the plan's 112-127. "Use" (his reply forming) and "live through" (the family passing a dish) can now be told apart, and the push never stops (v1 F25 fixed apart from size). | `end135.png` (seated figure about 65 px at 720p). |
| R2-26 | 0:50.2-0:50.7; 1:35.5-1:47 | 2 | **The handwriting faces pass em 63, but their x-height is small:** about 25 px at 1080p on the whiteboard and about 21 px for the Spanish. This is fine for the whiteboard, which is read for seconds. The Spanish is read for 0.5 s (see R2-11). | `wb.png`, `span.png`. |
| R2-27 | 2:19.7-2:20.0 | 2 | **"river" dips to 4.08:1** (the editor's own measure) while lifting across the window head into the rain, under the 4.5:1 rule. Median 5.05. | `logs/measure_report.txt`; `t_riv.jpg`. |
| R2-28 | 0:19.5-0:35 | 1 | **The strip's descenders are clipped** by its lower edge ("мир"). | `crop_strip22.png`. |

## The editor's v2 claims, checked

| Claim | Check |
|---|---|
| No dissolves; one world drawn every 0.1 s | **True.** No blended frames found. Single-step pops remain (R2-02, R2-03, R2-04, R2-19). |
| Stillness passes (no run under 1 % over 2 s) | **True but misleading.** The run test passes only because of the bottom strip. 0:16.6-0:26.2 is visibly still (R2-01), as the editor's own problem 1 admits. |
| "cup" blank until 1:39.13, complete 1:39.6 | **True**: the bead is visible at 1:39.2 and "cup" at 1:39.4-1:39.5. |
| Paper title em 63 from 1:30.67 | Consistent with the frames (the title fills at 1:30.5-1:31.0). |
| "river" lifts on "turn" (2:19.66) | **True** (lifted at 2:19.7). The camera move right after it is a fault (R2-14). |
| Line 3 own-board 70 %; lines 16 and 22 95-99 % | Not material. Line 22's picture does serve its words. |
| Tidemark deep honey with a travelling glint | **Not visible** (R2-05). |
| Earth at night "moves (cities, growth, honey points)" | The cities and growth move; **no honey points appear** during "cognitive" (R2-09). |

## v1 fault status

| v1 | Rank (v1) | Status in v2 | Note |
|---|---|---|---|
| F01 frozen wide 0:24.6-0:29.5 | 5 | **Open** | Now 0:16.6-0:26.2, 9.6 s (R2-01). |
| F02 still 0:20-0:22.7, push-stop-pull | 4 | **Partly** | The camera is now one steady pull-back with no reversal, but the picture is still still (R2-01). |
| F03 deck vanishes in one frame | 4 | **Open** | Vanishes in one step at 1:24.15, inside an unreadable plunge (R2-04). |
| F04 reversal during "multiplies" | 4 | **Fixed** | Starts 1:23.61. |
| F05 dissolve hides a world jump at 1:22.3 | 4 | **Fixed** | No dissolves. The descent into the break is continuous. |
| F06 dissolve to night before its word; near-black still | 4 | **Partly** | The fade now runs on "industrial revolution" (1:14.9-1:15.6), but ends in a one-step pop at 1:15.65 (R2-19). The dark frame lasts only about 0.5 s. |
| F07 Act 4 growth invisible | 4 | **Partly** | The swell is visible side-on (2:05.4-2:07.6), but starts with pops (R2-03), and the spread reads as haze (R2-22). |
| F08 electron stream doesn't read | 4 | **Partly** | Readable now; corridors and lamp wave weak (R2-21). |
| F09 streams converge from the sky into the 2017 windows | 4 | **Fixed** | Text comes from the neighbouring windows along the facade. The amount is wrong (R2-13). |
| F10 line 29 opens on bare floor | 4 | **Partly** | 1.2 s of flat desk after a rushed slide (R2-10). |
| F11 dormer set discontinuity | 4 | **Fixed** | Her block is one continuous building 0:42-0:54. |
| F12 "cup" before the question | 4 | **Fixed** | Verified. |
| F13 "300x" barely reads; 3-frame film; pops | 3 | **Open** | Rank raised to 4: the shrink and swell still pop at the film state (R2-02). |
| F14 line 1 re-flow collision | 3 | **Fixed** | The lines step apart with no crossing. |
| F15 hero line in three places | 3 | **Fixed** | One line from rise to split. |
| F16 hero line contrast 1.5:1 for about 2 s | 3 | **Partly** | About 0.5 s at about 1.4-2.5:1 (R2-16). |
| F17 tidemark invisible | 3 | **Open** | R2-05. |
| F18 comparison collapses / subtitle bar | 3 | **Partly** | No longer a subtitle bar, and the billowed top stays visible above the ruler. The content now reads as foreign scripts (R2-06), and the honey wall barely shows through the rows. |
| F19 text metric unresolved | 3 | **Fixed** | The plan pins em ≥ 63. Spot measures agree within error (R2-26 note). |
| F20 rain covers part of the city | 3 | **Fixed** | Every roof in view is fed. |
| F21 line 23 shows no scale | 3 | **Partly** | The gaps arrive after the line (R2-08). |
| F22 token cloud reads as smoke | 3 | **Fixed** | The station is out of line. The cloud now reads as a sun (R2-20). |
| F23 arcs and "cup" early in line 32 | 3 | **Fixed** | Arcs draw 1:48-1:49.5; "cup" at about 1:50; the board fills from 1:52.5. |
| F24 "river" lifts early | 3 | **Fixed** | Lifts on "turn". New camera whip after it (R2-14). |
| F25 line 38 still; figures tiny | 3 | **Partly** | The push is continuous and the actions are distinct; figures are under plan size (R2-25). |
| F26 line 34 flat honey block | 3 | **Fixed** | Window and brick in frame. |
| F27 thread has no source | 3 | **Fixed** | The thread enters from above a camera looking down: plausible. |
| F28 room answers late | 2 | **Partly** | Rooms 2 and 3 are on time. Room 4's English lands after its line (R2-11). |
| F29 pops inside boards | 2 | **Partly** | The old pops are gone; new single-step pops appear (R2-02, R2-03, R2-04, R2-19). |
| F30 beads fade instead of sinking | 2 | **Partly** | "ham bur ger" sink; "near me ?" vanish in one step (R2-18). |
| F31 ribbon appears fully formed | 2 | **Fixed** | The strip fills up 0:18.5-0:20.1 (the sheets feeding it are specks: R2-01). |
| F32 threads in front of open sky | 2 | **Fixed** | The deck has no visible end. |
| F33 rising words as bars, crowding the hero line | 2 | **Partly** | They are glyph texture now, but still read as dashes and cross the hero line (R2-15, raised to 3). |
| F34 old-town text drawn as capsules | 2 | **Fixed** | Cream dashes. |
| F35 flat fills | 2 | **Open** | R2-24. |
| F36 dive through the ruler fast | 2 | **Fixed** | 0:35.8-0:38.4 reads as a push through the same rows. Acceptable. |
| F37 question already floating at frame 1 | 2 | **Partly** | The Enter press is drawn; the line pops in at the window centre (R2-23). |
| F38 industrial lights as discs | 2 | **Fixed** | Clusters of points along the land. |
| F39 sun disc over night land | 1 | **Fixed** | Gone (but see R2-20 for a new sun-like read). |

Totals: 20 fixed, 14 partly, 5 open (F01, F03, F13, F17, F35).

## What to fix before layout (in order)

1. **Act 1, lines 6-8 (0:16.6-0:28.4)** (R2-01, R2-05, R2-06).
   - Every 2 s the upper frame needs a visible event, which the plan has to supply:
     - nearer and larger sheets rising across the wall face;
     - a visible build of the strip;
     - a glint that actually crosses the frame on "tenth".
   - Reframe so that the English-language snippets are in view.
2. **The sink/swell curve near the 2024 film** (R2-02, R2-03). The film must stay visible as a sheet over the city, and the slab must grow from it continuously, both at 0:13.5-0:14.3 and at 2:05.1-2:05.4.
3. **The rewind (1:23.6-1:25.0)** (R2-04). Slow the plunge or hold a side view while the deck sinks and the beads climb back. Then descend. No one-step vanish.
4. **Pictures that miss their lines** (R2-07 to R2-13):
   - make the curtain and dome read as rain under a cloud;
   - show scale on line 23;
   - show the honey points on "cognitive";
   - frame line 29's opening;
   - time the translation to "are read in another";
   - make the speech rings and the "vast" text stream visibly many.
5. **Camera speed and pops** (R2-14, R2-19): cap the end rise to the opening's rate; remove the one-step light, window and land pops.
6. **The rest** (rank 2/1): fix before style frames.
