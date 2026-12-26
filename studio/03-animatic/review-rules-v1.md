# Quadrillion animatic: rules review v1 (fresh reviewer)

Reviewed: `animatic.mp4` (2:25.4, 4,362 frames, 1280x720, 30 fps, voice v8 take 01), against `/mnt/project-files/quadrillion/review-gate-checks.md`, the client's standing notes and shot plan rev 4 (for intent only). Drawing polish was not judged. Only things that will carry into previz/production were: timing, camera, motion, flows, text, continuity, and whether each picture serves its line.

**Verdict: not ready to sign off for layout.** 1 rank-5 fault, 11 rank-4, 15 rank-3, 11 rank-2, 1 rank-1 (39 in all). All 11 of the editor's known problems are real. Two of them are worse than the notes say. 28 further faults are not in the notes.

Ranks: **5** a basic fault the client has named before, obvious at first viewing, which carries into production as planned. **4** obvious to a normal viewer, or it breaks a gate rule in a way the plan itself causes. **3** clearly wrong once noticed. It must be fixed before layout, or the animatic can't check that part of the plan. **2** an artefact of this animatic or of the boards that is easy to fix, but it must not carry over. **1** cosmetic.

## How it was measured

- **Frame difference.** The whole film was decoded at 320x180 grey (`/tmp/rv/all.raw`). The script measured:
  - p3: the share of pixels that change by more than 6 levels per 0.1 s (one drawing step);
  - the share that change over 0.5 s and over 2 s;
  - a 1-frame mean absolute difference, to find pops.
- **Image motion.** Phase correlation every 0.5 s gave the global image speed. It resolves to about 8 px/s at 720p, so "≤8 px/s" means visibly still.
- **Board schedule.** `moving_boards.py --schedule` gave the board changes (0.4 s dissolves). `campath.cam_at(t)` was sampled at every pop, so I could tell drawing pops from camera jumps. The camera is continuous at every pop listed below, so each pop is in the drawing.
- **Text.** Glyph extents were measured in full-frame PNGs. "Extent" means ascender top to descender bottom, at 1080p equivalent (720p × 1.5). The plan's "line height" metric is about 1.25x the glyph extent for Lora, and about 1.7x the cap height for Times. For example, the plan's "105 px" for "hamburger" measures 84 px in extent. Contrast is WCAG relative luminance, measured from text pixels against the local background.
- **Narration gaps** came from the words JSON (film time = WAV + 1.600 s).
- **Evidence images** (scratch, not in the repo): `/tmp/rv/c_*.jpg` (0.5 s sheets, 0:17 on), `/tmp/rv/s_*.jpg` (close sequences), `/tmp/rv/jumps.jpg` (pops), `/tmp/rv/elec.jpg`, `/tmp/rv/crop*.png`, and `/tmp/rv/flow.txt` (per-0.5 s motion log).

## Gate summary

| Gate rule | Result |
|---|---|
| Stillness (>2 s with no visible change) | **FAIL**: 0:24.6-0:29.5 (4.9 s), 0:20.0-0:22.7 (2.7 s), 2:14.4-2:16.6 (2.2 s); 1:14.4-1:16.2 (1.8 s, and near-black) |
| Move-stop-move | **FAIL** at camera level: C3's 8 m/s drift is ≤8 px/s on screen, so push-in → stop → pull-back → stop (0:16.8-0:29.5). The deck's shrink then swell at 0:14.2 is intended, but it pops (F13). |
| Rushed/choppy | Minor: 0:36.2-0:39.1 (F36). The C11 tilt is inside F10. The 10 fps drawing is an animatic artefact and is not counted. |
| Cuts | None. Every board change is a 0.4 s dissolve. **Five dissolves hide real discontinuities** of set, lighting or scale: 0:42.9, 0:54.3, 1:14.2, 1:22.3, 2:04.4 (F05, F06, F07, F11). Others hide object jumps or early reveals: 0:01.5, 0:07.25, 0:08.05, 0:09.3, 0:19.65, 1:37.87, 1:45.9, 1:51.1. |
| Scale logic / streams | **FAIL**: F08, F09, F20, F27, F32, F33 |
| Side notes / stickers / captions | Pass: no labels, years or counters. The room answers are diegetic. Common-sense risk: the ribbon reads as a subtitle bar (F18). |
| Text legibility | **FAIL**: contrast at 0:02.3-0:04.5 (1.5-1.6:1). Size at the wide ruler and on the whiteboard. The size convention is unresolved (F19). |
| Narration pauses | **Pass**: the longest gaps are 0.88 s (0:38.60), 0.86 s (1:23.61) and 0.85 s (1:59.56), all act breaks marked [break]. 0.80 s after "Let me say that again." is at the limit and reads naturally. 0.75 s after "Think about it." is the planned hush. |
| Picture complements line | **FAIL**: F04, F08, F10, F12, F21, F25 and others below |

