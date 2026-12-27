# Quadrillion animatic v4: rules review (fresh reviewer)

**What I reviewed.** `animatic.mp4`: 2:25.400, 4,362 frames, 1280x720, 30 fps. The drawings change on every 3rd frame (frames 3k-1 to 3k), so the drawing rate is 10 fps. The voice is v8 take 01, with film = WAV + 1.600 s.

**What I checked it against.**
- `/mnt/project-files/quadrillion/review-gate-checks.md`, read whole;
- shot plan revision 7 (`02-boards/shot-plan.md`): §2.3 text rules, §2.4 motion identity, §2.5 camera rules, the §4 rows and §7;
- `review-rules-v3.md`.

I did not make this cut. I did not judge drawing polish. I checked only what carries into production: timing, camera, motion, flows, text, and whether each picture serves its line. I re-measured the editor's notes, `measurements.json` and `logs/` rather than trusting them.

## Verdict: FIX

29 faults:

| Rank | Count |
|---|---|
| 5 | 0 |
| 4 | 3 |
| 3 | 8 |
| 2 | 13 |
| 1 | 5 |

**The v3 rank-4 faults.** Three of v3's four are fixed: the mushroom read, the dive-halt-whip, and the plume in the deck. v3's halt at 0:35 and its two whole-frame fades are fixed too. The fourth, the film's wipe (V3-02), is only partly fixed. It now reads as a floating slab seen from below, and then a straight edge that sweeps over the city.

**The three new rank-4 faults.** The editor's whole-frame measures missed all three:

1. **V4-01.** The camera stops three times as it pulls back from the board (1:51.4-1:54.8).
2. **V4-02.** The closing rooms land at a dead stop. The camera then stops again and restarts at full speed in one drawing (2:14.5-2:18.7).
3. **V4-03.** The newborn cloud pops to three times its width in one drawing (2:02.8).

**Why the measures missed them.** These faults are local, or are image-speed faults. Whole-frame step and unchanged-fraction tests cannot see them.

Rank scale (same as v1-v3):

| Rank | Meaning |
|---|---|
| 5 | A basic fault the client has named before, obvious at first viewing, carried into production by the plan. |
| 4 | Obvious to a normal viewer, or a gate rule broken in a way the plan or the world function (the code that draws each frame) causes. |
| 3 | Clearly wrong once noticed; must be fixed before layout, or the animatic can't check that part of the plan. |
| 2 | An artefact of this animatic or the boards, easy to fix; must not carry over. |
| 1 | Cosmetic. |

## How it was measured

- **Decode.** I decoded the whole film to 320x180 grey (`/tmp/rv4/all.raw`). The 1-frame mean difference is 7.44 on the 3k-1→3k phase and 0.03 on the other two phases. So every motion metric runs on the 1,454 drawings, at 10 fps.
- **Unchanged fraction.** For each 2.0 s window (21 drawings), I counted the share of pixels whose range stays under 10 levels (u10) and under 6 levels (u6).
- **Step.** For each 0.1 s step, I took the mean absolute difference and the share of pixels changing by more than 6 levels.
- **Jumps.** A jump is a step over 6 and over 2.5 times the ±1 s median, with more than 30 % of pixels changing.
- **Image speed.** OpenCV phase correlation on drawing pairs at 640x360, with a Hanning window, converted to px/s at 1080p. I report the response with each value. It is reliable on pans, the board, the rooms and the facades. It is unreliable on zooms and on the strip's periodic rows: response under 0.3 is not trusted.
  - A **stop** is image speed under 8 px/s with response 0.5 or more, preceded and followed within 1.2 s by more than 40 px/s.
  - A stop counts only if the frame's step also falls under 1.0, which shows nothing else moves.
- **Pictures.**
  - 1 fps contact sheets: `/tmp/rv4/sh/s1_0..4.jpg`.
  - 10 fps tiles of every flagged stretch: `/tmp/rv4/t/*.jpg`.
  - Full-resolution frames: `/tmp/rv4/f/` (the `o*`, `b*`, `s*`, `a*`, `p*`, `h*`, `g*` files).
