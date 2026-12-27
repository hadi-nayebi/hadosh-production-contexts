# Quadrillion animatic v5: rules review (fresh reviewer)

**What I reviewed.** `animatic.mp4`: 2:25.400, 4,362 frames, 1280x720, 30 fps, AAC mono. The drawings change between frames 3k-1 and 3k (the 1-frame mean difference is 7.10 on that phase and 0.03 on the other two), so every motion measure below runs on the 1,454 drawings at 10 fps. Voice: v8 take 01, film = WAV + 1.600 s.

**What I checked it against.**
- `/mnt/project-files/quadrillion/review-gate-checks.md`, read whole;
- shot plan revision 8 (`02-boards/shot-plan.md`): the R8 table, §2.3 text rules, §2.4 motion identity, §2.5 camera rules, §2.6 gate G1-G9, and the §4 rows for lines pre-1 to 3, 5, 7-8, 13-17, 23-25, 30-36 and 38-40;
- `review-rules-v4.md` (every fault's status is in the table near the end).

I did not make this cut. I did not judge drawing polish. I checked only what carries into production: timing, camera, motion, flows, text, and whether each picture serves its line. I re-ran the editor's tools and re-measured the editor's notes rather than trusting them.

## Verdict: FIX

28 faults. One rank-4 and four rank-3 faults are open, so v5 can't lock.

| Rank | Count |
|---|---|
| 5 | 0 |
| 4 | 1 |
| 3 | 4 |
| 2 | 17 |
| 1 | 6 |

**What v5 fixed.** All three v4 rank-4 faults are fixed:
- **V4-01.** The board pull-back has no stop. Its slowest step is 29 px/s, at 1:54.2.
- **V4-02.** The closing rooms never stop. The slowest step is 24 px/s, at 2:14.6, and nothing starts without an ease.
- **V4-03.** The seed cloud no longer pops. Its screen width grows at most 1.23 × per drawing over 2:03.1-2:03.9.

Five of v4's eight rank-3 faults are fixed or mostly fixed: V4-04, V4-05, V4-07, V4-09 and V4-11. The re-run G8 finds no stop and no uneased start.

**What still blocks it.**
1. **V5-01 (rank 4).** The halo is gone, but the clear zones now show as dark patches:
   - a smooth, textureless dark disc behind "river", with a rain-free column under it, for the whole closing shot (2:20.8-2:25.4);
   - a dark ellipse behind the hero line (0:02.5-0:07.3).

   Plan §2.3 rule 3 (revision 8) says the zone is feathered "so no dark patch shows".
2. **V5-02 (rank 3).** On the thesis line, the forming valley reads as a crater or hole punched in a plateau. The plan says the rim is wider than the frame from 1:21.5. As drawn, it is 45-57 % of the frame width until 1:22.2.
3. **V5-03 (rank 3).** The film seen from below reads as a flying saucer for about 0.7 s (2:03.2-2:03.9).
4. **V5-04 (rank 3).** At region scale the hill gaps are dark lens and boat shapes with rims and drop shadows, and later dark pits. A hard-edged dark polygon and a stepped coast sit beside them (1:09.5-1:16.2).
5. **V5-05 (rank 3).** The film's first and last typed messages grow off their screens at 2.0 × and 2.3 × in one drawing (0:00.7 → 0:00.8, 2:17.0 → 2:17.1). §2.4 allows 1.25 ×. The editor's notes describe the hero line's growth as "1.16 x per drawing", which is wrong.

Rank scale (same as v1-v4):

| Rank | Meaning |
|---|---|
| 5 | A basic fault the client has named before, obvious at first viewing, carried into production by the plan. |
| 4 | Obvious to a normal viewer, or a gate rule broken in a way the plan or the world function (the code that draws each frame) causes. |
| 3 | Clearly wrong once noticed; must be fixed before layout, or the animatic can't check that part of the plan. |
| 2 | An artefact of this animatic or the boards, easy to fix; must not carry over. |
| 1 | Cosmetic. |

## How it was measured

All scratch output is in `/tmp/rv5/` (not in the repo).

- **G8 and G9, re-run as they stand.**
  - Commands: `anim_camera_stop.py animatic.mp4 --out /tmp/rv5/g/g8` and `anim_local_jump.py animatic.mp4 --out /tmp/rv5/g/g9`. I read both scripts first. They only decode, measure and write under `--out`.
  - G8 output is identical to `logs/camera_stop_v5.txt`: 0 stops, 0 uneased starts, 13 lurches.
  - G9's event list is identical to `logs/local_jump_v5.txt`: 185 events, 0 whole-frame jumps.
  - G9 cannot test the 127 spike steps it skips while the camera moves faster than 400 px/s. I looked at each of those passages by eye in 10 fps tiles: 0:01.8-0:02.3, 0:36.5-0:38.6, 0:41.5-0:43.2, 0:53.7-0:54.5, 1:22.5-1:25.5, 1:24.9-1:30, 1:57.2-2:00, 2:02.6-2:04.6, 2:10.4-2:14.7 and 2:19.4-2:21.7.
- **Whole-frame measures** (my own, from a 320x180 grey decode):
  - the unchanged fraction per 2.0 s window (u10, u6);
  - the step per drawing (mean |difference| and the share of pixels changing by more than 6);
  - jumps: a step over 6 and over 2.5 × the ±1 s median, with more than 30 % of pixels changing.
- **Camera speed.** From G8's per-step table (LK similarity fit, with phase correlation and its response beside it). Where the fit has few inliers, I tracked a subject's position by hand across full-resolution drawings (the closing window, 2:19.7-2:20.2).
- **Pops and growth.** Text and object widths measured on 1080p upscales, drawing by drawing. Before/after pairs at every large G9 event (`t/pairs1.jpg`, `t/pairs2.jpg`).
- **Text.**
  - Em from glyph heights and the fonts' own metrics. Liberation Sans Bold cap height is 0.688 em; the handwriting's "h" is 757/1024 em; Lora's cap height is 0.70 em.
  - Contrast against the ring 2-6 px round the glyphs, at its 95th percentile, using sRGB relative luminance.
- **Narration and sync.**
  - Gaps come from the words JSON + 1.600 s.
  - Audio onsets agree with it within 0.06 s: "Did" 1.750 against 1.73; "Three" 3.034 against 2.97; "And" 39.461 against 39.48; "If" 74.358 against 74.39; "In" 2:00.374 against 2:00.41; "And" 2:16.735 against 2:16.75.
- **Pictures.**
  - 1 fps contact sheets: `t/sheet1-4.jpg`.
  - 10 fps tiles of every flagged stretch: `t/w*.jpg`.
  - Full frames: `f/`.

### The editor's measures, re-checked

| Editor's claim | My measure | Agrees? |
|---|---|---|
| G8 0 stops, 0 uneased starts | Same (re-run) | Yes |
| G8: "8 of 1,453 steps under 10 px/s, never two in a row" | 8 steps: 0:01.0 (5.4), 1:14.2 (8.4), and six consecutive ones at 2:24.7-2:25.2, inside the fade | Count yes; "never two in a row" is true only outside the fade |
| G9 185 events / 0 whole-frame jumps, "none an unexplained pop of a subject" | Same list. But four classes are pops of a subject: <br>• the hero line's lift, 2.0 × at 0:00.8 (G9 0:00.9); <br>• her message's lift, 2.3 × at 2:17.1 (G9 2:17.1, 2:17.2); <br>• the eraser appearing and vanishing (G9 1:40.8-1:42.4); <br>• the grid lines vanishing at 1:25.2 | **No** (V5-05, V5-10, V5-11) |
| "the hero line growing off her screen (1.16 x per drawing)" | "hamburger" is 183 → 370 → 448 → 470 px wide over 0:00.7 → 0:01.0 | **No:** 2.02 × in one drawing |
| Worst u10 0.77 at 1:42.1; 39 windows over 0.70; none over 0.80 | 0.773 at 1:42.1-1:44.1; 39; 0. u6 at most 0.677 | Yes |
| Grid stillness: no runs over 1 s | Runs with step under 0.5: 0:00.2-0:00.6 and 0:13.7-0:14.3 (0.6 s, image speed 18-20 px/s) | Yes (V5-15 is a note) |
| Whole-frame steps over 60 %: 0:35.7-0:35.9 and 2:11.4-2:11.6 | 0:35.7-0:36.1 (60-62 %) and 2:11.2-2:12.1 (60-62 %, five steps); the fade 2:24.5-2:25.3 | Nearly. The second stretch is longer than noted (V5-18). |
| Contrast, no halo: hero 4.84, river 4.58 | Hero 4.80 (0:04.0), river 4.59 (2:22.0). But "near me?" is **4.38** at 0:02.1, against a pale patch on the facade | Mostly (V5-09) |
| Em: strip 65+, board 68.9-70, river 89+ | Strip: "STORM HITS" cap 44 px → em 64. Board: "h" of "her" 50 px → em 67.6. "river": glyph rows 68 px → em about 89 | Yes. The strip's margin is thin (64 against 63). |
| Window dive: largest step 12.1 at 27 % | No dissolve; the room is in the opening at every distance (`t/w0124.jpg`) | Yes |
| Reveals: "cup" 1:39.6; "river" on "turn" | "cup" after "next word" (1:39.13). "river" separates at 2:19.7-2:19.8 ("turn" 2:19.66). "Running late." is whole at 0:46.3 ("text" 0:46.40). "I arrive" forms 0:51.5-0:51.7 inside "another" | Yes |
| The newborn cloud forms and widens (R8-7) | It enters at the frame's top edge already a finished cumulus (1:59.0-1:59.3). Its screen width falls 421 → 298 px over 2:02.4-2:03.0 as the camera pulls back, then grows smoothly (at most 1.23 × per drawing) | The growth is fixed; the birth is not seen (V5-13) |

## Gate summary

| Gate rule | Result |
|---|---|
| Stillness (over 2 s with no visible change) | **Pass.** The worst 2 s window has 77 % of the frame unchanged: the erased board, 1:42.1-1:44.1. The longest near-still run (step under 0.5) is 0.6 s, at 0:13.7-0:14.3. Notes: V5-15, V5-19. |
| Stop-start | **Pass** by G8 (no stop, no uneased start). Notes: <br>• a one-drawing dip to 5 px/s at 0:01.0 (V5-16); <br>• the held film moves at only 18-20 px/s for 0.8 s (V5-15). |
| Rushed or choppy | **FAIL** (minor): <br>• the message collapses into the laptop in 0.4 s (V5-07); <br>• C14's roof crossing takes 0.7 s, against the plan's 0.75 s minimum (V5-17); <br>• the lifts off the screens (V5-05). |
| Cuts, jumps, fades, dissolves | **FAIL** (pops). No hard cuts, no dissolves, no whole-frame jumps. The only fade is the planned fade to black (luminance 108.7 at 2:24.3 → 10.8 at 2:25.2). Local pops: <br>• the screen lifts (V5-05); <br>• the eraser, and the end of a line that vanishes without the eraser passing it (V5-10); <br>• the grid lines (V5-11); <br>• the cliff's base lobes (V5-12). |
| Scale logic, streams | **Pass with notes.** <br>• The rain lands on roofs only, and the grid fans out from one plant. <br>• The words feed the 2017 windows from both sides, but pile into jumbles and still read partly as white streaks (V5-06). <br>• Straight vertical lines run over the region map (V5-22). <br>• Nothing crosses another flow. |
| Side notes, stickers, captions | **Pass.** All text exists in the world, and none repeats the narration. |
| Text size, title-safe, contrast, edge clipping | **FAIL** (rank 2): <br>• the son's reply leaves title-safe and is cut by the frame edge (V5-08); <br>• "near me?" is at 4.38:1 (V5-09). <br>Every em I checked is 63 px or more while read. |
| Reveals before their words | **Pass.** |
| Narration pauses | **Pass.** It is the same take as v4. The gaps of 0.85 s or more are 0.88 s (0:38.60), 0.86 s (1:23.61) and 0.85 s (1:59.56), all act breaks with a set-up; the hush after "Think about it" is 0.75 s. |
| Picture complements line | **FAIL** at: <br>• V5-02, the crater on "cognitive power"; <br>• V5-03, the saucer on "one ability grew into another"; <br>• V5-04, the boats and pits on "at this scale" / "Think about it"; <br>• V5-10, the wipe on "a way into the patterns of language"; <br>• V5-13, the cloud seen only after it has formed. <br>Everywhere else the picture serves its line. |

## Faults

| ID | Time | Rank | Fault | Evidence |
|---|---|---|---|---|
| V5-01 | 2:20.8-2:25.4; 0:02.5-0:07.3 | **4** | **The clear zones read as dark patches: the halo has been swapped for a dark background disc.** <br>• **"river".** It sits in a smooth, round, darker disc with none of the underside's lobe texture. Below it, a rain-free vertical column runs from the word to the horizon, about 440 px wide at 720p. The rain stops at the column's sides for no physical reason. This is the film's closing image, held 4.6 s into the fade. <br>• **Hero line.** It sits in a large smooth ellipse with the lobes removed, visibly darker toward its rim (0:03-0:06). <br>• **Measures at 2:22.0.** Zone median luminance 0.119 against 0.137 at the same height outside it; zone 95th percentile 0.162 against 0.214 and 0.243 outside. <br>§2.3 rule 3 (revision 8) asks for the zone "feathered over one more em so no dark patch shows". A normal viewer reads a spotlight or halo behind the word, the very read V4-10 removed. The plan's method (R8-11, `world` clear zone) causes it, so it carries into production unless the method changes: for example, darken the whole underside band rather than a disc, keep the lobe relief inside the zone, and let the rain pass behind the word at texture size. | `f/s142.03.png`; `f/s4.03.png`; `t/sheet4.jpg` (2:21-2:24); `t/sheet1.jpg` (0:03-0:06) |
| V5-02 | 1:21.4-1:22.6 | 3 | **The forming valley reads as a crater or a hole cut in a beige plateau** (V4-08, partly fixed). The grid and the bell are gone, and the honey grows in the town lights first (1:19.4-1:21.0, good). But the cloud then appears as a flat beige plateau with a lobed, hard-edged hole in its middle, the city seen through it. <br>• **The hole's width.** It is about 45 % of the frame width at 1:21.6, 57 % (x 220-955 of 1280) at 1:21.8 and about 60 % at 1:22.0. It reaches the frame's width only at the bottom edge, at about 1:22.4. <br>• **What the plan says.** R8-8 says the rim is 1,751 px at 1:21.4 and wider than the frame from about 1:21.5, "never seen as a hole from above". <br>• **What the viewer sees.** On the film's biggest claim, "an era that multiplies humanity's cognitive power", the viewer sees a crater. This is the editor's open problem 3. The animatic doesn't show the plan's frame, so either the camera path or the valley's geometry differs from what `r8_c8_c10.py` computed. Check it before layout. | `f/s81.83.png`; `t/w0119.jpg` |
| V5-03 | 2:03.2-2:03.9 | 3 | **The film seen from below reads as a flying saucer** (V4-06, partly fixed). The brown slab is gone. But while the disc is small it is a thin pale ellipse hanging in the sky, with the round clip-art cumulus sitting on its middle like a dome (2:03.4 is the clearest frame). The camera is outside and below the disc. From 2:04.0 it reads as a hazy layer. Line 35, "how one ability grew into another". This is the editor's open problem 2. Only a different vantage (under the disc, so it reads as a ceiling) or no visible dome while the disc is small removes the read. | `t/w0200.jpg` (2:03.2-2:04.0) |
| V5-04 | 1:09.5-1:16.2 (and 0:13.4-0:15.0) | 3 | **The region's shapes read as objects, not land** (R8-13 not met; V4-12, partly fixed). <br>• **The hill gaps.** At 1:10.5-1:13.6 they are dark lens shapes with bright beige rims and soft shadows below them: they read as boats or floating discs on a beige plain. At 1:13.8-1:16.2 they are dark pits or funnels. R8-13 asks for "soft openings with shaded cloud walls, lit streets and road lights on their floors, never striped ovals". <br>• **The dark polygon.** At upper centre (1:13.8-1:15.4) there is a large dark-grey polygon with straight edges: a hole or oil slick. <br>• **The coast.** It drops in stepped, straight vertical segments (1:14.5-1:15.4). <br>• **The 2024 film.** At 0:13.4-0:15.0 it carries three flat dark-blue ellipses near its far edge, read as puddles or holes in the film. <br>This plays under "is now processing language at this scale", "Think about it" and "the industrial revolution". This is the editor's open problem 4. | `f/s71.53.png`; `f/s74.53.png`; `f/s14.03.png`; `t/w0114.jpg` |
| V5-05 | 0:00.7 → 0:00.8; 2:17.0 → 2:17.1 | 3 | **The two typed messages pop off their screens.** <br>• **Hero line.** It appears at 0:00.7 at 183 px wide ("hamburger", 1080p) and is 370 px one drawing later: **2.02 ×**. Then 448 (1.21 ×), then 470. <br>• **Her closing message.** "Meet me by the river at six." grows from about 60 to about 140 px (tile scale) between 2:17.0 and 2:17.1: **about 2.3 ×**. <br>• **The rule.** §2.4 (revision 8): nothing "grows more than 1.25 × in one drawing … an arrival grows in or lands over 0.3 s or more". These are the film's first subject and the subject of its last line. <br>• **Logged as passes.** G9 flags both (0:00.9; 2:17.1, 2:17.2). The editor logged them as named movers, with a growth rate (1.16 ×) the film doesn't show. <br>• **Smaller cases.** The room answers grow 1.3-1.5 × per drawing as their beads gather (V5-23, rank 1). | `t/h07.png`, `t/hgrow.jpg`; `t/w0000.jpg` (0:00.6-0:01.0); `t/w0216.jpg` (2:16.9-2:17.1) |
| V5-06 | 1:53.6-1:55.8; 1:56.8-1:58.6 | 2 | **"Vast collections of text" arrives as word-piles; outside, as white streaks** (V4-11 and V4-24, partly fixed). <br>• **Inside.** The words are real now, but they land on top of one another: "auf der Matte" over "thank you", "nächste Woche" over "bonjour", "is open" over "thank you". At em of about 60-90 px they are the largest text in frame and illegible as a heap (1:54.0). They also cover the stacks' lower boxes. <br>• **At the windows.** The streams arrive as overlapping clusters ("translate this / how far? / danke / recipe", 1:57.2-1:57.6) across the casement leaves. <br>• **Outside.** At 1:57.7-1:58.6 the word-block bands read as white ropes or laser lines converging on the windows. <br>Spacing and z-order are easy to fix. They must not carry. | `f/w114.03.png`; `f/w117.83.png`; `t/pairs2.jpg` (1:57.2-1:57.6) |
| V5-07 | 2:19.8-2:20.2 | 2 | **The rest of the message still collapses into the laptop** (V4-20, open). <br>• "Meet me by the" is 265 px wide at 2:19.83, then 202, 120, 72 and 48 px at 2:20.23: 5.5 × in 0.4 s, with steps of up to 1.68 × per drawing. <br>• R8-3 says it "settles back onto her screen over 0.8 s (2:19.66-2:20.46), never collapsing". A geometric shrink over 0.8 s would be 1.25 × per drawing. <br>• At the same moment the camera accelerates from 78 px/s (2:19.4-2:19.6) to about 180, 375 and 450 px/s, measured by the window's travel (G8 lurches at 2:19.7 and 2:19.8). The turn into the end rise is abrupt. | `t/r2197.jpg`; `t/w0219b.jpg` |
| V5-08 | 2:16.5-2:17.1 | 2 | **The son's reply leaves title-safe at full size and is cut by the frame edge.** <br>• At 2:16.53 its right edge is at 1,868 px (title-safe 1,824); at 2:16.63, 1,905. <br>• At 2:16.7-2:17.1 it is clipped to "Bus 1 / at 7:4", then "B / at", while her message forms at the centre. So two must-read items are up, one of them clipped (§2.3 rules 2 and 7). <br>The truck south carries it out before it has shrunk onto the phone (plan: held 1.2 s, then shrinking). | `t/w0216.jpg`; cream-pixel extent at 2:15.13-2:16.73 |
| V5-09 | 0:02.0-0:02.2 | 2 | **"near me?" falls to 4.38:1** (ring 95th percentile 0.140) as the line crosses the facade below the parapet. There is a pale, soft patch on the stone behind it (V4-23 family). "hamburger" is at 4.66:1, and the whole line at 4.51:1 at 0:02.23. <br>Row 1 says the line stays 0.8 em or more above the roofline, with the underside only behind it. Here it is still on the facade, in front of the roof edge. G4 should log the reflow drawings (0:01.8-0:02.4). | `t/h213.jpg`; `f/h2.13.png` |
| V5-10 | 1:40.7-1:42.4 | 2 | **The erasure pops, and runs on the wrong words.** <br>• **The eraser.** A floating eraser with no hand appears from nothing at 1:40.8. It jumps back to the left at 1:41.2 → 1:41.3, vanishes at 1:41.7 → 1:41.8, reappears at 1:41.9 and vanishes at 1:42.3 → 1:42.4. <br>• **A pop.** The right third of "Le chat était assis sur le tapis." vanishes at 1:41.7 → 1:41.8 without the eraser passing over it. <br>• **The line.** The wipe starts on "offered a way into the patterns of language" (1:39.95-1:41.56): the viewer watches the example language being wiped while the voice says it opened a way in. Starting at "language" (about 1:41.6) and finishing by "So" (1:42.50) would give the clean slate for "a new architecture" without the contradiction. | `t/w0140.jpg` |
| V5-11 | 1:25.1 → 1:25.2 | 2 | **The pale-blue grid lines vanish in one drawing** as the camera descends toward the old town in the rewind. | `t/w0125.jpg` |
| V5-12 | 2:09.4-2:10.1 | 2 | **The cliff's base still sweeps the frame as a straight, tilted edge, and its hanging lobes rearrange in one drawing** at 2:09.5 → 2:09.6 (V4-16, partly fixed). | `t/w0209.jpg`; `t/pairs1.jpg` |
| V5-13 | 1:58.4-2:02.6 | 2 | **The newborn cloud is never seen forming.** <br>• **Its entry.** It slides in at the frame's top edge already a finished clip-art cumulus with a flat orange base (1:59.0-1:59.3). The motes rise toward it from the building, but the gathering happens above the frame, as row 34 designs. <br>• **No widening.** From 2:00 to 2:02.6 its shape is unchanged, and its screen width falls as the camera pulls back. Row 34 says "widening as it forms". <br>The viewer sees a cloud arrive, not the model's light becoming one. A small, visible gathering in frame (from 1:58.4) would carry "it is the T in ChatGPT". | `t/w0158.jpg`; `t/w0200.jpg`; seed-width table 2:02.4-2:04.0 |
| V5-14 | 2:04.8-2:06.2 | 2 | **From above, the film reads as a flat plateau or tray over the city, and its front sweeps down the frame in about 0.7 s** (V4-07, mostly fixed). The front is now curved and lobed, not a ruler line. But from 2:05.3 to 2:06.2 the frame is a flat honey band with a small bump (the seed's head) floating over the city. This is the editor's open problem 2. | `t/w0204.jpg` |
| V5-15 | 0:13.6-0:14.4 | 2 | **The held film is nearly still for 0.8 s** (V4-04, mostly fixed). <br>• The truck now carries it: image speed 18-20 px/s, phase correlation 12-15 px/s at response 0.98-0.99. That is above G8's 10 px/s floor. <br>• But it is 2 px per drawing on the sheet's faint texture: steps 0.19-0.27, 0.6-0.9 % of pixels. On a phone it will read as a hold, mid-line, on the 300× fact. <br>• R8-4 promised 42 px/s on the face, but the face isn't in frame while the film is held. Layout must not go slower than this; faster is better. | G8 table 0:13.5-0:14.5; `t/w0013.jpg`; `f/s14.03.png` |
| V5-16 | 0:00.9-0:01.1 | 1 | **The camera dips to 5.4 px/s for one drawing (0:01.0)** between the push and the crane. The plan designs 13.6 px/s as its slowest, at 0:01.17. It is not a G8 stop: one step, followed by an eased start (26, 70, 135 px/s). | G8 table 0:00.0-0:01.2 |
| V5-17 | 2:13.3-2:14.0; 0:41.7-0:42.1 | 2 | **Roof crossings** (V4-13, mostly fixed). <br>• **C4.** The parapet now takes about 1.4 s to cross (0:41.7-0:43.1). It enters at about 1,200-1,500 px/s, a G8 lurch from 196 to 1,103 px/s at 0:42.0. <br>• **C14.** The parapet crosses the frame in about 0.7 s (2:13.3-2:14.0; G8 lurch from 150 to 1,462 px/s). R8-18's rule is 0.75 s or more, and the plan computed 0.77 s. | `t/w0041.jpg`; `t/w0213.jpg` |
| V5-18 | 0:35.7-0:36.1; 2:11.2-2:12.1 | 2 | **The plan's G2 fails: whole-frame steps of 60-62 % of pixels**, against a limit of 60 % with only the fade excepted. There are four steps in C4's push and five in C14's descent over dense rain and roofs. Both are continuous moves (the editor's open problem 1). Either the plan's numbers or the moves must change, so the gate is met rather than waived. | Step table (`/tmp/rv5/step.npy`); `t/w0210.jpg` |
| V5-19 | 1:42.4-1:44.2 | 2 | **A near-empty white board for 1.8 s** under "So a team at Google built a new architecture" (V4-21, open). After the erasure, the frame is the bare board plus a 3 %-of-frame motif being drawn. u10 is 0.773, the film's worst. It passes the gate (under 0.80), but it is a mostly empty frame. Secondary life is owed in production. | `t/w0142.jpg`; u10 table |
| V5-20 | 0:02.5-0:07.0; 0:39-0:42; 2:20.8-2:24.4 | 2 | **The 8-20 px word-shaped blocks still read as little white bars with ticks** (trains, boats) at their real size. Where a real word cross-fades in, it sits stamped over a grey bar (for example "recipe" at 0:04.0). The rest of R8-9 works: real words read as words. Style frames should test the block at film size. | `t/words4.png` |
| V5-21 | 0:17-0:24 | 2 | **In Act 1 the coast is a ruler-straight diagonal**: the sea is a dark wedge across the lower right (0:22.0). R8-13's natural coast applies only to the region shots. | `f/s22.03.png` |
| V5-22 | 1:13.8-1:16.2 | 2 | **Straight vertical lines run up the region map** (7-8 faint full-height lines, probably threads seen from above the deck). They read as grid or guide lines over the land. | `f/s74.53.png` |
| V5-23 | 0:46.2 → 0:46.3; 0:48.5 → 0:48.6; 0:51.5 → 0:51.6 | 1 | **The room answers grow 1.3-1.5 × in one drawing** as they form from their beads. "12-month lease" goes from about 80 to about 120 px (tile scale). Ease them over 0.3 s. | `t/rooms_rev.jpg` |
| V5-24 | 1:10-1:16; 1:33.7-1:36.5; 2:05.3-2:06.3 | 2 | **Flat fills posing as surfaces** (V4-22, open): the deck top's plain, the reading table and its closed books, and the film's top. For style frames. | Sheets |
| V5-25 | whole film | 1 | **The animatic's audio peaks at -0.04 dBFS.** The production mix must meet -14 LUFS and -1 dBTP (explainer-audio-mix). Noted only so the voice stem isn't taken from this mix. | Decode of the AAC track |
| V5-26 | 0:49.4-0:50.25 | 1 | **The Spanish postcard is whole for about 0.35 s** (0:49.8-0:50.15) and visible for about 0.85 s (V4-19). The plan accepts it as recognition text. | `t/sheet2.jpg` |
| V5-27 | 0:19.5-0:35.4 | 1 | **The strip runs past both frame edges** (by design; V4-26). | `f/o25.5.png` |
| V5-28 | 1:48-1:52.5 | 1 | **The stacks' left column is cut by the left frame edge** (diagrams, not text). | `t/sheet3.jpg`, `t/sheet4.jpg` |

## v4 fault status

| v4 | Rank (v4) | Status in v5 | Note |
|---|---|---|---|
| V4-01 board pull-back stops | 4 | **Fixed** | 29-187 px/s through 1:50-1:57; G8 finds nothing. |
| V4-02 rooms: land, stop, instant start | 4 | **Fixed** | 24-33 px/s at 2:14.5-2:14.8 (a push); slowest 27.6 px/s at 2:18.3; no uneased start. The turn into the end rise is abrupt (V5-07). |
| V4-03 seed pops 3× | 4 | **Fixed** | At most 1.23 × per drawing (2:03.1-2:03.9). The birth itself is not seen (V5-13). |
| V4-04 sink, dead stop, swell | 3 | **Mostly fixed** | Moving at 18-20 px/s, but nearly still for 0.8 s (V5-15, rank 2). |
| V4-05 swell to truck halt | 3 | **Fixed** | 23-34 px/s through 0:16.5-0:17.1. |
| V4-06 film from below as a slab | 3 | **Partly** | Now a saucer while small (V5-03, rank 3). |
| V4-07 film's straight-edged sweep | 3 | **Mostly fixed** | Curved, lobed front over about 0.7 s; reads as a tray from above (V5-14, rank 2). |
| V4-08 gridded funnel | 3 | **Partly** | No grid, but it reads as a crater, and the rim is narrower than the plan says (V5-02, rank 3). |
| V4-09 window dissolve | 3 | **Fixed** | The room is in the opening at every distance. |
| V4-10 dark halo | 3 | **Replaced** | The halo is gone; a visible dark disc and a rain-free column replace it (V5-01, rank 4). |
| V4-11 streaks in the room | 3 | **Mostly fixed** | Real words, but piled into jumbles (V5-06, rank 2). |
| V4-12 sea slab, right-angle coast | 2 | **Partly** | Stepped coast, dark polygon, lens-shaped gaps (V5-04, rank 3); Act 1's straight coast (V5-21). |
| V4-13 fast roof crossings | 2 | **Mostly fixed** | C4 1.4 s; C14 0.7 s (V5-17). |
| V4-14 beads down the facade | 2 | **Fixed** | No bead off a thread at 0:52.8-0:53.5 (`t/w0052.jpg`). |
| V4-15 three local pops | 2 | **Fixed** | The sheets are absorbed (0:24.5); the deck's lights go with the tide (1:15.3-1:16.4); the 2017 interiors stay the room. New pops: V5-05, V5-10, V5-11, V5-12. |
| V4-16 cliff base ruler line | 2 | **Partly** | It has hanging lobes, but the edge is still straight and tilted at 2:09.6-2:10.0 (V5-12). |
| V4-17 "tenth" top at the frame edge | 2 | **Fixed** | Crowns at y of about 63 px or more at 1080p (`f/o25.5.png`). |
| V4-18 board sentences cut by the edge | 2 | **Fixed** | Erased before the drift; only the stacks' diagrams touch the edge (V5-28). The erasure has its own faults (V5-10). |
| V4-19 Spanish brevity | 2 | **Accepted by the plan** | V5-26, rank 1. |
| V4-20 message collapses | 2 | **Open** | 5.5 × in 0.4 s (V5-07). |
| V4-21 quiet board | 2 | **Open** | Now a near-empty board, 1:42.4-1:44.2 (V5-19). |
| V4-22 flat fills | 2 | **Open** | V5-24. |
| V4-23 grey blobs on facades | 2 | **Partly** | None on the room facades; a pale patch behind "near me?" at 0:02.1 (V5-09). |
| V4-24 jagged spikes | 2 | **Partly** | Word-shaped blocks, but still white streak bands at 1:57.7-1:58.6 (V5-06). |
| V4-25 "hamburger" over its capsules | 1 | **Fixed** | Each piece is inside its own capsule (0:08.2-0:08.4). |
| V4-26 strip past the edges | 1 | **Open (by design)** | V5-27. |
| V4-27 sky bands | 1 | **Fixed** | Smooth gradient; no dark band at the top. |
| V4-28 frozen opening | 1 | **Fixed** | 21-28 px/s from frame 0; a one-drawing dip at 0:01.0 (V5-16). |
| V4-29 "agentic systems" carried by the voice | 1 | **Accepted by the plan (§7)** | - |

**Totals.**
- **Fixed:** 13 (V4-01, V4-02, V4-03, V4-05, V4-09, V4-14, V4-15, V4-17, V4-18, V4-25, V4-27, V4-28, plus V4-29 accepted).
- **Mostly fixed:** 4 (V4-04, V4-07, V4-11, V4-13).
- **Partly fixed:** 6 (V4-06, V4-08, V4-12, V4-16, V4-23, V4-24).
- **Replaced:** 1 (V4-10, by V5-01).
- **Open or accepted:** 5 (V4-19, V4-20, V4-21, V4-22, V4-26).

**What moved between ranks.**
- **Out:** every v4 rank-4 fault.
- **In:** one rank-4 fault, V5-01 (the clear zone), from the R8-11 method.

## What to fix before layout (in order)

1. **V5-01, the clear zones.** Change the method, not just the numbers: no disc or ellipse with its relief removed, and no rain-free column. Lower the underside's luminance across the band the text sits in, keep the lobe texture inside the zone, and let the rain pass behind "river" at texture size (§2.3 allows 4 px and 5 % coverage). Then re-measure the ring contrast.
2. **V5-02, the valley.** Reconcile the drawn frame with `r8_c8_c10.py`: the rim must be wider than the frame from 1:21.5, or the camera must be inside the forming cloud. No plateau with a hole.
3. **V5-03 and V5-14, the film.** From below, no small ellipse with a dome on it. From above, a cloud top with relief, not a tray.
4. **V5-04, the region.** Hill gaps as soft openings with lit floors, no rims or drop shadows; no hard-edged dark polygon; a natural coast; no dark ellipses on the 2024 film.
5. **V5-05, V5-07 and V5-23, the text lifts, landings and settles.** Every one to 1.25 × per drawing or less: the hero line's lift over 0.3 s or more, her message the same, the settle over the full 0.8 s. Then correct the G9 log entries.
6. **V5-10, the erasure.** A hand, or the eraser entering and leaving the frame; nothing erased that the eraser doesn't pass; start on "language".
7. **V5-08 and V5-09, text.** Keep the son's reply inside title-safe until it has shrunk. Clear "near me?" of the pale patch, or keep it above the roofline as row 1 states.
8. **The other rank-2 items, then the rank-1 items.** For V5-18, a plan decision: slow C4's push and C14's descent to meet G2, or amend G2 with a stated reason.

## Evidence frames (scratch, not in the repo)

| Fault | File in `/tmp/rv5/` |
|---|---|
| Contact sheets | `t/sheet1.jpg` to `t/sheet4.jpg` |
| Clear zones (V5-01) | `f/s142.03.png`, `f/s4.03.png` |
| Valley (V5-02) | `f/s81.83.png`, `t/w0119.jpg` |
| Saucer and tray (V5-03, V5-14) | `t/w0200.jpg`, `t/w0204.jpg` |
| Region shapes (V5-04, V5-22) | `f/s71.53.png`, `f/s74.53.png`, `t/w0114.jpg`, `f/s14.03.png` |
| Text lifts (V5-05) | `t/h07.png`, `t/hgrow.jpg`, `t/w0000.jpg`, `t/w0216.jpg` |
| Word-piles and streaks (V5-06) | `f/w114.03.png`, `f/w117.83.png`, `t/pairs2.jpg` |
| Message collapse (V5-07) | `t/r2197.jpg`, `t/w0219b.jpg`, `t/w0219.jpg` |
| Son's reply clipped (V5-08) | `t/w0216.jpg` |
| "near me?" contrast (V5-09) | `t/h213.jpg` |
| Erasure (V5-10, V5-19) | `t/w0140.jpg`, `t/w0142.jpg`, `t/w01425.jpg` |
| Grid lines (V5-11) | `t/w0125.jpg` |
| Cliff base (V5-12) | `t/w0209.jpg`, `t/pairs1.jpg` |
| Cloud entry (V5-13) | `t/w0158.jpg` |
| Held film (V5-15) | `t/w0013.jpg` |
| Roof crossings (V5-17) | `t/w0041.jpg`, `t/w0213.jpg`, `t/w0210.jpg` |
| Word blocks (V5-20) | `t/words4.png` |
| Act 1 coast (V5-21) | `f/s22.03.png` |
| Room answers (V5-23) | `t/rooms_rev.jpg` |
| G8 and G9 re-runs | `g/g8.txt`, `g/g8_speed.npy`, `g/g9.txt`, `g/g9.jpg`; speed extracts in `g8tab.txt` |