## Faults

| ID | Time | Rank | Fault | Evidence |
|---|---|---|---|---|
| F01 | 0:24.6-0:29.5 | **5** | **The wide reads as a frozen frame for 4.9 s** across lines 8-9 ("That's about a tenth..." / "Let me say that again."). Editor's problem 1 gave 3.6 s; the measured span is longer. The first copy is not visibly rising until about 0:29.5, after line 9 has ended (0:28.44), so "said twice, shown twice" lands after its line. | p3 < 2% of pixels per 0.1 s from 0:24.60 to 0:29.50; < 1% for 0:25.53-0:28.50. The 0.5 s change is 1.2-2.6%. Image motion ≤8 px/s throughout (flow.txt). |
| F02 | 0:20.0-0:22.7 | 4 | **Second still stretch, not in the notes: 2.7 s** on line 7 ("...estimated at three hundred trillion tokens"). This is C3's "drift alone" between the push-in and the pull-back. Together with F01, C3 reads as push-in → stop → pull-back → stop. Numerically the drift never reaches zero, but on screen it does. | 0.5 s change 3.4-3.6%, image motion ≤8 px/s from 0:20.0 to 0:22.5; p3 < 3% for 0:19.9-0:22.8. Frames 0:20.0-0:22.5 are identical in `c_17.jpg`. |
| F03 | 1:22.3-1:23.1 | 4 | **The deck vanishes in one frame.** "Time runs back" is meant to read as the deck thinning to a bright film and clearing outward (line 5 in reverse). Instead, a full-thickness lavender lid with a hole snaps out of existence between frames 2492 and 2493. From above, the thinning cannot be seen at all. | 1-frame mean difference 32.2 at 1:23.07, the largest in the film; the neighbouring median is 5.5. The camera is continuous (z 2,721 → 2,635 m). `jumps.jpg` row 1. |
| F04 | 1:22.3-1:23.6 | 4 | **The picture runs backward while the voice says "multiplies".** The deck shrinks ("time runs back") during "an era that multiplies humanity's cognitive power" (1:21.02-1:23.61). The plan itself times it this way, so it will carry into production. The reversal should start after "power", in the act break. | Plan line 26: "From 1:22.3 the deck over this coast thins". Word times: "multiplies" 1:21.7, "power" ends 1:23.61. |
| F05 | 1:22.3 | 4 | **A dissolve hides a world jump.** It goes from Earth at night (dark land, blue-white clusters, honey centres) to a dusk lavender deck top over the lit city. Time of day, lighting and set all change in 0.4 s while the camera keeps descending. | `c_69.jpg` 1:21.5 → `c_82.jpg` 1:22.5. Board change L25b → L25c at 82.30. |
| F06 | 1:14.0-1:16.3 | 4 | **Editor's problem 8, worse than noted.** The dusk cloud field turns to night by a 0.4 s dissolve (1:14.0-1:14.4), before "the industrial revolution" (1:14.63). That is a dissolve hiding a lighting and world change. Then comes a near-black, near-still frame for about 2 s, with two tiny clusters, on the line's key clause. | 0.5 s change of 99.9% at 1:14.0. Then 3.4-3.9% per 0.5 s, image motion ≤24 px/s, and change confined to y 32-220 for 1:14.5-1:16.0. |
| F07 | 2:04.0-2:07.4 | 4 | **Act 4's growth is invisible.** The newborn cloud, still a small cloud on the horizon at 2:04.0, becomes the full ceiling over the camera by dissolve at 2:04.36. Neither the spread east (to 2:05.0) nor the 330x swell (2:04.9-2:07.4) can be seen. From below, the "film" and today's deck look the same: a uniform dark honey ceiling with rain on most roofs from 2:04.5. Line 36 ("how predicting the next word became agentic systems...") gets no visible change. | `c_121.jpg` 2:04.0 vs 2:04.5-2:07.0. |
| F08 | 1:01.4-1:04.6 | 4 | **The electron stream does not read**, on the film's thesis line ("If the electron stream was a general form of energy..."). The power station is about 60 px tall at the horizon. Its corridors are 1-2 px pale lines that run across the frame along the horizon, not toward the camera. No pulses are visible. The honey rain already covers the frame in front of it during "electron stream". The two utilities don't separate, so the comparison isn't shown. | `elec.jpg` (crops at 1:02, 1:03, 1:04); `s_f.jpg` 1:02.5. Plan §2.1 asks for wires of at least 3 px, pulses of 10-30 px, and lamps brightening west to east by 1:04.1. |
| F09 | 1:59.5-2:00.4 | 4 | **Streams converge and cross from nowhere.** About 12 straight cream lines run from the sky above the roof into the two windows, crossing each other and the facade, with no visible source. Honey up-light dashes share the same space. This is the class of fault the client called objectively wrong on Dec 21. The plan's source is the neighbouring old-town windows, over the lane. | `/tmp/rv/f/t119.600.png`; `s_i.jpg` 1:59.6, 1:59.8. |
| F10 | 1:31.8-1:35.2 | 4 | **Editor's problem 3, confirmed.** For about 3 s of line 29 ("By then, building AI models that could understand and translate language...") the frame is bare floorboards and a blank wall. The C11 tilt also races across them (1:32.0-1:32.6). The translations arrive only at 1:35-1:36. | `c_82.jpg` 1:32.5-1:34.5; `s_k.jpg` 1:32.0-1:32.9. |
| F11 | 0:42.7-0:43.1; 0:54.0-0:54.5 | 4 | **The set is discontinuous at both ends of the dormer scene.** Editor's problem 6 covers only 0:54.3. At 0:42.7 the camera, descending behind a near roof, faces a generic block with four big windows. The dormer row then dissolves in (0:42.9-0:43.1). The same happens in reverse at 0:54.3, where the plain block shows under the dissolve and the roof planes jump at 0:54.07. | `s_i.jpg` 0:42.4-0:43.15; `jumps.jpg` last row. 1-frame difference 13.7-14.7 at 0:54.07 and 0:54.17. |
| F12 | 1:37.8-1:39.6 | 4 | **The answer appears before the question.** "cup" fades into the blank at 1:37.8-1:38.0, in the L29b → L30 dissolve. The plan has it on "next word" (1:39.13). So "She poured coffee into her ___" is never on screen with its blank during its reading time (1:38.1-1:39.6). The bead that should settle and open into "cup" isn't drawn. The film's first prediction is given away, the same kind of early reveal the client rejected for the end question. | `s_h.jpg` 1:37.7 (blank) → 1:37.8-1:38.0 ("cup"). |
| F13 | 0:13.0-0:14.3 | 3 | **The key "300x in two years" picture barely reads.** From above, the shrinking deck is a lavender lid whose thickness change is hard to see. The 2024 film (the "it was this small" frame) shows for only 3 frames (0:14.20-0:14.29) as a bare honey line. Then the whole lid pops back. The shrink plays on "Its monthly processing", so a first-time viewer sees it shrink before they hear "grew". | 1-frame differences of 15.1 at 0:14.17 and 0:14.27; the camera is static. `s_c.jpg`. |
| F14 | 0:01.5-0:02.4 | 3 | **Editor's problem 2, confirmed.** The line jumps sideways at the K01/L01 change (0:01.5, with a ghost "near me?" in the dissolve). "near me?" is printed over "hamburger" at 0:02.0-0:02.3. | `s_open.jpg` 0:01.5, 0:02.0, 0:02.1, 0:02.3. |
| F15 | 0:07.25; 0:08.05 | 3 | **Editor's problem 7, confirmed.** The hero line is doubled at 0:07.3, and the six beads smear and jump sideways at 0:08.1. Layout must carry one line from rise to rest to split. | `s_open.jpg` 0:07.3, 0:08.1. |
| F16 | 0:02.3-0:04.5; 2:19.8-2:20.3 | 3 | **Editor's problem 11, worse: the must-read line fails contrast.** The hero line (cream) crosses the peach afterglow band at **1.5-1.6:1**, against a required 4.5:1. That runs for about 2 s of the opening, not just "around 0:05". It is still mixed at 0:04.0 (median 2.5:1). "river" crosses the same band at about 2:20.0. | WCAG measure: 0:02.6 median 1.64:1; 0:03.0 median 1.64:1; 0:04.0 median 2.48:1. |
| F17 | 0:25.2-0:26.0 | 3 | **Editor's problem 9, confirmed.** The tidemark on "a tenth" is not a visible event. The frame changes by less than 1.5% of pixels per 0.5 s while it draws. It is part of F01. | Measured. A 6 px cream line on the cream ribbon edge (`crop26.png`). |
| F18 | 0:24.8-0:36.0 | 3 | **Common sense: the comparison collapses.** At the wide, the cream bar with one sentence on the frame's bottom edge reads as a subtitle bar. As the fill rises (0:30-0:36), the cream rows cover the whole visible wall: no honey glows through or beside them, and the deck's north end is the frame's right edge. "Google's month" disappears behind ten lines of "Chapter One. It rained.", which reads as a document, not as one volume against another. | `t34.000.png`; `c_30.jpg` 0:32.5-0:35.5. |
| F19 | 0:24.8-0:36.0; 1:38-1:50; also 0:45-0:54 | 3 | **Text size.** The plan's "px" is a nominal line height, about 1.25x glyph extent and about 1.7x cap height. Measured at 1080p equivalent:<br>• **Wide ruler** (recognition text, under the size rule): 54 px extent, cap about 42, nominal about 67. This is **below the plan's own 70**.<br>• **Whiteboard marker** (must-read "She poured coffee into her ___" and the callout): x-height about 24 px, ascender about 48 px.<br>• **Room answers:** "Running late." is 57 px extent, cap about 40; nominal about 73, which passes the plan.<br>• **Paper title:** cap about 43 px.<br>If the client's "63-70 px" means visible glyph height, every must-read item fails. The gate and the plan must state one metric (cap or x-height in px) before layout. | `crop26.png`, `t34.000.png`, `crop47.png`, `w99.png`, `t91.000.png`. |
| F20 | 0:56.4-1:01; 1:02-1:04.6; 2:05-2:09 | 3 | **Scale logic: rain covers only part of the city.** On "Billions of searches are answered..." and "One stream does all of this", the threads stop at a clear boundary. The near and right-hand blocks are dry, though the plan's honest form of "billions" is every roof in view fed. The same gap shows again in Act 4. | `s_f.jpg` 0:57.5 (no threads right of x ≈ 530/960), 1:02.5; `c_121.jpg` 2:05-2:09. |
| F21 | 1:07.6-1:12.6 | 3 | **Line 23 ("...processing language at this scale") shows no scale.** First it shows flat tan and honey planes (rising through the break). Then from 1:10.5 it is a pale lavender cloud top that fills the frame. There are no city lights through it, no other decks over other towns, and no clear gaps over sea or empty land until 1:13.5. A pop at 1:10.77 adds to it. | `c_69.jpg` 1:09-1:13.5. 1-frame difference 17.0 at 1:10.77; the camera is continuous. |
| F22 | 2:00.4-2:03.0 | 3 | **Common sense: the token cloud reads as the power station's smoke.** The newborn honey cloud sits directly in front of the four stacks and their plume, centred, for about 2.5 s. A normal viewer would read the honey cloud as coming out of the stacks, which mixes up the film's two utilities. The geometry is the plan's own: the station is due west of the 2017 building, and the camera faces west. Offset it in layout. | `c_108.jpg` 2:00.5; `c_121.jpg` 2:01.0-2:02.0. |
| F23 | 1:45.8-1:46.0; 1:51.1 | 3 | **Line 32's arcs and "cup" appear 2-4 s early, all at once,** by dissolve. The plan staggers the arcs over 1:47.9-1:49.8 and lands "cup" on "predicting the next word" (1:49.82). So the answer is on the board while "It could learn which earlier words mattered" is spoken. The board fill on "born" comes about 1.2 s early (1:51.1 vs 1:52.30). This animatic can't confirm the plan's board timing. | `s_h.jpg` 1:45.8 → 1:46.0. |
| F24 | 2:16.5-2:19.0 | 3 | **"river" lifts early and the message vanishes.** "river" is already ghosting out of the line at 2:18.5, about 1.1 s before "turn" (2:19.66). By 2:19.0 the rest of the message is gone rather than settling onto her screen. "Meet me by the river at six." is legible for only about 1.2 s (about 2:17.3-2:18.5), where the plan budgets 2:17.56-2:19.66. | `c_134.jpg` 2:18.5, 2:19.0. |
| F25 | 2:14.4-2:16.6 | 3 | **Near-still for 2.2 s, and line 38's distinction is unreadable.** On "how to use it, and how to live through it" the camera holds on three lit windows with no visible change. The people in them are about 45 px tall (the plan asks 140-500 px), so "talking to his screen" (use) and "family at dinner" (live) can't be told apart. | p3 < 3% for 2:14.40-2:16.60; image motion 0 px/s; `c_134.jpg`. |
| F26 | 1:56.6-1:57.4 | 3 | **Editor's problem 4, confirmed.** "Today, it is the T in ChatGPT" opens on a flat honey rectangle that fills the frame. A further pop follows at 1:56.97. | `s_i.jpg` 1:56.9-1:57.1. 1-frame difference 11.3 at 1:56.97. |
| F27 | 1:24.3-1:28.5 | 3 | **The thread has no visible source.** The thread to the 2017 window enters from the frame's left edge as a horizontal line, after the film has gone (F03). It reads as a laser pointing at a window, not as "the cloud's last light running down to it". | `c_82.jpg` 1:24.5-1:28.0. |
| F28 | 0:46.7-0:53.9 | 2 | **Editor's problem 5 is real, and minor.** Answers form 0.3-0.9 s after their lines. Room 4's English plays over "And it all adds up". It is acceptable, but should be checked in previz. During the dissolves two answers show at once (0:47.0). | `c_43.jpg`. |
| F29 | 0:10.17, 0:42.47, 1:31.67, 2:19.77-2:19.87 (also 0:54.07, 1:10.77, 1:56.97 above) | 2 | **Pops inside a board, with the camera continuous.** In each, the deck edge, horizon, near roof, page or facade jumps in one frame:<br>• 1:31.67: the paper shifts about 150 px and loses its body text;<br>• 2:19.77: the facade shifts and the deck appears.<br>These are board-draw artefacts, but each must be checked as continuous in layout. | 1-frame differences of 14.9, 18.5, 25.3 and 20.5 against neighbouring medians of 1.3-7.3. `jumps.jpg`; `s_g.jpg`. |
| F30 | 0:09.3-0:09.5 | 2 | **The six beads fade in place** instead of sinking into the base, so the flow has no destination. This is the L03b → L04 dissolve. | `s_b.jpg` 0:09.1-0:09.5. |
| F31 | 0:19.4-0:20.0 | 2 | **The ribbon appears fully formed by dissolve.** The gathered sheets are not seen settling into it, and the sentence arrives as a caption would. | `c_17.jpg` 0:19.5 → 0:20.0. |
| F32 | 0:40-0:42.5, 0:57-1:07, 2:20-2:24 | 2 | **Rain threads hang in front of open sky** right of the deck's north end, so they read as falling from nothing. Their sources are in fact above the frame. Keep threads inside the deck's silhouette in layout. | `s_d.jpg` 0:40.0, 0:41.5. |
| F33 | 0:03-0:05, 0:39.5-0:42.5, 0:56-1:07, 2:05-2:24 | 2 | **Rising words are drawn as plain white bars.** They read as sparks or streaks, not words. They cross the falling rain in the same screen space, and they crowd the must-read hero line at 0:03-0:05. | `s_open.jpg` 0:03-0:05; `s_d.jpg`. |
| F34 | 1:53.0-1:59.5 | 2 | **The old town's text is drawn as cream capsules,** the token shape, so it reads as pills or grains. That breaks the grammar where capsule means token and cream means words. | `s_j.jpg`. |
| F35 | 0:05.6-0:10, 0:10-0:35, 0:43-0:54, 1:07-1:13 | 2 | **Editor's problem 10, plus more flat fills.** There are flat fills posing as surfaces: the flat brown underside fills the frame around the split, and the dormer houses float in a flat purple void with no facade or roofs around them. Style frames must give these their form. | Sheets. |
| F36 | 0:36.2-0:39.1 | 2 | **The dive through the ruler is fast.** Rows pass at about 375 px/s (1080p) and the frame slides about 700 px/s at 0:38.5. This span has the highest sustained frame-to-frame change in the film. It fits "passing through again and again", but should be checked against the caps in previz. | 1-frame mean difference 22-28 over 0:36.8-0:38.6; `s_k.jpg`. |
| F37 | 0:00.0-0:01.7 | 2 | **The question is already floating in the window at frame 1.** The plan has her press Enter at 0:00.9 and the line lift off the screen. The opening action is not animated. | `s_open.jpg` 0:00.0. |
| F38 | 1:16.5-1:22.0 | 2 | **The industrial-age lights are drawn as translucent discs.** They read as cells or galaxies, not as cities at night, and the faint strings of light linking them are missing. | `c_69.jpg`. |
| F39 | 1:14.5-1:16.0 | 1 | A tan half-disc at the top centre reads as a sun or moon over the night land. | `c_69.jpg`. |