- **Text.** I spot-checked em on full frames. The board handwriting's cap height is about 45 px at 1080p, or em about 69. "I arrive" has a cap of about 50 px, or em about 71. Both agree with the editor's values.
- **Narration and sync.**
  - Narration gaps come from the words JSON.
  - Voice sync was checked by audio onset at "Did" (1.75 against 1.733), "Three" (3.03 against 2.97) and "And" (39.46 against 39.43). All are within 0.06 s.

### The editor's measures, re-checked

| Editor's claim | My measure | Agrees? |
|---|---|---|
| Worst u10 0.77 at 2:17.8; 28 windows over 0.70 | 0.770 at 2:17.8; 28 windows over 0.70; 0 over 0.80 | Yes |
| Stretches with u10 over 0.60 | The same six stretches | Yes |
| Only the window dive is a whole-frame step over 60 % | Also 0:35.9 (60 %, the C4 push) and the planned fade to black, 2:24.6-2:25.3 (74-99 %) | Nearly. Neither extra is a fault. |
| Film: largest step 6.7 at 23 % | Largest step 6.70 over 2:02.8-2:03.6 | Yes, but the measure is blind to the local pop at 2:02.8 (V4-03). |
| Grid stillness: longest near-still run 0.3 s | Runs with step under 0.5 last 0.5-0.6 s: 0:00.0-0:00.6, 0:13.7-0:14.3, 0:16.6-0:17.1, 2:14.4-2:14.9, 2:18.1-2:18.6. Image speed is exactly 0 in each (response 0.93-1.00). | No (V4-02, V4-04, V4-05) |
| C3-C4 junction runs at 60-120 px/s | Steps 19.7-22.5 continuous through 0:34.5-0:35.6; no dip | Yes |
| Night land worst u10 0.39 | 0.39 at 1:16.4 | Yes |
| Reveals: "cup" 1:39.6; title em 63 inside "Need"; "river" on "turn" 2:19.7 | "cup" first drawn at 1:39.5 (after "next word" at 1:39.13); "river" lifts at 2:19.8 ("turn" at 2:19.66) | Yes |

## Gate summary

| Gate rule | Result |
|---|---|
| Stillness (over 2 s with no visible change) | **Pass** by the gate's wording. No 2 s window has more than 77 % of the frame unchanged. The stillest stretches are the rooms (0:50.2-0:52.8, 0.73) and the closing windows (2:17.3-2:19.9, 0.77). |
| Stop-start | **FAIL.** <br>• Three mid-move stops on the board pull-back (V4-01, rank 4). <br>• Land, stop and an instant restart at the end (V4-02, rank 4). <br>• Dead holds between the sink and the swell, and between the swell and the truck (V4-04, V4-05, rank 3). <br>v3's halt at 0:35 and the title halt are fixed. |
| Rushed or choppy | **FAIL** (minor). <br>• Five roof crossings of about 0.4-0.5 s, with 45-57 % of pixels per step (V4-13). <br>• The rest of the message collapses into the laptop in 0.2 s (V4-20). <br>• The paper widening is now continuous: no whip, steps 15-26. |
| Cuts, jumps, fades | **FAIL.** No hard cuts. But: <br>• the window dive is a dissolve through the honey window fill (V4-09); <br>• the seed cloud pops (V4-03); <br>• three local one-drawing pops (V4-15); <br>• the film arrives as a straight-edged sweep over the city (V4-07). <br>The fades on "industrial" and "cognitive" are fixed. The fade to black at 2:24.4-2:25.4 is the planned end and hides no change of set. |
| Scale logic, streams | **Pass with notes.** <br>• Rain lands on roofs only. <br>• Rings rise from every near window (0:54-0:55.5). <br>• The text stream feeds both 2017 windows from both sides. <br>• The plume stays under the afterglow band and the deck. <br>Notes: beads dribble down the outside of a facade (V4-14); the stream inside the room is still a band of streaks (V4-11). |
| Side notes, stickers, captions | **Pass.** All text is in the world. |
| Text size, title-safe, contrast | **FAIL** (rank 3 and 2). <br>• The contrast for the hero line, "hamburger" and "river" depends on a dark halo that plan §2.3 rule 3 forbids (V4-10). <br>• The board's sentences are still cut by the left edge (V4-18). <br>Every em I checked is 63 px or more. |
| Reveals before their words | **Pass.** |
| Narration pauses | **Pass.** It is the same take as v3. The longest gaps are 0.88 s (0:38.60), 0.86 s (1:23.61) and 0.85 s (1:59.56), all act breaks with a set-up. |
| Picture complements line | **FAIL** at three places, each read as something else: <br>• V4-06: the floating slab in Act 4, 2:03.0-2:04.6; <br>• V4-08: the gridded funnel on "cognitive revolution", 1:19.4-1:22.6; <br>• V4-11: the streaks on "vast collections". <br>Everywhere else the picture serves its line. The newborn cloud now reads as a small cumulus forming (1:59-2:02.7). |

