# Round 19 gate, third review (independent; reviewer did not build the film)

Render: /home/claude/q4/render/r19/quadrillion-r19.mp4 (1920x1080, 30 fps, 144.2 s, 4326 frames, built 2026-12-22 18:35 UTC; audio from mix.wav of 02:45, unchanged).
Evidence: /home/claude/q4/r19/review3/ev/ (B*/N* = earlier blockers, CAM = camera, C = craft). Contact sheets (1 fps, 480x270): /home/claude/q4/r19/review3/cs/sheet_00..05.jpg. All times are film times; the voice starts 1.63 s in.

**Verdict: DON'T DELIVER.** Four of the eight items are fixed: N1, N3, the text side of B3, and both camera stops. Three are still open:
- B6 and N2: token lanes still cross each other, the exact fault Hadi named on Dec 21. Putting the lanes "at one height" did not remove the crossings on screen.
- B8: only partly fixed. The power station still does not read as one, and the current still lies on the road, so Hadi's note 3 stays open.

No new objective fault was found. Calibrated score: **49/100** (second review 46, first 42). This is not a clear step up from round 18 (about 44).

## Items under review

| Item | Status | Evidence |
|---|---|---|
| N1, 0:36.8-0:39 band | **resolved**. The band rises through the cube once, at an even pace, from 0:36.85 to about 0:38.5, and leaves through the top as a fading outline. The cube stays whole in frame (it is no longer cut from 0:38). Small residue: the second pass is finished before "again and again" (0:38.5-0:39.1) is said | ev/N1_036.5-039.5.png |
| B3, 1:01-1:07 captions and rain | **resolved for text**. The captions end at about x 1030 and the nearest rain is at x 1130 or more; no rain touches any letter from 1:04 to 1:07. Residue (craft): from 1:04.4 to 1:05.3 the rain falls from above the frame before the cloud slides in, and the cloud is cut by the top edge until about 1:06.2 | ev/B3_065.5_captions-clear-of-rain.png, ev/B3_zoom_064.4-065.6.png, ev/B3_064.0-066.5.png |
| B8, 1:10-1:22 plant and electricity | **partly open**. Fixed: no lit windows on the stacks, two faint lattice pylons are visible, and the plant is inside the frame from 1:16. Still wrong: (a) the four stacks read as four slim towers, with no smoke, no visible turbine hall and no plant body. The lit blocks around them dominate. (b) The current starts mid-air at a small coil beside the fourth stack. It drops from pylon height to street level in a sharp V at the avenue (x ≈ 1095, y ≈ 820), then runs along the road surface, with no posts, to the token building. That is its longest stretch. (c) There are no instruments. Note 3 asked for plant, then posts, then buildings, then instruments; only the buildings read. (d) From 1:14.2 to 1:15.5, during "If the industrial revolution", the plant is still cut by the left edge | ev/B8_076.5_full.png, ev/B8_076.5_plant-zoom.png, ev/B8_080.0_plant-pylons-zoom.png, ev/B8_072-082_eras.png |
| N2, 1:22-1:25 rewind | **open**. The white current now fades out by 1:23.6 (fixed). But from **1:23.3 to 1:24.6** the orange token lanes on the avenue still split and rejoin in eye-shaped loops. Dotted lanes cross solid lanes in visible X's. The 3x crop at 1:23.87 shows at least three crossings | ev/N2_083.87_lanes-cross-3x.png, ev/N2_lanes_2x_f2502_2516_2525.png, ev/N2_083.0-083.7_current-fade.png |
| B6, 2:03-2:05.5 lanes joining the river | **open**. At 2:03.0, 2:03.33 and 2:03.67, each new lane rises from the south row of trees, crosses the older thread and carries on north of it, while the old thread carries on beneath. These are true X crossings, not merges. From 2:04.5 to 2:05.5 the lanes are near-parallel and merge cleanly | ev/B6_123.00+123.67_lane-crosses-thread-3x.png, ev/B6_123.0-126.0_lanes-zoom.png |
| N3, 1:45-1:56 "there" and the Transformer | **resolved** (objective part). The "there" wash ends at x ≈ 965, inside the page (edge ≈ 1000), and no dots touch any text. Craft: the "object" is the same 2 x 6 dotted rows, gathered from the room's dust. It floats in front of the window above the desk rather than standing on it. It has no label, so a general viewer won't read it as "the Transformer" | ev/N3_112.5_there-inside-page_transformer-floats.png, ev/N3_107.8-111.0_transformer-forms.png |
| Camera stop 0:49-0:50 | **resolved**. The pan eases out to zero at 0:49.2 and a tilt starts at 0:49.5. That is a 0.3 s corner (frame change 0.8-1.3), with no hold | CAM_048.6-055.0_act2-loop.png; motion table below |
| Camera stop 0:52.4-0:53.8 | **resolved**. It is now one loop: back from shop 3, past the whole facade still sliding right, in to shop 4. Frame change never drops below 2.4 between 0:50 and 0:56, and there is no reversal hold | ev/CAM_048.6-055.0_act2-loop.png |

