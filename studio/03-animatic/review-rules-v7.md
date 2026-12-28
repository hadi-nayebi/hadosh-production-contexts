# Quadrillion animatic v7: rules review (fresh reviewer)

**What I reviewed.** `animatic.mp4`: 2:25.4, 4,362 frames, 1280 x 720, 30 fps, AAC. The drawings change between film frames 3k+2 and 3k+3 (mean 1-frame difference 6.89 on that phase, 0.03 on the other two), so every motion measure below runs on the 1,454 drawings at 10 fps. Voice: v8 take 01, film = WAV + 1.600 s (the same take and timing as v6).

**What I checked it against.** `/mnt/project-files/quadrillion/review-gate-checks.md` (read whole); shot plan revision 8.2 (the R82 table, §2.3-§2.6 with the 8.2 amendments to G2, G4 and G8); `review-rules-v6.md` (each fault's status is in the table near the end). I did not make this cut. I judged only what carries into production: timing, camera, motion, flows, text, and whether each picture serves its line. I re-ran the editor's tools and measured on my own rather than trusting the notes.

## Verdict: LOCK

There are no rank-3 or higher faults. The lock comes with the layout conditions listed at the end. Two of them (V7-01 and V7-03) must be re-measured on the layout camera before layout itself can lock.

| Rank | Count |
|---|---|
| 5 | 0 |
| 4 | 0 |
| 3 | 0 |
| 2 | 10 (5 new or newly measured, 5 look items carried to style frames) |
| 1 | 13 |

**What v7 fixed.** Both v6 rank-3 faults are gone:
- The Act 4 layer is ragged puffs at every height, with no plate, lens or bump (V6-01).
- Nothing comes back on the board after the pad (V6-02).

The pad no longer strobes. The C15 camera no longer brakes to a near-stop. The message settle and the lifts stay within 1.23 x per drawing. The trail thread, the lease pages and the room answers all arrive over 0.3 s or more. Every must-read text clears 4.5:1 on the encoded film. G2's exemption is narrowed, and G8 no longer reads the 1:14.4 false start.

## The two items I was asked to rank

**(a) C15's speed drop as her facade leaves frame (2:21.2-2:22.4): rank 2. Carry it to layout, with a measured condition. It does not block the lock.**
- **It is not one drop.** I measured horizontal bands of the frame by phase correlation per drawing (`s/bands.py`). There are two drops, each made by a near surface leaving the frame.
  - **Mid band (y 250-450 of 720).** Her facade slides down at 353 → 392 → 437 px/s (2:20.9-2:21.1). Then the deck underside replaces it at 4-28 px/s from 2:21.2. G8 sees this as 428 → 30 px/s at 2:21.3 → 2:21.4, because its fit locks onto the underside.
  - **Lower band (y 500-720).** The roofs accelerate 197 → 551 px/s (2:20.9-2:21.5), the near roof passes at 970-1,003 px/s (2:22.0-2:22.1), and the speed then falls 605 → 121 px/s in one drawing (2:22.3 → 2:22.4) as that roof exits. The far city drifts on at 121-131 px/s.
  - **Upper band (the underside and "river").** It rises steadily from 15 to 36 px/s through the whole stretch. G8's minimum from 2:20.0 to the fade is 23.5 px/s. No band slows near zero and restarts.
- **Why rank 2 and not 3.** The camera itself is one accelerating rise. The drops are parallax, not braking. No band breaks the 10 px/s floor, and nothing slows toward zero and restarts. By eye (`t/w0219.jpg`, `t/w0222.jpg`) it reads as a crane-up past a building, not move-stop-move.
- **What still needs fixing.**
  - The near-roof whoosh is fast: about 1,000 px/s by bands, and a 90th percentile of 1,330-1,600 px/s by patches at 2:21.8-2:22.1, against the plan check's 993.
  - The 5 x one-drawing fall at 2:22.4 is exactly what the client will see as "rushed, then slow".
- **Condition for layout.** Re-measure C15 on the layout camera, per band.
  - No band covering 25 % or more of the frame changes speed by more than 3 x within 0.2 s, except where it is the sky.
  - The near roof stays at 600 px/s or less, or stays out of frame.
  - The fixes the plan already names are available: pass farther out, or keep a near element in frame longer.

**(b) The strip letters crossing a line at 0:28.4-0:28.6: rank 2. Carry it to layout. It does not block the lock, but the notes understate it.**
- **It is not a single 0.3 s event.** Every copy that rises out of the strip does it, about every 0.5 s from 0:28.3 to about 0:35.
  - The new row slides up from behind the row below with the lower half of its letters cut off: 0:28.3-0:28.4, 0:29.1, 0:29.6, 0:33.8-0:34.0.
  - As it seats, the tidemark line of the row below runs through its feet and descenders: 0:28.5-0:28.6 (`f/strip0284.png`). At 0:29.2 the "p" of "cups" is cut ("cuos"; `f/strip0292.png`).
- **On the contrast figures.** The editor's 1.80 and 3.31:1 are the ring taking in the dark line. The ink on cream itself is about 10:1. The fault is a line crossing text and sliced glyphs, not contrast.
- **Why rank 2.** Each instance lasts 0.1-0.3 s. The same words are fully legible on the rows beside it, and the strip's meaning ("the same words, again and again") is not misread. It is a layering artefact of the board drawing, and layout rebuilds the strip as real layered bands.
- **Condition for layout.** Draw the tidemark under the glyphs, and let each copy rise in its own band, so that no line crosses a letter and no letter is sliced while it is legible-sized.

## How it was measured

All scratch output is in `/tmp/rv7/`. Nothing was written into the repo except this file. `r82_g2.py` was run from a copy whose output went to `/tmp`, with bytecode writing off.

- **G8, G9: re-run.** I read both scripts first; they only decode and write under `--out`. Then I ran `anim_camera_stop.py animatic.mp4 --out /tmp/rv7/g/g8` and `anim_local_jump.py ... --out /tmp/rv7/g/g9`. Both outputs match `logs/camera_stop_v7.txt` and `logs/local_jump_v7.txt` exactly, apart from the header path. `zone_check.py --out /tmp/rv7/g/zone` (drawn frames) also matches the editor's log.
- **G8: is the revision a loosening?** I read the 8.1 → 8.2 diff (commit `f8f100ead`). The results are in V7-03 below. In v7 it hides nothing: all 18 "not measurable" steps read 19 px/s or more on the fit and 66 px/s or more on the textured flow, so none could have been a stop.
- **Whole-frame steps** (320 x 180, area-averaged grey):
  - unchanged fraction per 2 s window (range over 21 drawings under 10);
  - per-step mean |difference| and the share of pixels changing by more than 6;
  - jumps: a step over 6 and over 2.5 x the ±1 s median, with more than 30 % of pixels changing.
- **Image speed.**
  - Patch matcher: 64 px patches at 640 x 360, NCC 0.8 or more, median displacement. It is quantised to 30 px/s.
  - Sub-pixel patch matching at 720p over 1-drawing and 3-drawing baselines, for the slow stretches.
  - Band phase correlation (`s/bands.py`) where near and far surfaces move differently.
- **Text.**
  - Contrast: my own ring on the encoded film, 720p upscaled bicubic to 1080p. The glyph core (eroded) median luminance is set against the 95th percentile of the ring 2-6 px out (and 3-7 px).
  - Extents and growth: cream-pixel boxes.
  - Patch behind text: mean luminance of the band round the text against the same rows beside it (`s/patch_txt.py`).
- **Pictures.**
  - 1 fps contact sheets (`t/sheet1-5.jpg`), every frame read.
  - 10 fps tiles of every changed or flagged passage (`t/w*.jpg`).
  - Full-resolution crops at each event (`f/*.png`).
  - Before/now/after triples of every G9 event that is new since v6 (`t/g9a.jpg`, `t/g9b.jpg`).

## Gate summary

| Gate rule | Result |
|---|---|
| Stillness (over 2 s with no visible change) | **Pass.** Worst unchanged fraction 0.772 (1:47.2-1:49.2, the board while the callout is written); 69 windows over 0.70, none over 0.80. Steps with mean difference under 0.5: 0:00.1 (0.7 s; camera moving 56 → 34 px/s), 0:13.7 (0.6 s; see V7-04), 0:16.6 (0.4 s; camera 26-44 px/s). |
| Stop-start | **Pass.** G8: 0 stops, 0 uneased starts. My slowest surface speeds: 13 px/s at 0:01.1 (V7-12); 11-37 px/s at 0:13.6-0:14.4 (V7-04); 23-28 px/s on the city at 0:59.7-1:00.0 (V7-18); C15 as in (a). |
| Rushed or choppy | **Pass with notes** (rank 2): the C15 near-roof pass at about 1,000 px/s and its one-drawing fall (V7-01). The pad now leaves a continuous streak (V6-05 fixed). The C4 parapet lurch is carried (V7-20). |
| Cuts, jumps, fades, dissolves | **Pass.** No cut, no dissolve, no whole-frame jump by my rule. The only fade is the planned close (2:24.4-2:25.4). G9: 176 events, all looked at in the tiles. None is a subject appearing, vanishing or switching in one drawing. The motif at 1:42.6-1:42.8 is stroked on, and the stacks at 1:44.0-1:44.8 build box by box. |
| Scale logic, streams | **Pass.** Rain falls on roofs. The rewind's one thread is present from 1:23.9 and carries the honey light down from 1:25.1 (`f/trail.png`). The lines outside the 2017 window come from the neighbours' windows, reach the opening small and spread, and nothing heaps (`t/w0153.jpg`). The motes rise from the building into the newborn cloud. No stream crosses another flow. |
| Side notes, stickers, captions | **Pass.** All text exists in the world; none repeats the narration. |
| Text size, title-safe, contrast, edge clipping | **Pass with notes.** Contrast on the encoded film by my ring: hero 5.41-5.62; "river" 4.94-5.43 (lowest 2:24.0; the editor's 4.79 uses another mask); message 5.75-5.85; son's reply 6.15-6.27 at read. Every must-read text clears 4.5. Em: "Running late." cap 49 px, so em about 70; "river" about 66-68; board hand about 70-75; tokens about 64 (V7-15). Title-safe: message x 547-1,707; son's reply at most 1,706 while fading; callout blank line V7-19. Strip line through text: (b), V7-02. |
| Visible patch behind text | **Pass.** Round the hero line and "river" the band's mean luminance is 0.99-1.00 of the same rows beside it, and the lobes and rain run continuously behind (`f/hero.png`, `f/river.png`). The zone tool flags only its known false positives ("river" over her facade, "hamburger" beside its capsules) and one drawing at 2:22.7 (V7-17). |
| Reveals before their words | **Pass.** "cup" first lands at 1:39.6 (after "word", 1:39.4) and again in the callout's blank on "next word". Each room answer is whole at its read start. "river" lifts on "turn". |
| Narration pauses | **Pass.** Same take as v6. Gaps over 0.7 s: 0.80 (0:28.4), 0.88 (0:38.6), 0.72 (0:58.7), 0.75 (1:13.6), 0.86 (1:23.6), 0.85 (1:59.6), all act or beat breaks with a set-up. |
| Picture complements line | **Pass with notes.** V6-01 and V6-02 are resolved. Residual look items are carried to style frames (V7-05 to V7-11). |

## Faults

Rank scale (as v1-v6): 5 basic fault the client has named, obvious at first viewing, carried by the plan; 4 obvious to a normal viewer, or a gate rule broken by the plan or world code; 3 clearly wrong once noticed, must be fixed before layout; 2 an artefact of the animatic or boards, or a look item, easy to fix, must not carry over; 1 cosmetic or a note.

| ID | Time | Rank | Fault | Evidence |
|---|---|---|---|---|
| V7-01 | 2:20.9-2:22.5 | 2 | **C15: a near-surface pass, then one-drawing perspective speed drops** (V6-06, replaced). <br>• **Mid band:** 437 → 4-28 px/s at 2:21.1 → 2:21.2 as the facade leaves. <br>• **Lower band:** roofs up to 970-1,003 px/s (2:22.0-2:22.1), then 605 → 121 px/s at 2:22.3 → 2:22.4. <br>• **The camera:** it itself only accelerates. The underside band rises steadily (15 → 36 px/s), and there is no stop. <br>• **Plan check:** the near-roof 90th percentile by patches is 1,330-1,600 px/s, against r82_c15's 993. <br>• **Carry to layout** with the per-band re-measure in (a). | `s/bands.py` output; G8 table 2:19.4-2:25.1; `t/w0219.jpg`, `t/w0222.jpg` |
| V7-02 | 0:28.3-0:34.0 | 2 | **Strip copies: sliced glyphs and the tidemark line through letters as each copy seats.** It recurs at every copy: 0:28.3-0:28.6, 0:29.1-0:29.2 ("cuos"), 0:29.6-0:29.7, 0:33.8-0:34.0. The editor lists only 0:28.4-0:28.6. **Carry to layout:** tidemark under the glyphs, and each copy in its own band. | `f/strip0284.png`, `f/strip0292.png`, `f/strip034.png`, `t/w0028.jpg` |
| V7-03 | script | 2 | **G8's 8.2 revision has two openings that could hide a real stop later.** In v7 it hides none (all 18 not-measurable steps are 19 px/s or more on the fit and 66 px/s or more on the flow). <br>(1) **"Not measurable" steps are dropped.** They are dropped from the stop mask (`runs((v < STOP_V) & (S[:, 7] != 2.0))`), so one such step splits a stop run in two, and either half may fall under 0.3 s. They are also dropped from the start test. A camera that halts while rain or particles move (fit under 10 px/s, flow over 30 px/s, phase response under 0.12) would be listed, not failed. <br>(2) **The textured-flow override replaces the fit whenever the inliers cover under 20 % of the frame.** That also fires when a near layer moves over a slow camera: it stood for the fit at 2:05.9-2:06.0, the swell rising, fit 25-27 → 211-265 px/s. <br>**Fix before layout or render use:** a not-measurable step counts as unresolved (fail until a third measure, such as band or patch tracking or the plan camera, clears it), it never splits a run, and the override requires the plan camera to agree. | Diff 851d1b760 → f8f100ead; `g/g8.txt` |
| V7-04 | 0:13.6-0:14.4 | 2 | **A near-still, near-empty picture under "grew by more than three hundred times"** (V5-15, carried, accepted by the plan). The deck top is a featureless honey plain under a static sky, drifting left at 11-37 px/s by band (sky 0-1 px/s). Whole-frame mean difference is 0.18-0.5 per drawing for 0.7 s. It passes G8 (18-28 px/s) and the 2 s rule. Layout must not go slower, and the plain needs texture or life. | `t/w0130.jpg`; `s/band2.py` output |
| V7-05 | 2:05.4-2:06.0 | 2 | **The swell's top first shows as a straight white line across the city** (lower right at 2:05.4, extending at 2:05.5), then the face rises as a flat band from the frame foot (2:05.8). Carried from v6 and noted by the editor. It can read as a laser or a road. Style frames and layout. | `t/w0203.jpg`, `t/g9b.jpg` |
| V7-06 | 2:04.8-2:05.7 | 1 | **The layer from just above** is a ragged field of puffs narrower than the frame, so it reads as "a patch of little clouds". No plate, lens or bump (V6-01 fixed). Plan style item 17. | `f/layer.png` |
| V7-07 | 1:09.4-1:12.3 | 2 | **The region's opening still shows pale "stickers" and the pie-crust disc** (V6-12, open; style items 14-15). | `t/sheet3.jpg` (1:10, 1:11) |
| V7-08 | 1:21.0-1:22.4 | 2 | **The cognitive wash and the valley** (V6-13, open; style items 13 and 16): at 1:21.0 a flat grey frame with honey points reads as fog. | `t/sheet3.jpg` (1:21, 1:22) |
| V7-09 | 2:09.3-2:09.9 | 2 | **The cliff's base** is a straight tilted edge (V6-15, open; style item 18). | G9 2:09.5-2:10.2 |
| V7-10 | 1:42.9-1:44.0 | 2 | **A near-empty board while the camera trucks** (V6-16, open): only the motif for about 1.1 s under "So a team at Google built a new architecture". The stacks start building at 1:44.0. | `t/w0141.jpg` |
| V7-11 | sheets | 2 | **Word-shaped blocks, Act 1's straight coast and flat fills** (V6-17, open; style frames and layout). | Sheets |
| V7-12 | 0:00.0-0:01.8 | 1 | **The opening eases through a slow point**: 56 → 13 px/s at 0:01.1, then up to 261 px/s by 0:01.5 (G8 11.5 at 0:01.1; lurches 0:01.5 and 0:01.8). It is above the 10 px/s floor but under the plan's 15 px/s design target. Keep margin in layout. | `s/slow.py` output |
| V7-13 | 0:43.9-0:44.1; 0:48.5-0:48.6; 0:51.5-0:51.6 | 1 | **Beads pass over the answers' faint glyphs while they condense** (0.34 s fades, V6-10 fixed). Each answer is clean and opaque at its read start. Keep it in layout. | `f/ans1.png`, `f/ans2.png` |
| V7-14 | 0:08.2-0:08.6 | 1 | **Token capsules form over 0.2 s with the ghost of "hamburger" between them** (V6-20, open). At 0:08.6 the "m" of "ham" and the "g" of "ger" reach the orange rim. | `f/tok.png` |
| V7-15 | 0:07.3-0:09.3 | 1 | **The tokens' em is about 64 px against 63** (V6-21, open). Keep margin. | `f/tok.png` |
| V7-16 | 1:53.4-1:55.0 | 1 | **Room words still touch while the back word fades** (1:54.3 "est ouvert" over "the river"; 1:54.4 "la maison" over "auf der Matte"). Words drift over the callout and stacks, and a few are cut by the frame edges (1:54.5, 1:54.9). V6-11 is mostly fixed: no large overlaps at full strength, no heap outside. | `f/words.png`, `t/w0153.jpg` |
| V7-17 | 2:22.7 | 1 | **One drawing where rain is sparser in the column above "river"** (zone flag, rain_ratio 0.68). Not visible as a patch by eye. Keep rain density even in layout. | `f/river.png`; `g/zone.txt` |
| V7-18 | 0:59.4-1:00.0 | 1 | **The descent turns into a lateral move through a slow point**: the city band at 23-28 px/s, and the underside band at 9-13 px/s for 0.2 s (0:59.7-0:59.8). G8 reads 15-17 px/s. It passes. | `s/bands.py` output |
| V7-19 | 1:45.9-1:46.0 | 1 | **The callout's blank line reaches x about 1,838 at 1080p**, 14 px past title-safe, during the truck. It is a line, not a letter. | `f/callout.png` |
| V7-20 | 0:41.7-0:43.0 | 1 | **C4's parapet enters at about 1,100 px/s** (G8 lurch 197 → 1,105 at 0:42.0; V6-18, open). | G8 |
| V7-21 | 2:10.6-2:12.5 | 1 | **G2's C14 exemption depends on reading C14 as "tracking her block"** (cap 1.4/s). On a plain move's caps it would fail: lateral 0.58 against 0.5. On my decode only 2:12.2 (60.1 %) is over 60 %, so it barely matters here. State the classification in §2.5 for layout. | `g/r82_g2.txt` |
| V7-22 | whole film | 1 | **The animatic's audio is not a production stem** (V6-23, carried). | - |
| V7-23 | 0:49.4-0:50.3; 0:19.5-0:35.4; 1:48-1:52.5 | 1 | **Accepted by the plan** (V6-24): the Spanish postcard's brevity, the strip past both edges, the stacks cut by the frame edge. | Sheets |

## The editor's notes, checked

| Editor's claim | My measure | Agrees? |
|---|---|---|
| G8: 0 stops, 0 starts, 11 lurches, 18 textured, 18 not measurable | Re-run identical. In v7 the not-measurable steps hide nothing, but the rule could later (V7-03) | Yes |
| G9: 176 events, 0 whole-frame jumps, no subject pops | Same list. New events since v6 looked at: none is a pop | Yes |
| C15 is one rise; a 10 x perspective drop at 2:21.3-2:21.5 | Camera continuous, yes. But it is two drops (mid band at 2:21.2, lower band 605 → 121 at 2:22.4), and the near roof passes at about 1,000 px/s (V7-01) | Partly |
| Strip line crossing at 0:28.4-0:28.6 only | It recurs at every copy to about 0:34.0 (V7-02) | **No** (understated) |
| Ring on the film: 0 under 4.5, river lowest 4.79 | Hero 5.41-5.62, river 4.94-5.43, message 5.75-5.85, son 6.15-6.27 | Yes |
| Steps over 60 %: C4 61-62 %, C14 61 % | On my decode only 2:12.2 at 60.1 % (decode-dependent, as in v6) | Yes in shape |
| Board clean after 1:42.85 | Clean 1:42.9-1:44.0; nothing returns | Yes |
| Answers fade 0.34 s; pages lift from the laptop over 0.45 s; trail thread present from 1:23.9 | Seen in the crops | Yes |
| The newborn cloud gathers from wisps | Motes and wisps at 1:58.6-1:59.8, a flat body by 2:00.0 | Yes |
| Layer never a plate or lens | None seen at 0.1 s steps over 2:03.6-2:07.0 | Yes |
| Settle at most 1.23 x per drawing | Width steps of at most 1.229 x (2:19.7-2:20.5) | Yes |

## v6 fault status

| v6 | Rank (v6) | Status in v7 | Note |
|---|---|---|---|
| V6-01 film reads as a plate, saucer or lens | 3 | **Fixed** | Ragged puffs from below, at level and from above. Residual look: V7-06 (rank 1). |
| V6-02 "cup" returns on the erased board | 3 | **Fixed** | Board clean 1:42.9-1:44.0. |
| V6-03 G2 amendment too loose | 2 | **Fixed** | Narrowed to 10 fps animatics, two stretches and the plan camera's caps; r82_g2 PASS (re-run). Note V7-21. |
| V6-04 contrast under 4.5 on the film | 2 | **Fixed** | Lowest by my ring 4.94 ("river", 2:24.0). |
| V6-05 pad strobes | 2 | **Fixed** | Continuous streak; reads as one fast pad. |
| V6-06 C15 swoop, settle, rise | 2 | **Replaced** | No brake. Perspective drops and a near-roof pass remain (V7-01, rank 2). |
| V6-07 settle 1.32-1.39 x | 2 | **Fixed** | At most 1.23 x. |
| V6-08 trail thread pops | 2 | **Fixed** | Thread present throughout; the light runs down from 1:25.1. |
| V6-09 lease pages pop | 2 | **Fixed** | Grow from one small page at 0:46.7 into a loose fan. |
| V6-10 answers fade in one drawing | 2 | **Fixed** | 0.3-0.4 s. Beads over faint glyphs: V7-13 (rank 1). |
| V6-11 room words overlap and heap | 2 | **Mostly fixed** | V7-16 (rank 1). |
| V6-12 region stickers and disc | 2 | **Open (style frames)** | V7-07. |
| V6-13 valley arch and bubbles | 2 | **Open (style frames)** | V7-08. |
| V6-14 newborn cloud as an icon | 2 | **Fixed** | Gathers from wisps. |
| V6-15 cliff base | 2 | **Open (style frames)** | V7-09. |
| V6-16 near-empty board | 2 | **Open** | V7-10. |
| V6-17 blocks, coast, flat fills | 2 | **Open (style frames, layout)** | V7-11. |
| V6-18 C4 parapet entry | 1 | **Open** | V7-20. |
| V6-19 lifts 1.26-1.27 x | 1 | **Fixed** | 1.22 x and 1.23 x. |
| V6-20 capsules form over 0.2 s | 1 | **Open** | V7-14. |
| V6-21 tokens' em borderline | 1 | **Open** | V7-15. |
| V6-22 G8 false positive and C14 | 1 | **Fixed, with new openings** | 1:14.4 now reads 252-275 px/s; C14 steps listed. Run-splitting and override: V7-03 (rank 2). |
| V6-23 audio not a stem | 1 | **Open (production mix)** | V7-22. |
| V6-24 accepted items | 1 | **Accepted** | V7-23. |

**Totals.** Fixed: 13 (V6-01, 02, 03, 04, 05, 07, 08, 09, 10, 14, 19, 22; V6-06 replaced by a lower-order fault). Mostly fixed: 1 (V6-11). Open or accepted: 10, all at rank 2 or 1, with the look items owed to style frames.

## Conditions carried to layout (binding for layout's own lock)

1. **V7-01.** Re-measure C15 per band on the layout camera: no band of 25 % or more of the frame changes speed by more than 3 x within 0.2 s (the sky excepted), and the near roof stays at 600 px/s or less, or out of frame.
2. **V7-02.** No line crosses a letter and no legible glyph is sliced as the strip copies rise: tidemark under the glyphs, each copy in its own band.
3. **V7-03.** Fix G8 before it gates layout or renders: not-measurable steps count as unresolved, never split a stop run, and the textured-flow override needs the plan camera to agree.
4. **V7-04, V7-10.** The plain at 0:13.6-0:14.4 and the board at 1:42.9-1:44.0 get secondary life. Neither may go slower.
5. **Style frames 13-18** take V7-05 to V7-09 and V7-11.
6. **Rank 1 items** as listed, with margins kept on em (tokens), contrast (5:1 on the encode), the 15 px/s design speed (0:01.1, 0:59.7) and title-safe (callout line).

## Evidence (scratch, not in the repo)

- **Tool output:** `/tmp/rv7/g/`: `g8.txt`, `g8_speed.npy`, `g9.txt`, `g9.jpg`, `r82_g2.txt`, `zone.txt`.
- **Measures:** `/tmp/rv7/s/`: `meas.npz`, `patch.npy`, and the scripts `decode.py`, `meas.py`, `patch.py`, `slow.py`, `band2.py`, `bands.py`, `ring.py`, `cream.py`, `patch_txt.py`, `tile.py`, `crop.py`, `pairs.py`.
- **Contact sheets and tiles:** `/tmp/rv7/t/`: `sheet1-5.jpg` (1 fps); `w0028`, `w0029`, `w0124`, `w0130`, `w0141`, `w0144`, `w0153`, `w0158`, `w0203`, `w0219`, `w0222` (10 fps tiles); `g9a.jpg`, `g9b.jpg`.
- **Full-resolution crops:** `/tmp/rv7/f/`: `strip0284`, `strip0292`, `strip031`, `strip034`, `hero`, `river`, `tok`, `ans1`, `ans2`, `pages`, `trail`, `motif`, `motif2`, `callout`, `words`, `layer`, `sizes`.