## Faults

| ID | Time | Rank | Fault | Evidence |
|---|---|---|---|---|
| V4-01 | 1:51.4-1:54.8 | **4** | **The camera stutters as it leaves the board: three stops in 3.4 s.** The drift over the board (59 px/s at 1:49.9-1:51.0) eases to a stop. Then: <br>• **stop 1, 1:51.4-1:51.7:** 0-3 px/s, response 0.97-0.99, step 0.28-0.67; <br>• pull-back to 226 px/s by 1:52.5; <br>• **stop 2, 1:53.4-1:53.7:** 0-6 px/s, response 0.89-0.96, step 0.4-1.7; <br>• moves again to 70 px/s; <br>• **stop 3, 1:54.5-1:54.7:** 0-2 px/s, response 0.87-0.90; <br>• restarts to about 150 px/s, then backs out of the window from 1:55.9. <br>This happens over "The Transformer was born: a model of language that could learn from vast collections". It is the client's named move-stop-move fault, and §2.5 (continuity: speed never reaches zero) forbids it. The camera path in the board world causes it, at the C11 → C12 handover. The editor's grid and stillness measures can't see it, because the board stays drawn while the camera halts. | Phase-correlation table 1:49.9-1:56.0 (this review's log); `t/S.jpg`; `t/R.jpg`. |
| V4-02 | 2:14.5-2:18.7 | **4** | **The closing rooms: land, stop, move, stop, then an instant start.** <br>• **First stop.** The descent (1,183 px/s at 2:13.9) eases to 0 by 2:14.5 and stays at 0-3 px/s, step 0.22-0.47, for 0.5 s (to 2:14.9). Then it creeps (10-35 px/s). <br>• **The truck.** The camera trucks to her window, peaking at 524 px/s at 2:17.2. <br>• **Second stop.** The truck eases to a dead stop: 2:18.0-2:18.6, steps 0.79 → 0.02, image speed 0-2 px/s, response 0.98-1.00. This is the stillest moment in the film. <br>• **The instant start.** At 2:18.7 the camera starts at 68 px/s in one drawing (step 0.02 → 2.46), holds exactly 68 px/s to 2:19.7 (a mechanical linear move, no ease), then lifts into the end rise. <br>It plays under "a simple question: how could a computer turn a word into numbers". The reading hold for "Meet me by the river at six." is legitimate, but §2.3 allows reading text to drift under 300 px/s. The camera needn't stop, and it must never start without an ease (§2.4: continuous velocity and acceleration). The C15 path causes it. | Phase-correlation table 2:13.9-2:20.0; `t/X.jpg`, `t/U.jpg`. |
| V4-03 | 2:02.7→2:02.8 | **4** | **The newborn cloud pops to three times its width in one drawing.** At 2:02.7 the seed is a small flat-based cumulus, about 100 px wide on the 480 px frame (about 400 px at 1080p). At 2:02.8 it is a long flat cloud about 310 px wide (about 1,240 px). Then a dark underside appears under its left end (2:03.0). <br>The subject the viewer has watched form for 4 s jumps. It happens on "how one ability grew into another". The film's spread (R7-2, `film_extent`) starts at a non-zero width instead of growing from the seed. The editor's film measure (largest step 6.7 at 23 %) is whole-frame, and the cloud is about 4 % of the frame, so it can't see the pop. | `t/seedpop.jpg` (2:02.6-2:03.3, top 90 rows); `t/T.jpg`. |
| V4-04 | 0:13.7-0:14.3 | 3 | **The deck sinks, stops dead for 0.6 s, then swells**, mid-line on the 300× fact ("Its monthly processing grew..."). <br>• Over 0:13.8-0:14.3 the steps are 0.19-0.27 and 0.6-0.9 % of pixels change, with image speed 0 at response 0.97-0.99. <br>• The only motion is the hairline glint along the sheet's front edge (y ≈ 668 of 720). <br>The plan's own timing leaves the gap: the sink ends 0:13.70 and the swell starts 0:14.21. §2.5 says that where travel reverses, another component (a camera move) carries the speed through the turn. Nothing carries it here. This is the shot where the client named stepped growth on Dec 21. The fix is to keep the camera moving through the turn, or to overlap the sink's ease-out with the swell's ease-in. | `f/g14.png`; step table 0:13.5-0:14.5; `t/B.jpg`. |
| V4-05 | 0:16.6-0:17.1 | 3 | **The swell eases to a dead stop before the truck starts.** <br>• Steps are 0.17-0.48 and 0.5-1.3 % of pixels, with image speed 0-6 px/s at response 0.86-0.95, for 0.5 s. <br>• The truck then accelerates from 0 (26 → 121 px/s over 0:17.2-0:17.6). <br>The swell ends at 0:16.71 and C3 starts at 0:16.9 from rest. §2.5 requires position, velocity and acceleration to be continuous through every handover. It falls in the narration pause between lines, so it reads as a settle, but it breaks the plan's continuity rule. | Step table 0:16.5-0:17.6; `t/B.jpg`. |
| V4-06 | 2:03.0-2:04.6 | 3 | **The film seen from below reads as a floating brown slab with a cloud sitting on it.** The front is a dark-brown inverted trapezoid with a hard white top line and straight slanted ends, hovering over the city with the cumulus on its top surface (2:03.3). It then becomes a brown band across the upper frame with the cloud pasted onto it (2:04.2). <br>A normal viewer reads a tray, a hull or a flying saucer, not "a cloud ceiling forming". Plan §7 test 12 requires the opposite: "never as a wipe or a lid". This is the editor's problem 8. The straight edges are a board artefact, but the framing (camera under the front, the seed's head above the band) is the plan's (R7-2). | `t/film.jpg` (2:03.3, 2:04.2); `t/T.jpg`. |
| V4-07 | 2:04.7-2:05.3 (then to 2:06.3) | 3 | **The film's arrival still sweeps over the city as a straight edge** (V3-02, part). After the camera rises past the film's height, the film's lit front, a dead-straight full-width line, travels down the frame from about 59 % to 100 % of its height in about 0.6 s. It covers the city. From 2:05.3 to 2:06.3 the frame is the flat sheet under the sky. <br>It is slower than v3's 0.4 s wipe, and the steps are modest (7.0-8.5, 20-21 % of pixels). But it is still a hard horizontal edge replacing the world, which is the wipe read the no-cuts rule excludes. | `t/film2.jpg` (2:04.5-2:05.0); `t/T.jpg`. |
| V4-08 | 1:19.4-1:22.6 | 3 | **The break valley reads as a gridded funnel or stadium over the city**, under "this could be the start of a cognitive revolution, an era that multiplies humanity's cognitive power". The thesis line gets a large translucent bowl drawn with a wireframe grid, with a scalloped cream rim and the meadow and river visible through its hole (1:20.6, 1:21.2, 1:21.8). It reads as a colosseum, a basket or a lampshade, not "a soft valley in the cloud". <br>The grid lines are a drawing artefact. But the shape seen from above, a round 1 km hole with a rim 1.1 km wider and walls sloping 35°, is the plan's (§2.1 deck, R7-9). This is the editor's problem 7. | `t/q80.jpg`; `t/M.jpg` (1:19.4-1:20.6); `t/O.jpg`. |
| V4-09 | 1:28.5-1:28.8 | 3 | **The window dive is a dissolve.** The window opening is a flat honey fill. As the camera reaches it, the desk, dictionaries and paper fade in through that fill over three drawings (1:28.6 faint, 1:28.7 half, 1:28.8 solid), with 76-94 % of pixels changing per step. The casements are open (plan §3), so the room should be seen through the opening as it grows, not cross-faded in. §2.5: "No dissolve or fade hides a change of set". <br>v3 counted this only as a fast dive (V3-17, rank 2). The governed speed (R7-16) is fine. The fill dissolve is the fault. | `t/dive.jpg` (1:28.5-1:28.8); whole-frame steps 15.0-17.7 at 76-94 %. |
| V4-10 | 0:00.6-0:09.6; 2:19.8-2:25.4 | 3 | **The cream words now carry a dark halo, which the plan forbids.** The hero line, "hamburger" and "river" pass 4.5:1 only because of a soft dark glow drawn behind the glyphs (three rings out to 0.16 em). At full size it reads as a drop shadow (`f/h2.0.png`). <br>Plan §2.3 rule 3 says, in so many words, "Never a dark halo behind text". It places contrast by background instead (the underside held at luminance 0.13 or less with the mist cap). So the animatic no longer tests the plan's contrast method; it tests a style the plan rules out. <br>The plan must either change the rule (a director's decision), or the underside behind those words must be darkened and the halo removed. This decision carries into production. | `f/h2.0.png`; the editor's notes ("New in v4: a soft dark glow"); `logs/measure_v4_ring.txt` (3.7:1 and 4.15:1 before the halo). |
| V4-11 | 1:53.8-1:55.8 | 3 | **Inside the room, "vast collections of text" is still a thin band of streaks** (V3-08, partly fixed). The streaks no longer cover the stacks or the sentence. But the stream is a low row of short cream dashes under the board, at desk level, overlapping the board's bottom edge. It reads as scratches, not as text arriving, and it says "trickle" while the voice says "vast" (1:54.93-1:55.73). "Vast" is carried only once the camera is outside, from 1:56.0, on "of text". This is the editor's problem 6. | `t/strm.jpg` (1:54.5); `t/S.jpg`. |
| V4-12 | 1:12.8-1:20.0 | 2 | **The sea is a flat navy slab with ruler-straight edges, and the coast is a right angle.** From 1:13.4 to 1:15.8 the sea shows past the deck's east edge as a dark parallelogram standing up out of the beige plain. It reads as a black panel or a door on the cloud. From 1:16 the shore is two straight lines meeting at 90°, against the plan's "bent shore" (R7-9). The deck-top gaps are also angular polygons (1:14.6). These are board artefacts (fills and edges), but they must not reach layout. | `t/q80.jpg` (1:14.6); `t/M.jpg`. |
| V4-13 | 0:02.2-0:02.6; 0:41.8-0:42.3; 0:53.8-0:54.2; 2:13.4-2:13.9; 2:20.8-2:21.3 | 2 | **Five fast roof crossings.** Each time the camera skims a parapet, the roof slab sweeps the frame in about 0.4-0.5 s. Steps reach 15.6 at 49 % (0:02.4), 15.1 at 48 % (0:41.9), 8.7 at 27 % (0:54.3), 15.9 at 57 % (2:13.5), and 14.2 at 46-53 % (2:21.1-2:21.2). <br>Nothing has to be read during them. They read as quick swoops, which is the client's "rushed" family. The 1.4/s cap against the nearest surface allows high angular speed right over a parapet. More clearance over the roofline, or a slower crossing, would calm them. The end rise is much better than v3 (V3-10). | `t/A.jpg`, `t/H.jpg`, `t/K.jpg`, `t/U.jpg`, `t/W.jpg`. |
| V4-14 | 0:52.9-0:53.3 | 2 | **Beads dribble down the outside of the facade under room 3.** A row of four honey beads hangs under the sill (0:52.9), then they fall down the brick face toward a window below the frame, not on any thread (0:53.0-0:53.1). The grammar says a token never floats free and arrives only by roof thread and skylight. It reads as answers leaking out of room 3. This replaces v3's white card (V3-13). | `f/o53.0.png`; `t/beads53.jpg`. |
| V4-15 | 0:24.5→0:24.6; 1:14.6→1:14.7; 1:57.2→1:57.3 | 2 | **Three local one-drawing pops.** <br>• The dozens of sheets still rising under the strip vanish at once as its fill completes. <br>• The deck top's town light pattern (pale-blue patches and dots) switches off in one drawing at "industrial" (step 8.9 against 4.9 either side). <br>• The two 2017 windows' interiors (the board) become flat honey fills in one drawing as the camera backs out. <br>Each must be eased or tied to motion. | `t/pops.jpg` (rows 1-2); `t/S.jpg` (1:57.2-1:57.3). |
| V4-16 | 0:10.2-0:12.4; 2:09.4-2:10.2 | 2 | **The cliff's base line sweeps the frame as a ruler-straight edge.** In Act 1 it comes down from the top like a blind over the honey underside. In Act 4 it goes up, tilted. It is physically right as the camera leaves or re-enters under the deck, and slow (about 380 px/s). But the base edge is a hard straight line across the full width, so it reads as a curtain. The plan wants the base to read as cloud (lobes, wisps), never a lid. | `t/q10.jpg`; `t/B.jpg`; `t/U.jpg`. |
| V4-17 | 0:24.9-0:26.9 | 2 | **On "a tenth", the wall's billowed top touches the frame's top edge.** The crowns reach y 0-25 of 720, outside action-safe. The plan puts the top at +454 px (about 86 px from the top at 1080p), so "the whole wall on screen" holds only marginally. The comparison (one tenth against all of it) needs the top clearly inside the frame. | `f/o25.5.png`. |
| V4-18 | 1:41.4-1:47.3 | 2 | **The board's sentences are cut by the left frame edge while on screen** (V3-23, open). Fragments such as "tte.", "pis." and the honey "up" of "cup" sit at x = 0. The editor measured ring contrast at 2.6-4.4:1 in 18 frames where the boxes cross the edge. This is recognition text, which keeps the title-safe and contrast rules (§2.3 rule 7). Raised from rank 1 because contrast now fails there too. This is the editor's problem 1. | `f/b106.2.png`; `t/R.jpg`. |
| V4-19 | 0:49.6-0:50.1 | 2 | **The Spanish postcard is on screen for about 0.6 s** (V3-12, open). The plan accepts it as recognition text (no reading time owed). It is still too brief to see that it is Spanish before it rises out. | `t/K.jpg`. |
| V4-20 | 2:19.8-2:20.0 | 2 | **The rest of the message ("Meet me by the / at six.") collapses into the laptop in 0.2 s** as "river" lifts (V3-10, remaining part). | `t/W.jpg`. |
| V4-21 | 1:36.8-1:52.1 | 2 | **The board is still the quietest long passage** (V3-09). u10 is 0.60-0.73 for 15 s, with the worst at 1:37.5. It passes the gate: the drift is continuous to 1:51.0, and there is an event every 1-3 s. Secondary life is still owed in production. (Its end has the stops in V4-01.) | u10 table. |
| V4-22 | 1:10-1:15; 1:33.7-1:36.5; 2:05.3-2:06.3 | 2 | **Flat fills posing as surfaces** (V3-22, open): the deck top's beige plain, the reading table and its flat coloured slabs for closed books, and the film's top plain. The style frames must give them form. | Sheets. |
| V4-23 | 0:01.5-0:02.3; rooms 0:43-0:53, 2:14-2:20 | 2 | **Grey translucent blobs overlap the facades and cross the roofline into the honey sky.** They read as smoke or fog in front of the buildings. Whether they are the underside's wisps or tree crowns, they are drawn in front of a 22 m facade. | `f/h2.0.png`; `f/o53.0.png` (right side). |
| V4-24 | 1:56.0-1:57.0 | 2 | **The old town's text enters the room as long jagged white spikes.** They cross the top of the window opening to the board and read like scratchy lightning, not lines of glyph texture (the §2.1 rule for a far word: a cream line of glyph texture, never a plain bar). | `t/strm.jpg` (1:56.1). |
| V4-25 | 0:08.1 | 1 | **"hamburger" overlaps its three capsules for one drawing** (V3-24, open). The whole word in dark ink spans the capsule gaps. | `t/split.jpg`. |
| V4-26 | 0:19.5-0:35.4 | 1 | **The strip runs past both frame edges**, so its end glyphs are outside title-safe. This is by design (V3-25). | `f/o25.5.png`. |
| V4-27 | 0:13-0:17, 0:25-0:37, 2:00-2:07 | 1 | **The sky is drawn as flat horizontal bands**, with a hard darker band about 38 px deep along the top of the frame. It reads as a letterbox bar. Board artefact. | `f/g14.png` (rows 0-22 at 720p); `f/c123.png`. |
| V4-28 | 0:00.0-0:00.6 | 1 | **The film opens on 0.6 s of frozen frame** (step 0.0), then C1's push starts. The plan's "slow push" should be moving from frame 0. | Step table. |
| V4-29 | 2:05.3-2:08.2 | 1 | **"agentic systems doing jobs" shows the flat sheet, then the swelling wall**, with the city a thin strip under it. Plan §7 accepts this, carrying the line by the voice. Noted only because no job is visible. | `t/T.jpg`, `t/U.jpg`. |