## New blockers

None found.

## Measured table

| Check | Measured | Limit | Result |
|---|---|---|---|
| Hard cuts / single-frame pops | none. One synced accent at 0:32.30, where the band lights on "ten" (frame change 1.59 against 0.5) | 0 | pass |
| Seams 30, 36, 45, 54, 58.9, 63, 72, 81, 90, 99, 108, 117, 126, 135 s | continuous. At 36.0 the frame change steps from 0.6 to 1.5 as the band starts its fade; checked frame by frame, there is no jump | no jump | pass (ev/SEAM36_f1077-1082_band-top.png) |
| Stillness | builder tool: 0 stretches over 2 s (reproduced). Reviewer metric: the end card 2:21.7-2:23.8 runs 2.2 s at under 0.2 change. Over 2.1 s, 1,447 pixels still change by more than 25 levels (cloud drift), so it is not frozen | 2 s | pass (watch) |
| Camera pivots (6) | 0:06.0-0:06.7 hold, then a 0.4 s tilt (jolt). 0:44.4 fast tilt into a slow pan. 0:49.2 a 0.3 s corner. 1:07 slow. 1:35.3 fast tilt stops in about 0.2 s, then a slow pan. 1:41.7 smooth. None holds over 0.3 s mid-move | no move-stop-move | pass; the jolts are craft |
| Rushed moves | band pass now about 1.6 s. Camera jolt at 0:06.8-0:07.2 (about 0.4 s, not a move the narration explains) | 0.6 s | pass |
| Narration gaps | max 0.80 s (0:39.10-0:39.90, 1:21.73-1:22.53, 1:55.66-1:56.46) | 0.8 s | pass (at limit) |
| Audio dropout | 1:21.74-1:22.46: all audio at digital zero (-180 dB). The music falls from -24 dB to zero in about 40 ms, exactly as "cognitive power" ends. It is a gate, not a decay | — | craft (reads as an edit cut, not a dropout, because it lands on the act break) |
| Loudness / true peak / LRA | -14.6 LUFS / -1.2 dBTP / 3.3 LU | -14 ±1 / ≤ -1 | pass |
| Voice minus music | per line 24.7-32.2 dB. 10th percentile under 20 on "One stream" 13.5, "simple question" 17.8, "named" 19.0, "Millions of hours" 19.7. Effects stem empty | ≥ 20 | pass on the mean |
| Text crossed by lines or particles | none (B3 and N3 fixed) | 0 | pass |
| Streams crossing | 1:23.3-1:24.6 (N2); 2:03.0-2:04.3 (B6) | 0 | **FAIL** |
| Text inside title-safe | "today" label is carried out through the bottom edge at 2:12.3-2:12.6 at full opacity (past its read window) | 90% | craft |
| Text size | "May 2024" ticker cap height 37 px (about 53 px). "≈ 300 trillion tokens" cap height 35 px (about 49 px): the key number sits at the secondary minimum | 48 / 63 px | pass (borderline) |
| Player at phone width | not part of this render review; not tested | — | n/a |

## Per-section smells