## The editor's 11 known problems

| # | Real? | Rank | Note |
|---|---|---|---|
| 1 Still wide 0:24.8-0:28.4 | Yes, worse | 5 | It is 4.9 s (0:24.6-0:29.5), and there is a second still at 0:20.0-0:22.7 (F01, F02). |
| 2 Line 1 re-flow collision | Yes | 3 | F14 |
| 3 Line 29 opens on floor | Yes | 4 | F10 |
| 4 Line 34 flat honey block | Yes | 3 | F26 |
| 5 Dormer answers late | Yes, minor | 2 | F28 |
| 6 No dormer row in city | Yes, twice | 4 | Also at 0:42.7-0:43.1 (F11) |
| 7 Hero line in three places | Yes | 3 | F15 |
| 8 1:14.4-1:16.1 still | Yes, worse | 4 | Also a near-black frame, and a dissolve to night before its word (F06) |
| 9 Tidemark illegible | Yes | 3 | F17 |
| 10 Flat fills read as boxes | Yes | 2 | F35 |
| 11 Line vs open sky / "river" vs afterglow | Yes, worse | 3 | Measured contrast 1.5-1.6:1 for about 2 s of the opening (F16) |

## What to fix before layout (in order)

1. **Re-plan C3 (0:16.8-0:35.4) so it never stops on screen.**
   - Give it a slow push through lines 7-9.
   - Launch the first copy on "again", as its own visible rise.
   - Make the tidemark a visible event.
   - Decide how the wall stays visible beside the ruler (F01, F02, F17, F18).
2. **Re-time the Act 2 → Act 3 turn** (F03-F06):
   - start the reversal after "power" (1:23.61);
   - make the night-to-dusk return a continuous change, not a dissolve;
   - show the thinning in profile, not from above;
   - keep the thread's source in frame.
3. **Show the thesis comparison** (F08): a readable station, corridors running toward the camera, visible pulses and lamps brightening, then the token rain on "the token stream".
4. **Streams:** text into the 2017 windows from the neighbouring windows, not the sky (F09). Rain on every roof in view (F20).
5. **Reveals:** animate "cup", the arcs and the river word to their planned words (F12, F23, F24). Fix the camera at line 29's start (F10).
6. **Show the Act 4 growth** (F07): the spread and the swell need a view that shows thickness (a side or edge view as the camera passes the deck's edge).
7. **Pin the text metric in px of cap or x-height**, then re-check the ruler at the wide, the whiteboard and the opening contrast (F16, F19).