## v3 fault status

| v3 | Rank (v3) | Status in v4 | Note |
|---|---|---|---|
| V3-01 mushroom cloud | 4 | **Fixed** | Motes leave the roof and windows and drift up-wind. A flat-based cumulus forms up and right, in open sky, with no column. But it pops wide at 2:02.8 (V4-03, new). |
| V3-02 film wipes the frame | 4 | **Partly** | From below it is now a floating brown slab (V4-06). From above, a straight edge sweeps the city in about 0.6 s (V4-07). Both rank 3. |
| V3-03 dive, halt, whip | 4 | **Fixed** | No hold and no whip: the steps run 15-26 continuously over 1:30.6-1:36.2, and the title drifts as it is read. The dictionary is whole by 1:33.3, and the board enters at 1:35.0-1:35.7. |
| V3-04 plume in the deck | 4 | **Fixed** | The plume stays under the afterglow band and well below the deck base in every frame of 1:01.5-1:07 (`t/plume.jpg`). |
| V3-05 halt at 0:35 | 3 | **Fixed** | Steps are 19.7-22.5 continuous over 0:34.5-0:35.6, then the push accelerates. |
| V3-06 two fades | 3 | **Fixed** | The tide moves down the frame (1:15.2-1:16.4), and honey blooms in the town lights. Largest steps are 10-14 at 33-40 %. A local pop of the deck's light pattern remains (V4-15). |
| V3-07 empty night land | 3 | **Mostly fixed** | Lights grow ×4 over 1:16.4-1:17.6 along the coast and in strings. Relief and rivers are drawn; u10 is 0.39. The coast is a right angle and the sea a flat slab (V4-12, rank 2). |
| V3-08 streaks in the room | 3 | **Partly** | They no longer cover the drawing, but still read as scratches on "vast" (V4-11, rank 3). |
| V3-09 quiet board | 2 | **Partly** | Ghosting added; u10 0.73 at 1:37.5 (V4-21). |
| V3-10 end rise | 2 | **Partly** | The roof crossing is calmer. The message still collapses in 0.2 s (V4-20). |
| V3-11 no voice input; slab | 2 | **Fixed** | Rings leave room 2 from 0:44.5. The lease rises as a fan of a dozen pages (`f/lease.png`). |
| V3-12 Spanish 0.5 s | 2 | **Open** | About 0.6 s (V4-19). |
| V3-13 white card | 2 | **Fixed** | The card is gone, but beads now dribble down the facade (V4-14, new). |
| V3-14 faint rings | 2 | **Fixed** | Rings are about 30-38 px at 1080p on every near window (`f/o54.6.png`). |
| V3-15 "at this scale" plain | 2 | **Mostly fixed** | The sea and the far land's lights give extent from 1:12.6. The plain itself is still flat (V4-22). |
| V3-16 rewind beads | 2 | **Mostly fixed** | Bright retreating tips are visible climbing the threads (`f/rw.png`). Still to confirm in previz (§7 test 15). |
| V3-17 fast window dive | 2 | **Replaced** | The speed is governed now, but the fill dissolves (V4-09, rank 3). |
| V3-18 warm tint pop | 2 | **Fixed** | No step spike at 1:53.9 (4.0 against its neighbours, 3.0-4.8). |
| V3-19 hero line on the band | 2 | **Fixed, by a forbidden means** | Ring contrast is 4.88:1 or more, through a dark halo (V4-10, rank 3). |
| V3-20 small figures | 2 | **Fixed** | Seated figures are about 195-225 px at 1080p (`f/e135.png`). |
| V3-21 "river" contrast | 2 | **Fixed, by a forbidden means** | 5.88:1 or more, through the halo (V4-10). The clear zone holds. |
| V3-22 flat fills | 2 | **Open** | V4-22. |
| V3-23 board sentences cut | 1 | **Open, worse** | Contrast fails at the edge too (V4-18, rank 2). |
| V3-24 capsule overlap | 1 | **Open** | V4-25. |
| V3-25 strip past the edges | 1 | **Open (by design)** | V4-26. |