| Section | Smells |
|---|---|
| 0:00-0:17 cloud, title, growth | Cloud top cut by the frame from 0:00 to 0:03. Camera jolt at 0:06.8 |
| 0:17-0:39 city, writing, cube | Writing lines fade before reaching the cloud. The last line's "H" sits 20 px from "tokens" at 0:24 |
| 0:39-0:44 rain descent | Left rain set enters from above the frame beside the cloud at 0:40.3. 0:43.5 is a mostly empty grey wall |
| 0:44-0:59 shops | Wall of about 40 tiny identical icons at 0:51-0:54. Window contents blurred |
| 1:00-1:07 the two streams | Rain source off-frame from 1:04.4 to 1:05.3 |
| 1:07-1:22 eras wide | B8. The rain bundle of about five streams narrows onto one roof |
| 1:22-1:27 rewind | N2 crossings |
| 1:27-1:56 paper | Best section. French blank waits about 10 s. The Transformer rows float, unlabelled. The page text fades in about 0.5 s at 1:56.3, unmotivated |
| 1:56-2:11 exit, river | 1:57.8-1:58.6 mostly empty wall. B6 crossings at 2:03.0-2:04.3 |
| 2:11-2:24 lit city, question | "how to use it / how to live through it" sit over the cloud at 2:11.3-2:13.5 (halo keeps them legible). "today" exits the bottom edge. The "Next:" card restates the spoken question in different words |

## Hadi's Dec 21 notes

| # | State |
|---|---|
| 1 City reads as buildings | resolved |
| 2 Swarm motion | resolved (ev/C_002.4-004.6_title-forms.png) |
| 3 Electricity: plant, posts, buildings, instruments | **open** (B8) |
| 4 Literal cloud; words rise in, tokens fall | partly: rain from the cloud yes; words fade before arriving; rain source off-frame at 0:40.3 and 1:04.4 |
| 5 Transitions | answered: the 0:43-0:58 list is Hadi's own wording, restored at his Dec 20 note; act 3 has transitions |
| 6 Not rushed or choppy | mostly resolved (N1 fixed); jolts at 0:06.8 and 1:35.3 |
| 7 No side notes | resolved |
| 8 No move-stop-move | resolved (both camera stops gone) |
| 9 Stillness and pauses | resolved (gaps at the 0.8 s limit) |
| 10 No cuts | resolved |
| 11 Streams meaningful, no crossings | **open** (N2, B6) |
| 12 Boat removed | resolved (not in the word file or the picture) |
| 13 End question gives no numbers | resolved |
| 14 Background never competes | mostly resolved (captions over the cloud at 2:11-2:13) |

## Stream list

| Time | Stream | Source to destination | Fault |
|---|---|---|---|
| 0:21-0:24.5 | writing | windows, upward | fades before reaching the cloud |
| 0:32-0:38.5 | band | up through the cube | clean |
| 0:40-0:43 | rain | cloud to roof (left set enters from off-frame) | source partly off-frame |
| 1:01-1:23.6 | white current | coil by the stacks, over the pylons, down to the road, to the token building | V-drop to street level, no posts (B8) |
| 1:04.4-1:23 | rain | cloud to the token building | source off-frame until 1:05.3; bundle converges on one roof |
| 1:23.3-1:24.6 | orange lanes | along the avenue, back to 2017 | **loops and X's (N2)** |
| 1:49-1:56 | dotted rows | room dust into two floating stacks | no label |
| 1:59-2:03 | orange thread | 2017 window, along the avenue | clean |
| 2:03.0-2:04.3 | new lanes | from the south side, joining the thread | **cross the thread (B6)** |
| 2:04.5-2:11 | river | merged lanes to the lit district | clean |
| 2:14-2:16 | one token | cloud to the question | clean |

## Craft scores (0-5)

| Category | Score | Weakest shot |
|---|---|---|
| Direction | 3 | 1:10-1:22 plant |
| Motion craft | 3 | 0:06.8 and 1:35.3 jolts |
| Visual assets and depth | 3 | 1:16-1:22 murky plant district; floating Transformer rows |
| Legibility | 4 | "≈ 300 trillion tokens" at the secondary size |
| Transitions | 3 | empty walls at 0:43.5 and 1:58 |
| Audio | 3 | no sound design; 40 ms gate to digital zero at 1:21.74 |

## Calibrated score

**49/100.** The film is now free of cuts, pops, text crossings and camera stops, and the paper scene is good. In one watch Hadi will still see token lanes crossing at 1:23-1:24 and 2:03-2:04, the fault he named, and a "power station" that is four towers and a glowing line on the road. A small step up from round 18, not a clear one.

## Verdict

**Don't deliver.** Blockers:
- **N2**, 1:23.3-1:24.6: token lanes loop and cross.
- **B6**, 2:03.0-2:04.3: new lanes cross the older thread.
- **B8**, 1:10-1:22: the plant does not read as a power station; the current drops to the road and runs without posts; no instruments (note 3).
