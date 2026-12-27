# Quadrillion animatic v6: rules review (fresh reviewer)

**What I reviewed.** `animatic.mp4`: 2:25.4, 4,362 frames, 1280 x 720, 30 fps, AAC mono. The drawings change between film frames 3k+2 and 3k+3 (1-frame mean difference 6.89 on that phase, 0.03 on the other two), so every motion measure below runs on the 1,454 drawings at 10 fps (film frames 0, 3, 6 ...). Voice: v8 take 01, film = WAV + 1.600 s.

**What I checked it against.** `/mnt/project-files/quadrillion/review-gate-checks.md` (read whole); shot plan revision 8.1 (`02-boards/shot-plan.md`: the R81 table, §2.3-§2.6, the §4 rows for the passages below); `review-rules-v5.md` (each fault's status is in the table near the end). I did not make this cut. I judged only what carries into production: timing, camera, motion, flows, text, and whether each picture serves its line. I re-ran the editor's tools and measured on my own rather than trusting the notes.

## Verdict: FIX

24 faults. Two rank-3 faults are open, so v6 can't lock.

| Rank | Count |
|---|---|
| 5 | 0 |
| 4 | 0 |
| 3 | 2 |
| 2 | 15 |
| 1 | 7 |

**What v6 fixed.** The v5 rank-4 fault is gone: no disc, ellipse, column or banner shows behind any text (V5-01). The valley no longer reads as a crater (V5-02), the film seen from below is a layer of small clouds (V5-03, below), the region has lit towns, no rims, no polygon and no stepped coast (V5-04), and the two typed messages lift over 1.0 s instead of popping (V5-05). The son's reply stays in title-safe, "near me?" clears 4.5:1, the region's vertical lines are gone, C14's parapet takes about 0.8 s, and the grid lines fade.

**What still blocks it.**
1. **V6-01 (rank 3).** From level and just above, the newborn film is a flat closed plate with a lobed rim and a bump on top, then a translucent lens over the city, for about 1.1 s (2:04.7-2:05.8) under "how predicting the next word". It reads as a saucer or tray. The plan's own R81-3 eases the ragged outline out into the closed arc front over 2:04.0-2:05.0, so the plan causes it.
2. **V6-02 (rank 3).** On the clean board, after the pad has erased the last sentence, "cup" comes back. Its underline pops in at 1:43.4 and the word appears whole at 1:43.5, with no hand or pen. It stays until about 1:45.0. The erasure looks as if it failed, and it breaks R81-6 ("nothing switches") and §2.4. G9 missed it.

## The two claims I was asked to judge

**(a) G8's "uneased start" at 1:14.4 is a misreading: I agree.**
- **Re-run.** G8 reproduces the editor's log exactly: 0 stops, 1 uneased start (1:14.4: 8.9 → 298.7 px/s), 15 lurches.
- **G8's own table.** Through 1:13.8-1:14.3 its LK fit falls 30.9 → 8.9 px/s with 58-82 inliers. In the same steps its own whole-frame phase correlation reads 282-311 px/s (weak response, 0.2-0.4).
- **My measure** (median displacement of 40-57 matched 64 px patches per step, 640 x 360 decode): 290, 247, 242, 242, 229, 240, 242, 229 px/s over 1:13.9-1:14.6, then an eased fall to 127 px/s by 1:15.1. Textured-pixel optical flow agrees (255-291 px/s).
- **By eye** (`f/p1144_*`, `t/w0114.jpg`): the openings and the coast slide down the frame by an even step every drawing. The only near-still features are the town lights on the far horizon, which is what the LK fit locked onto during the pitch-down.
- **Conclusion.** There is no stop and no uneased start. G8's FAIL here is a false positive. Fixing that belongs in the script, not in a note (V6-22, rank 1). The same weakness makes G8 unusable in C14's descent (below).

**(b) The G2 amendment (§2.6, R81-8): sound for this animatic in substance, but not as written.**
- **Is a fault hidden?** No. The steps over 60 % don't come from a jump.
  - **C4 push, 0:35.0-0:37.4.** A steady push into a wall of repeated strip rows. Picture growth rises smoothly from about 0.14/s to 0.53/s, well under §2.5's caps. G8: 80 → 553 px/s with no lurch.
  - **C14 descent, 2:10.6-2:12.5.** A steady descent over repeated roofs, with rain beads re-placed every drawing (`t/w0035.jpg`, `t/w0210.jpg`, `f/p2115_*`).
  - **The share curve has no spike.** C4: 50.8, 55.8, 56.3, 56.0, 54.6 %. C14: 53 → 59 → 58 → 54 %.
- **Why the share is high.** Fine texture that moves more than its stroke width per drawing at 10 drawings/s. That is the animatic's frame rate, not a lurch.
- **The threshold is inside measurement noise.** On my area-averaged 320 x 180 decode, C4 peaks at 56.3 % and C14 at 59.7 %. Both are under 60 % without the amendment. The editor's decode gives 60.5-61.5 %, and v5's gave 60-62 %. The 60 % line is within about ±4 points of decoder choice here.
- **Weaknesses in the wording.**
  1. **"G8 finds no lurch there" proves nothing in C14.** G8's fit fails there: phase response 0.01-0.11, LK speeds jumping 139 → 718 → 375 px/s from one drawing to the next. The condition needs a speed measure that works there, such as the plan camera's projected image speed from `campath.cam_at` or tracked features.
  2. **"Within 5 points of its neighbours" can't tell a push from a whip.** A whip that ramps up also rises smoothly. The exemption must also require §2.5's speed caps, checked on the plan camera.
  3. **It is written for "every animatic and render".** At a 30 fps render the per-frame step is about a third of the animatic's, so 60-65 % per frame there would be real strobing.
- **What to change.** Limit the exemption to 10-drawings-a-second animatics and to the two named stretches. Keep renders at 60 % per frame. Then it is a calibration, not a loosening. As written it is a loosening that could later hide a fault (V6-03, rank 2).

## How it was measured

All scratch output is in `/tmp/rv6/` (not in the repo).

- **G8, G9.** I read both scripts first; they only decode and write under `--out`. Then I ran `anim_camera_stop.py animatic.mp4 --out /tmp/rv6/g/g8` and `anim_local_jump.py animatic.mp4 --out /tmp/rv6/g/g9`. Both outputs are identical to `logs/camera_stop_v6.txt` and `logs/local_jump_v6.txt`, apart from the path in G8's header. `zone_check.py` reads the editor's drawn frames, not the film, so I used my own ring and crop checks on the film instead.
- **Whole-frame measures** (320 x 180, area-averaged grey):
  - unchanged fraction per 2 s window, by the plan's definition (range over 21 drawings under 10, or under 6);
  - per-step mean |difference| and the share of pixels changing by more than 6;
  - jumps: a step over 6 and over 2.5 × the ±1 s median, with more than 30 % of pixels changing.
- **Image speed.** G8's table, cross-checked by a patch matcher: 64 px patches on a 40 px grid at 640 x 360, ±48 px search, NCC 0.8 or more, median displacement. Its values are quantised to 30 px/s.
- **Text.**
  - Extent and growth: a cream-pixel bounding box per drawing on 1080p upscales (`s/textw.py`).
  - Contrast: glyph-core luminance against the 95th percentile of a ring 2-6 px out from the glyphs (and 3-7 px for sensitivity), sRGB relative luminance, on 1080p bicubic upscales of the delivered mp4.
- **Narration and sync.** Gaps come from the words JSON + 1.600 s; onsets checked with silencedetect.
- **Pictures.**
  - 1 fps contact sheets (`t/sheet1-5.jpg`); every frame read.
  - 10 fps tiles of every flagged passage (`t/w*.jpg`).
  - Full-resolution grids at each event (`t/p*.jpg`, `f/`).

## Gate summary

| Gate rule | Result |
|---|---|
| Stillness (over 2 s with no visible change) | **Pass.** Worst u10 0.772 (1:37.5, the board being written), 74 windows over 0.70, none over 0.80; worst u6 0.69. No near-still run: even the closing settle has 79-80 % of pixels changing over 2 s (rain). Note V6-16 (the near-empty board). |
| Stop-start | **Pass** by G8 once 1:14.4 is set aside (claim a). Slowest real steps: 11.7 px/s at 0:01.1, and 13.2-15 px/s at 2:21.2-2:21.6 inside the closing settle (V6-06). |
| Rushed or choppy | **FAIL** (rank 2): the eraser pad strobes (V6-05); C15 swoops, settles and re-accelerates (V6-06); the message settle steps 1.32-1.39 × (V6-07). C4's parapet entry lurch is unchanged (V6-18). C14's parapet now takes about 0.8 s. |
| Cuts, jumps, fades, dissolves | **FAIL** (pops). No cut, no dissolve, no whole-frame jump (my rule finds none; the editor's borderline 2:21.1 grid jump is the C15 roof, V6-06). The only fade is the planned one (2:24.4-2:25.4). Local pops: "cup" (V6-02), the trail thread (V6-08), the lease pages (V6-09), the room answers' fade-ins (V6-10). |
| Scale logic, streams | **Pass with notes.** Rain falls on roofs; the words feed the 2017 windows from both sides; the motes rise from the building to the newborn cloud. Still streak bands and word heaps (V6-11). No stream crosses another flow. |
| Side notes, stickers, captions | **Pass.** All text exists in the world; none repeats the narration. |
| Text size, title-safe, contrast, edge clipping | **Pass with notes.** Sizes are at least 63 px em where I checked: "river" about 88, hero line about 75, tokens about 60-68 (V6-21). The son's reply peaks at x 1,662 (2:16.7) and is already fading at 1,706 (2:16.8), inside title-safe (1,824). Her message spans x 563-1,633. Contrast on the delivered film is thin, under 4.5 in places by my ring (V6-04). No patch, disc or column behind any text (`t/textcrops.png`). |
| Reveals before their words | **Pass**, apart from "cup" coming back on the clean board (V6-02). |
| Narration pauses | **Pass.** Same take as v5. Gaps over 0.7 s: 0.80 (0:28.44), 0.88 (0:38.60), 0.72 (0:58.72), 0.75 (1:13.64), 0.86 (1:23.61), 0.85 (1:59.56), all act or beat breaks with a set-up. Sync within 0.05 s ("Did" 1.737 against 1.733; "And" 39.44 against 39.48; "If" 74.35 against 74.39; "In" 2:00.37 against 2:00.41). |
| Picture complements line | **FAIL** at V6-01 (the plate on "how predicting the next word") and V6-02 (a word un-erasing on "built a new architecture"). Residual misreads: V6-12, V6-13, V6-14. |

## Faults

Rank scale (as v1-v5): 5 basic fault the client has named, obvious at first viewing, carried by the plan; 4 obvious to a normal viewer, or a gate rule broken by the plan or world code; 3 clearly wrong once noticed, must be fixed before layout; 2 an artefact of the animatic or boards, easy to fix, must not carry over; 1 cosmetic.

| ID | Time | Rank | Fault | Evidence |
|---|---|---|---|---|
| V6-01 | 2:04.7-2:05.8 | **3** | **The film reads as a plate, saucer or tray from level and just above** (V5-03 and V5-14, replaced). <br>• **From below (2:03.2-2:04.6) it now works:** a scattered layer of small clouds. <br>• **Then it goes wrong.** At 2:04.7-2:05.0 it is a flat closed ellipse with a lobed lower rim and a small raised bump (the seed's head) on top. At 2:05.1-2:05.7 it is a translucent flat lens spanning the frame, with the city, river and buildings visible through it and the bump on its top. At 2:05.8 the thickening wall takes over. <br>• **The read.** A normal viewer sees a flying saucer or glass tray over the city on "how predicting the next word" (2:04.6-2:06.0). <br>• **The cause.** R81-3 designs it: the raggedness "eases out over 2:04.0-2:05.0 ... as the film becomes the plan's arc front". The editor's notes see it for about 0.5 s; I see about 1.1 s. <br>• **Fix in layout.** Keep the ragged outline and the puffs until the front is out of frame, keep the camera under the film's edge so it reads as a ceiling, and never show a closed disc or a top bump. | `f/p2050_*` (`t/p2050.jpg`); `t/w0204.jpg`; `t/w0201.jpg` |
| V6-02 | 1:43.4-1:45.0 | **3** | **"cup" comes back on the erased board.** <br>• **The erasure works.** The pad's last pass erases "...into her cup" at 1:42.6-1:42.8, and the board is clean at 1:42.9-1:43.3. <br>• **Then the word returns.** At 1:43.4 an underline appears from nothing, and at 1:43.5 the word "cup" is there whole (handwriting, about 67 px em), with no hand, pen or pad. It drifts with the board until it leaves at about 1:45.0. At 1:45.6 the callout's sentence is written again ending in a blank, and "cup" lands only at 1:50.4 ("predicting the next word"). <br>• **Why it matters.** A must-read word appears in one drawing (§2.4), contradicts R81-6 ("nothing is erased that the pad has not passed, and nothing switches"), and reads as a failed wipe on "So a team at Google built a new architecture". <br>• **Why the gates missed it.** G9 has no event there (the camera moves at 330 px/s), and the editor's G9 review didn't see it. | `f/p1434_*` (`t/p1434.jpg`); `t/w0143.jpg` |
| V6-03 | 0:35.7-0:36.1; 2:11.1-2:12.2 | 2 | **The G2 amendment needs tightening before it applies to layout and renders** (claim b; V5-18). <br>• **In substance it is sound for this animatic:** no spike, no lurch, a continuous push and descent, and 56-60 % on my decode against the editor's 60.5-61.5 %. <br>• **As written it is too loose:** <br>(1) its "G8 finds no lurch" condition proves nothing in C14, where G8's fit fails; <br>(2) its "within 5 points of its neighbours" rise can't tell a ramped whip from a push; <br>(3) it covers renders, where 60-65 % per frame would be real strobing. <br>• **What to change.** Limit it to 10 fps animatics and the two named stretches, add a §2.5 speed-cap check from `cam_at`, and keep renders at 60 % per frame. <br>• **Production note.** In C14 the rain beads are re-placed every drawing and shimmer at 10 fps; render them with continuous motion. | Step table (`s/meas.npz`); G8 table 2:10.4-2:12.5; `t/w0035.jpg`, `t/w0210.jpg` |
| V6-04 | 0:06.3-0:06.4; 2:21.1; 2:23.1 | 2 | **Contrast passes on the drawings but is under 4.5:1 in places on the delivered film.** <br>• **Readings on the mp4** (ring 2-6 px / 3-7 px, 95th percentile): <br>– hero line 4.36-4.41 / 4.62-4.73 at 0:06.3-0:06.4; <br>– "river" 4.39 / 4.71 at 2:21.1 and 4.10 / 4.39 at 2:23.1; <br>– "near me?" 4.55-4.76 / 5.32. <br>• **The editor's figures** (on the 1536 x 960 drawings) are 4.59 and 4.63. <br>• **At 2:23.1** a bright rain bead, about 9 x 21 px at 1080p, touches the "r" of "river". §2.3 allows rain behind must-read text only at 4 px or less, and the out-of-focus beads (25 %) are meant to keep that. <br>• **What to change.** The margin is too thin to survive encoding. Production should aim for 5:1 or better on the delivered encode, and keep beads out of the glyph ring. | `s/ring.py`, `s/ring37.py` output; `t/textcrops.png` |
| V6-05 | 1:41.4-1:43.0 | 2 | **The eraser pad strobes.** One pad on one path, entering from below, three passes and out, from "language": V5-10's pops are fixed. <br>• **The step size.** The pad (about 75 px wide at 1080p) moves about 330 px per drawing on its passes (1:41.6 → 1:41.9), so about 3,300 px/s and over 4 pad widths per drawing. At 10 fps it reads as a block jumping across the board; at 30 fps it would still be more than one width per frame. <br>• **For layout.** Motion blur or a smear trail at the head, or slower passes. It is still a pad with no hand (rank 1 within this). | `t/w0140.jpg` |
| V6-06 | 2:20.6-2:24.4 | 2 | **C15's end rise is swoop, settle, then rise again.** <br>• **The swoop.** The facade top and the near roof sweep the lower frame at 900-1,440 px/s by patches (2:20.5-2:20.8), with the near roof surface at up to about 1,800 px/s (2:21.1-2:21.2, skylights 483 → 607 px at 720p in one drawing). This is the editor's borderline grid jump at 2:21.1. <br>• **The settle.** It brakes to 13-26 px/s by G8 (30 px/s by patches) over 2:21.1-2:22.1, while "river" and the underside hold still above. <br>• **The rise.** It accelerates again to 180-190 px/s by 2:24.3 into the fade. <br>• **The rules.** It passes G8 (minimum 13.2 px/s, 3.2 above the floor), and §2.5 exempts C15 from the 0.75 s roof rule. But the speed dips to about 1-2 % of its peak between two fast passages, which comes close to the client's move-slow-move rule, and the roof swoop is faster than any roof crossing the plan allows elsewhere. <br>• **For layout.** Pass the roof farther out or slower, and carry one eased rise through to the fade. | G8 table 2:20.4-2:24.4; patch table; `f/p2209_*` (`t/p2209.jpg`); `t/w0217.jpg`, `t/w0221.jpg` |
| V6-07 | 2:19.8-2:20.3 | 2 | **The rest of the message still shrinks faster than 1.25 × per drawing** (V5-07, partly fixed). <br>• **Glyph-box heights:** 238 → 213 → 172 → 130 → 97 → 70 px over 2:19.7-2:20.2, so steps of 1.12, 1.24, 1.32, 1.34 and 1.39 ×. It is gone (absorbed) at 2:20.3. <br>• **Against the plan.** R81-5 says it shrinks over the full 0.8 s (2:19.66-2:20.46) at 1.25 × or less. The camera's accelerating rise adds to the screen shrink, so the world-space settle has to be slower to meet it on screen. <br>• **Against v5.** Better than v5's 1.68 × in 0.4 s. | `s/textw.py` 139.6-140.5; `t/w0217.jpg` |
| V6-08 | 1:24.7-1:25.1 | 2 | **The trail thread pops in.** The rain threads fade by 1:24.7, and the grid lines fade over 1:24.6-1:25.0 (V5-11 fixed). Then the single cream thread with its bead, the trail the voice follows ("The trail leads back", 1:26.3), appears whole at 1:25.1 (absent at 1:25.0). G9 has no event there. Keep it drawn through the fade, or grow it down from the deck over 0.3 s or more. | `f/p1250_*` (`t/p1250.jpg`); `t/w0124.jpg` |
| V6-09 | 0:46.5-0:46.8 | 2 | **The lease pages pop.** Nothing at 0:46.5; a full-size sheet over the screen at 0:46.6; a fanned stack of about eight sheets at 0:46.7. G9 flags it (0:46.7, 5 cells, peak 116.9) but the editor's notes don't list it. The slanted fan rising out of the window (0:46.7-0:47.5) can also read as a staircase or a box. | `f/p0466_*` (`t/p0466.jpg`); `t/w0046.jpg` |
| V6-10 | 0:44.1-0:44.2; 0:48.6-0:48.7; 0:51.6-0:51.7 | 2 | **The room answers fade in over about one drawing.** <br>• **The measures.** The scale now starts at 0.7 (V5-23's growth is fixed), but the opacity goes from faint to full in about 0.1 s. "Quay Diner 400 m": cream pixel count 1,719 → 6,047 at 0:44.1 → 0:44.2. "12-month lease": 329 → 8,824 at 0:48.6 → 0:48.7, at a near-constant width of 304-312 px. <br>• **Against the rules.** R81-5 chose 0.15 s; §2.4 asks for 0.3 s or more for an arrival. At 10 fps it reads as a pop. | `s/textw.py` output; `t/sheet2.jpg` |
| V6-11 | 1:53.6-1:58.6 | 2 | **"Vast collections of text": words still overlap at readable size, heap at the window, and read as streaks outside** (V5-06, partly fixed). <br>• **In the room.** The lanes are out of phase and the stacks' words are small, but in the foreground large words still land on one another: "das Haus" over "auf der Matte" (1:54.8), "is open" over "the house" (1:54.9), "la maison" over "auf der Matte" (1:54.5), "est ou" over "the river" (1:54.4). Their em is about 60-80 px, not the 20-30 px the notes give. <br>• **At the window** (1:56.1-1:57.2): an illegible heap of overlapping large words ("translate this", "on my way", "bus times", "hola"), cut by the frame's top edge at 1:56.3-1:56.5. <br>• **Outside** (1:57.7-1:58.5): white rope-like bands converge on the two windows, crossing in front of the facade's other windows, with a fan of streaks diverging down-right. | `f/p1550_*` (`t/p1550.jpg`); `t/w0153.jpg`, `t/w0156.jpg`, `f/p1579_*` |
| V6-12 | 1:09.4-1:12.3 | 2 | **The region's opening seconds still read as objects** (V5-04, mostly fixed). <br>• **1:09.4-1:10.4:** pale half-disc "stickers" on a flat plain. <br>• **1:10.4-1:12.3:** a large flat pale disc with a scalloped cream rim (a pie crust or lid) filling the lower half. <br>• **1:10.6-1:11.9:** the far openings are thin dark lenses, about 4-6:1, reading as dark slicks. R81-4 says "never a thin lens". <br>• **From 1:12.5 they work:** feathered openings with lit towns, no rims, a natural coast, no polygon, no vertical lines. <br>• Style frames (plan items 9-10), plus the gap stretch at grazing angles. | `t/w0109.jpg`, `t/w0114.jpg`, `t/sheet3.jpg` |
| V6-13 | 1:21.5-1:22.4 | 2 | **The valley: no crater, but a dark arch and bubbles** (V5-02, mostly fixed). The forming cloud's lower edge always crosses the frame. A darker arch-band spans the frame above the old town, reading as a tunnel mouth or dome, and pale round puffs appear in the top-right corner at 1:21.6-1:21.8 (G9 1:21.7). Style frames (item 9). | `t/w0121.jpg` |
| V6-14 | 1:59.4-2:01.0 | 2 | **The newborn cloud is a miniature finished cumulus that scales up** (V5-13, partly fixed). It now widens in frame (1:59.6-2:01.0, steps within 1.14 ×). But from its first visible drawing it already has the finished clip-art shape and flat orange base, so it reads as an icon zooming in, not light gathering into a cloud. Show a wisp or veil gathering first. | `t/w0158.jpg` |
| V6-15 | 2:09.3-2:09.9 | 2 | **The cliff's base** still sweeps the frame as a straight tilted edge whose tilt flips over 2:09.7-2:09.9, with its lobes handing over in one drawing at 2:09.5 → 2:09.6 (V5-12, open; G9 2:09.3-2:09.6). | `t/w0208.jpg` |
| V6-16 | 1:42.4-1:44.2 | 2 | **A near-empty board** under "So a team at Google built a new architecture" (V5-19, open). The pad's exit, the motif and the stray "cup" (V6-02) are the only content while the camera trucks at 200-360 px/s over blank board. Secondary life is owed in layout. | `t/w0140.jpg`, `t/w0143.jpg` |
| V6-17 | 0:02.5-0:07.0; 0:17-0:24; 1:10-1:16; 2:05-2:06.5 | 2 | **Carried, not changed by revision 8.1:** the 8-20 px word-shaped blocks reading as bars (V5-20); Act 1's ruler-straight coast (V5-21); flat fills posing as surfaces (V5-24). For style frames and layout, as the plan says. | Sheets |
| V6-18 | 0:41.7-0:43.0 | 1 | **C4's parapet** still enters at about 1,100 px/s (G8 lurch 196 → 1,106 at 0:42.0). The whole crossing takes about 1.3 s, as in v5. | `t/w0041.jpg` |
| V6-19 | 0:01.0-0:01.2; 2:17.3-2:17.6 | 1 | **The text lifts grow 1.26-1.27 × per drawing by bounding box**: hero line 184 → 234 → 296 px, message 354 → 451 → 575 → 720 px. That is at the edge of §2.4's 1.25 × and within my measure's noise; the editor's curve figure is 1.23. Keep margin in layout. | `s/textw.py` output; `t/w0000.jpg`, `t/w0214.jpg` |
| V6-20 | 0:07.3-0:07.5; 0:08.1-0:08.3 | 1 | **The token capsules form over two drawings.** "near me?" turns into beads at 0:07.4 (translucent capsules over the glyphs), and "hamburger" turns into three ghosted capsules at 0:08.2. Each takes 0.2 s, short of the 0.3 s arrival in §2.4. The glyphs stay inside their capsules (V4-25 holds). | `t/w0007.jpg` |
| V6-21 | 0:07.3-0:09.3 | 1 | **The tokens' em is borderline.** At rest, by x-height and ascender, about 60-68 px. The editor's figure is 64.6, against 63. Keep margin in layout. | `t/beads085.png` |
| V6-22 | 1:14.4; 2:10.6-2:12.5 | 1 | **G8's script needs to handle these cases itself:** <br>• it prints FAIL for the false positive at 1:14.4 (claim a); <br>• its LK fit gives no usable speed in C14 (response under 0.11, speeds jumping between neighbouring drawings). <br>Fall back to phase or patch speed when the inliers are all far, slow features, and flag steps it can't measure, rather than leave them to notes. | `g/g8.txt`, `g/g8_speed.npy` |
| V6-23 | whole film | 1 | **The animatic's audio is not a production stem** (V5-25, carried): no music bed; the voice must come from the stem. | - |
| V6-24 | 0:49.4-0:50.3; 0:19.5-0:35.4; 1:48-1:52.5 | 1 | **Accepted by the plan:** the Spanish postcard's brevity (V5-26), the strip past both edges (V5-27), and the stacks' left column cut by the frame (V5-28). | `t/sheet2.jpg`, `t/sheet4.jpg` |

## The editor's notes, checked

| Editor's claim | My measure | Agrees? |
|---|---|---|
| G8: 0 stops, 1 "uneased start" (an estimator miss), 15 lurches | Re-run identical. 1:14.4 is a false positive (claim a) | Yes |
| G9: 192 events, 0 whole-frame jumps, "every event looked at", none a pop of a subject | Same list. But 0:46.7 (lease pages, peak 116.9) is a pop the notes don't list (V6-09). G9 also misses "cup" at 1:43.4-1:43.5 (V6-02) and the trail thread at 1:25.1 (V6-08) because the camera moves fast there | **No** |
| Worst u10 0.75 at 1:37.5; 38 windows over 0.70 | 0.772 at 1:37.5; 74 over 0.70 (my decode); none over 0.80 | Nearly (decode-dependent) |
| Steps over 60 %: C4 60.5-61.5 %, C14 at most 60.5 % | C4 at most 56.3 %, C14 at most 59.7 % (area-averaged decode); the fade 75-100 % | Yes in shape; under 60 % on my decode |
| Grid "jump" at 2:21.1-2:21.2 (borderline) | No jump by my rule; it is C15's roof swoop (V6-06) | Partly |
| Ring contrast: no frame under 4.5; hero 4.59, river 4.63 | On the drawings, maybe. On the film, 4.10-4.73 depending on the ring and frame (V6-04) | **No on the film** |
| Son's reply stays in title-safe | Right edge 1,662 px at full opacity, 1,706 fading | Yes |
| Hero and message lift at most 1.23 ×; settle 1.25 × | Lifts 1.26-1.27 × by box (V6-19, noise level); settle 1.32-1.39 × (V6-07) | **No for the settle** |
| The eraser: one pad, nothing erased that it hasn't passed, nothing switches | One pad, one path, from "language". But "cup" comes back at 1:43.4-1:43.5 (V6-02) | **No** |
| The newborn cloud shows as a wisp from about 1:59.4 | First visible at about 1:59.6 as a small finished cumulus (V6-14) | **No** |
| Act 4 film from just above is a plate for about 0.5 s (2:04.7-2:05.2) | About 1.1 s (2:04.7-2:05.8), including a translucent lens with a bump (V6-01) | Understated |
| Room words overlap only at about 20-30 px | Large foreground words overlap at about 60-80 px em (V6-11) | **No** |
| Grid lines fade over 1:24.6-1:25.2 | Yes (gone by 1:25.0). The thread then pops in at 1:25.1 (V6-08) | Yes |
| Narration and sync unchanged | Same gaps; onsets within 0.05 s | Yes |

## v5 fault status

| v5 | Rank (v5) | Status in v6 | Note |
|---|---|---|---|
| V5-01 clear zones read as dark patches | 4 | **Fixed** | No disc, ellipse, column or banner. Lobe relief continuous behind the hero line and "river" (`t/textcrops.png`). Contrast margin thin on the film (V6-04). |
| V5-02 valley reads as a crater | 3 | **Mostly fixed** | The lower edge always crosses the frame. Dark arch and corner bubbles (V6-13, rank 2). |
| V5-03 film from below as a saucer | 3 | **Fixed from below; replaced** | 2:03.2-2:04.6 reads as a layer of small clouds. From level and just above it is a plate and lens (V6-01, rank 3). |
| V5-04 region shapes read as objects | 3 | **Mostly fixed** | Lit towns, no rims, no polygon, natural coast. Stickers, pie-crust disc and far thin lenses at 1:09.4-1:12.3 (V6-12, rank 2). |
| V5-05 typed messages pop off their screens | 3 | **Fixed** | 1.0 s lifts. Box growth 1.26-1.27 × (V6-19, rank 1). |
| V5-06 word piles and streaks | 2 | **Partly fixed** | V6-11. |
| V5-07 message collapses | 2 | **Partly fixed** | 1.32-1.39 × over 0.5 s, was 1.68 × over 0.4 s (V6-07). |
| V5-08 son's reply leaves title-safe | 2 | **Fixed** | At most 1,706 px, fading. |
| V5-09 "near me?" at 4.38:1 | 2 | **Fixed** | 4.55-4.76 (2-6 px ring), 5.32 (3-7 px). |
| V5-10 erasure pops, wrong words | 2 | **Mostly fixed** | One pad, one path, from "language". But "cup" un-erases (V6-02, rank 3) and the pad strobes (V6-05). |
| V5-11 grid lines vanish | 2 | **Fixed** | Fade 1:24.6-1:25.0. The thread pops next to it (V6-08). |
| V5-12 cliff base | 2 | **Open** | V6-15. |
| V5-13 cloud never seen forming | 2 | **Partly fixed** | Widens in frame, but appears as a finished icon (V6-14). |
| V5-14 film from above as a tray | 2 | **Replaced** | Now part of V6-01 (rank 3). |
| V5-15 held film nearly still | 2 | **Open (accepted by plan)** | Unchanged; passes G8. Layout must not go slower. |
| V5-16 one-drawing dip at 0:01.0 | 1 | **Fixed** | Slowest 11.7 px/s at 0:01.1. |
| V5-17 roof crossings | 2 | **Mostly fixed** | C14 about 0.8 s (2:13.3-2:14.1). C4 unchanged (V6-18, rank 1). |
| V5-18 G2 fails | 2 | **Amended** | Judged in claim (b); tighten (V6-03). |
| V5-19 near-empty board | 2 | **Open** | V6-16. |
| V5-20 word-shaped blocks | 2 | **Open (style frames)** | V6-17. |
| V5-21 Act 1 straight coast | 2 | **Open (layout)** | V6-17. |
| V5-22 vertical lines on the region map | 2 | **Fixed** | None at 1:13.6-1:16 (`f/p1144_*`). |
| V5-23 room answers grow 1.3-1.5 × | 1 | **Partly fixed** | Growth fixed; fade-in about 0.1 s (V6-10). |
| V5-24 flat fills | 2 | **Open (style frames)** | V6-17. |
| V5-25 audio peaks | 1 | **Open (production mix)** | V6-23. |
| V5-26 Spanish brevity | 1 | **Accepted** | V6-24. |
| V5-27 strip past the edges | 1 | **Accepted** | V6-24. |
| V5-28 stacks cut by the edge | 1 | **Accepted** | V6-24. |

**Totals.**
- **Fixed:** 9 (V5-01, V5-05, V5-08, V5-09, V5-11, V5-16, V5-22; V5-03 from below; V5-18 amended).
- **Mostly fixed:** 4 (V5-02, V5-04, V5-10, V5-17).
- **Partly fixed:** 4 (V5-06, V5-07, V5-13, V5-23).
- **Replaced:** 1 (V5-14, into V6-01).
- **Open or accepted:** 10.

The v5 rank-4 fault is out. Two new rank-3 faults are in: V6-01, which the plan causes, and V6-02, which the eraser change causes.

## What to fix before layout (in order)

1. **V6-01.** Keep the film ragged, lobed and puffed until its front leaves the frame. No closed disc, no top bump, no translucent lens over the city. Change R81-3's ease-out into the arc front.
2. **V6-02.** Nothing returns to the board after the pad. Either the stray "cup" is not drawn, or it is rewritten on cue with the callout.
3. **V6-03.** Tighten the G2 amendment: animatics only, the two named stretches, a §2.5 speed check from `cam_at`, and renders kept at 60 % per frame. Fix G8's false positives in the script (V6-22).
4. **V6-04.** Hold 5:1 or better on the encode. Keep beads out of the glyph ring behind "river".
5. **V6-05 to V6-10.** Motion: the pad's smear or blur, one eased C15 rise, the settle within 1.25 ×. Pops: the trail thread, the lease pages, and the answers' fade-ins at 0.3 s.
6. **The other rank-2 items, then the rank-1 items.**

## Evidence frames (scratch, not in the repo)

| What | File in `/tmp/rv6/` |
|---|---|
| Contact sheets (1 fps) | `t/sheet1.jpg` to `t/sheet5.jpg` |
| Claim (a), 1:14.4 | `t/w0114.jpg`, `t/p1144.jpg`; patch speeds in `s/tm.py` output; `g/g8_speed.npy` |
| Claim (b), C4 and C14 | `t/w0035.jpg`, `t/w0210.jpg`, `t/p2115.jpg`; `s/meas.npz` |
| V6-01 plate | `t/p2050.jpg`, `t/w0201.jpg`, `t/w0204.jpg` |
| V6-02 "cup" | `t/p1434.jpg`, `t/w0143.jpg` |
| V6-04 contrast | `t/textcrops.png`; `s/ring.py`, `s/ring37.py` |
| V6-05 eraser | `t/w0140.jpg` |
| V6-06 C15 | `t/p2209.jpg`, `t/w0217.jpg`, `t/w0221.jpg`, `t/w0220.jpg` |
| V6-07 settle | `t/w0217.jpg`; `s/textw.py` |
| V6-08 thread | `t/p1250.jpg`, `t/w0124.jpg` |
| V6-09 pages | `t/p0466.jpg`, `t/w0046.jpg` |
| V6-11 words | `t/p1550.jpg`, `t/p1579.jpg`, `t/w0153.jpg`, `t/w0156.jpg` |
| V6-12 region | `t/w0109.jpg` |
| V6-13 valley | `t/w0121.jpg` |
| V6-14 cloud | `t/w0158.jpg` |
| V6-15 cliff | `t/w0208.jpg` |
| Text lifts, tokens | `t/w0000.jpg`, `t/w0007.jpg`, `t/w0214.jpg`, `t/beads085.png` |
| Roof crossings | `t/w0041.jpg`, `t/w0213.jpg` |
| G8 and G9 re-runs | `g/g8.txt`, `g/g8_speed.npy`, `g/g9.txt`, `g/g9.json` |