**Totals.**
- **Fixed:** 13. Of these, 2 were fixed only through the halo: V3-19 and V3-21.
- **Mostly or partly fixed:** 7.
- **Open:** 4.
- **Replaced by a rank-3 fault:** 1 (V3-17).

**What moved between ranks.**
- **Out:** all four v3 rank-4 faults have left rank 4.
- **In:** three new rank-4 faults (V4-01, V4-02, V4-03).

## What to fix before layout (in order)

1. **V4-01, V4-02, V4-04 and V4-05: camera continuity.** Re-key the camera wherever its speed falls to zero mid-film:
   - the board pull-back (1:51-1:55);
   - the rooms' landing and the hold on the message (2:14.5, 2:18.0-2:18.7). Let the hold drift under 300 px/s, and ease every start;
   - the sink-swell turn (0:13.7-0:14.3) and the swell-truck handover (0:16.6-0:17.1). Let the camera carry speed through each.
   
   Add an image-speed stop test (phase correlation, response 0.5 or more, under 8 px/s between moves) to the measures. The grid test can't see these faults.
2. **V4-03: the film's birth.** `film_extent` must grow from the seed's own width with a continuous ease. Add a local-change (per-cell) jump test.
3. **V4-06 and V4-07: the film in Act 4.**
   - From below: billowed, lit front edges and no trapezoid, or a camera that does not frame the band as a slab under the seed.
   - From above: a front that is a soft, uneven cumulus edge, not a straight line sweeping the city.
4. **V4-08: the break seen from above.** Make it read as a soft valley: no grid, and lobed, honey-lit walls fading into the deck top. Or frame it less squarely.
5. **V4-09: the window.** Draw the opening open, so the room is seen through it as it grows. No honey fill to dissolve.
6. **V4-10: the halo.** A plan decision: amend §2.3 rule 3, or darken the underside behind the three texts and drop the halo.
7. **V4-11: the stream inside the room.** Draw lines of text arriving at reading-texture size, not dashes at the desk line.
8. **The rank-2 items before style frames, then the rank-1 items.**

## Evidence frames (scratch, not in the repo)

| Fault | File in `/tmp/rv4/` |
|---|---|
| Board pull-back stops (V4-01) | `t/S.jpg`, `t/R.jpg` |
| Closing rooms (V4-02) | `t/X.jpg`, `t/U.jpg` |
| Seed pop (V4-03) | `t/seedpop.jpg`, `t/T.jpg` |
| Sink, swell and truck holds (V4-04, V4-05) | `f/g14.png`, `t/B.jpg` |
| Film slab and sweep (V4-06, V4-07) | `t/film.jpg`, `t/film2.jpg`, `t/T.jpg` |
| Break funnel (V4-08) | `t/q80.jpg`, `t/M.jpg` |
| Window dissolve (V4-09) | `t/dive.jpg` |
| Halo and facade blobs (V4-10, V4-23) | `f/h2.0.png` |
| Room stream and streams in (V4-11, V4-24) | `t/strm.jpg` |
| Sea slab (V4-12) | `t/q80.jpg` |
| Roof crossings (V4-13) | `t/A.jpg`, `t/H.jpg`, `t/K.jpg`, `t/W.jpg` |
| Facade beads (V4-14) | `f/o53.0.png`, `t/beads53.jpg` |
| Pops (V4-15) | `t/pops.jpg` |
| Cliff edge (V4-16) | `t/q10.jpg` |
| "A tenth" (V4-17) | `f/o25.5.png` |
| Board edge (V4-18) | `f/b106.2.png` |
| Contact sheets | `sh/s1_0.jpg` to `sh/s1_4.jpg` |
| Paper move | `t/Q.jpg` |
| Plume | `t/plume.jpg` |
| Push | `t/G.jpg`, `t/push.jpg` |
| Rooms | `t/I.jpg`, `f/lease.png` |
| Rings | `f/o54.6.png` |
| Rewind | `f/rw.png` |
| Figures | `f/e135.png` |
