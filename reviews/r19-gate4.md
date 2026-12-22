# Round 19 gate, fourth review (independent; reviewer did not build the film)

Render: /home/claude/q4/render/r19/quadrillion-r19.mp4 (1920x1080, 30 fps, 144.2 s, 4326 frames, file time 2026-12-22 21:13 UTC). The audio is the unchanged mix.wav from 02:45. All times are film times; the voice starts 1.63 s in.
Evidence: /home/claude/q4/r19/review4/ev/. Contact sheets (1 fps, 480x270): /home/claude/q4/r19/review4/cs/sheet_01..06.jpg.

**Verdict: DON'T DELIVER (one blocker, a one-line fix).**
- Fixed: N2 and B6. The token lanes now join the river in clean Y-merges, with no X crossings and no stray straight dotted lines.
- Fixed in its objective part: B8. The plant now reads as a power station, and the current leaves it.
- New: one hard text fault. The "today" label enters through the right frame edge at full opacity, clipped (N4).

Calibrated score: **52/100** (third review 49, second 46, first 42).

## Items under review

| Item | Status | Evidence |
|---|---|---|
| N2, 1:23-1:29 rewind lanes | **resolved**. From 1:23.2 to 1:25.6 each tributary eases into the river from the south side and runs alongside it: Y-joins, no X. The white current is gone by about 1:23.5. There are no straight dotted lines across the frame, so the engine wrap fix holds. Residue (craft): from 1:24.8 to 1:26.2 the river climbs to the 2017 window in a wavy arch that arches over nothing now that the wire is gone | ev/N2_083.2-085.6_lanes-crop.jpg, ev/N2_083.6_lanes-join-3x.png, ev/N2_085.3_thread-wiggle-3x.png, ev/N2_082.5-089.5_strip.jpg |
| B6, 2:02-2:13 lanes joining the river | **resolved**. At 2:03.0, 2:03.5 and 2:04.0 each new lane rises from the south row of trees, curves tangent into the thread and runs beside it as a second strand. There are no X's from 2:04.5 to 2:11 | ev/B6_123.0_join-4x.png, ev/B6_123.5_join-4x.png, ev/B6_122.5-124.25_crop.jpg, ev/B6_124.5-131_river.jpg |
| B8, 1:10-1:24 plant and current | **resolved (objective part); craft residue**. Fixed: four brick chimneys, each with a soft drifting plume, read as a power station. The current starts at the plant's foot. Two lattice pylons are visible under the line. Residue: (a) after the pylons the line turns into a sharp V at the avenue (x ≈ 1095, y ≈ 815), then runs about 450 px along the avenue with no visible posts (the poles exist in the scene but are too small to read). (b) The "instruments" end of the chain shows only at 1:01-1:02, as a horizontal dotted line threading through the four shop windows and their machines, not as drops from poles. (c) The plant enters from the left edge late: it is absent at 1:14.0 and cut at 1:15.0, while "industrial revolution" is said at 1:14.4-1:15.4. It is whole from about 1:16 | ev/B8_076.5_full.png, ev/B8_076.5_plant-zoom-2x.png, ev/B8_076.5_line-avenue-zoom-2x.png, ev/B8_072-074-075-081.jpg, ev/C_060.8-062.2_current-at-shops.jpg |
| "today" exit 2:11-2:13 (builder's note) | **resolved**. It fades out by 2:11.8, well above the bottom edge | ev/T_130.6-133.6_today-exit_captions.jpg |

## New blocker

| # | Time | Fault | Evidence |
|---|---|---|---|
| N4 | 2:09.0-2:09.6 | The "today" label (50 px, alpha 1) is carried in through the **right frame edge**: "to", "tod", "toda" are clipped by x = 1920 for about 0.4 s, and it stays outside title-safe (x > 1824) until about 2:09.6. The builder's own sample confirms this: at 129.25 s the box is x 1843-1971, alpha 1. The builder's text check passed it only because the sample carries `after: True` and is excluded from the safe-area test; 461 samples from 36.5 to 131.75 s are skipped that way. The label also arrives 1.5 s after "today" is spoken (2:07.54). Fix: fade it in once it is inside safe, near the word | ev/T_128.8-129.5_today-enters-right-edge.png |

The same scan of the builder's samples finds only one other partial clip: the 0:45.75-0:46 window text sliding out with the pan. That text is fading (alpha 0.36) and anchored to the scene, so it passes.

## Measured table

| Check | Measured | Limit | Result |
|---|---|---|---|
| Hard cuts / single-frame pops | none. The reviewer's whole-film pop scan (frame change over 3.5x the neighbour median) finds 0 | 0 | pass |
| Seams 30, 36, 45, 54, 63, 72, 81, 90, 99, 108, 117, 126, 135 s | continuous (pop scan, and builder r19-seams4 reproduced in kind) | no jump | pass |
| Stillness | builder tool: 0 stretches over 2 s (reproduced). Reviewer 1 s-lag metric: only the end card, 2:21.7-2:23.9 (about 2.2 s, cloud drift keeps changing) | 2 s | pass (watch) |
| Camera pivots | 0:06.0-0:06.6 near still, then a 3-frame jolt to full speed. 0:44.4 and 0:49.1-0:49.6 corners. 1:35.0 a fast tilt that stops in about 4 frames. No hold over 0.6 s mid-move | no move-stop-move | pass; jolts are craft |
| Rushed moves | the page text vanishes in about 0.25 s at 1:56.5-1:56.75 during the pull-back (not a move the narration explains) | 0.6 s | pass; craft |
| Narration gaps | max 0.80 s (audio unchanged) | 0.8 s | pass (at limit) |
| Loudness / true peak / LRA | -14.6 LUFS / -1.2 dBTP / 3.3 LU | -14 ±1 / ≤ -1 | pass |
| Voice minus music | per line 24.7-32.2 dB. 10th percentile under 20 dB on "One stream" (13.5), "simple" (17.8), "named" (19.0), "hours" (19.7). Effects stem empty | ≥ 20 | pass on the mean |
| Digital silence | 1:21.72-1:22.47 (0.75 s, the score's stop at the act break); 0-0.55 s; 2:23.40 to the end | — | craft (unchanged) |
| Text crossed by lines or particles | none found | 0 | pass |
| Streams crossing | none (N2 and B6 fixed) | 0 | pass |
| Text inside title-safe | "today" clipped at the right edge, 2:09.0-2:09.6 | 90% | **FAIL (N4)** |
| Text size | "≈ 300 trillion tokens", "May 2024", "2017", "today" at about 45-50 px. They read at about 10 px at phone width | 48 px secondary | borderline |

## Per-section smells

| Section | Smells |
|---|---|
| 0:00-0:17 cloud, title, growth | The cloud top is cut by the frame at 0:00-0:02. Jolt at 0:06.6 |
| 0:17-0:39 city, writing, cube | The lines of writing fade before they reach the cloud. Small "≈ 300 trillion tokens" |
| 0:39-0:44 rain descent | Rain falls from above the frame with the cloud out of view at 0:41-0:42. 0:43 is a mostly empty grey wall |
| 0:44-0:59 shops | A wall of about 40 tiny repeated icons at 0:51-0:54. Window contents are blurred |
| 1:00-1:07 the two streams | The current reads as a dotted line threading through the windows. Rain comes from off-frame at 1:04-1:05, and the cloud enters cut by the top edge |
| 1:07-1:22 eras wide | The plant reads now. V-corner, and the line runs along the avenue with no visible posts. The plant arrives late on "industrial revolution" |
| 1:22-1:27 rewind | Clean joins. The arch into 2017 is unmotivated |
| 1:27-1:56 paper | The best section. The French blank waits about 10 s. The Transformer rows float in front of the window, unlabelled, not on the desk. The page text wipes in about 0.25 s at 1:56.5 |
| 1:56-2:11 exit, river | A mostly empty wall at 1:57.8-1:58.6. The "2017" label shows about 4 s before "twenty seventeen" is said. **N4** at 2:09 |
| 2:11-2:24 lit city, question | "how to use it / how to live through it" sit over the cloud (a halo keeps them legible). The "Next:" card restates the spoken question |

## Hadi's Dec 21 notes

| # | State |
|---|---|
| 1 City reads as buildings | resolved |
| 2 Swarm motion | resolved |
| 3 Electricity: plant, posts, buildings, instruments | mostly resolved. The plant and pylons read, and the current leaves the plant. The posts don't read in the wide, and the drops into the machines don't read at 1:01 (craft) |
| 4 Literal cloud; words rise in, tokens fall | partly. The rain falls from the cloud, but words fade before they arrive, and the rain source is off-frame at 0:41 and 1:04 |
| 5 Transitions | answered (unchanged since review 3) |
| 6 Not rushed or choppy | mostly (jolts at 0:06.6 and 1:35.0; page wipe at 1:56.5) |
| 7 No side notes | resolved |
| 8 No move-stop-move | resolved |
| 9 Stillness and pauses | resolved (at the limits) |
| 10 No cuts | resolved |
| 11 Streams meaningful, no crossings | resolved |
| 12 Boat removed | resolved |
| 13 End question gives no numbers | resolved |
| 14 Background never competes | mostly (captions over the cloud at 2:11-2:13) |

## Stream list

| Time | Stream | Source to destination | Fault |
|---|---|---|---|
| 0:21-0:24.5 | writing | windows, upward | fades before the cloud |
| 0:32-0:38.5 | band | up through the cube | clean |
| 0:40-0:43 | rain | cloud to roofs | source off-frame from 0:41 |
| 1:01-1:23.5 | white current | plant, pylons, along the avenue, to the token building | V-corner; posts unreadable |
| 1:04-1:23 | rain | cloud to the token building | source off-frame until 1:05 |
| 1:23-1:26 | orange river plus tributaries | south side into the river, back to the 2017 window | clean Y-joins |
| 1:49-1:56 | dotted rows | room dust into two floating stacks | unlabelled |
| 1:58-2:03 | thread | 2017 window, arch, along the avenue | arch unmotivated |
| 2:03-2:11 | new lanes, river | south side into the river, to the lit district | clean |
| 2:14-2:16 | one token | cloud to the question | clean |

## Craft scores (0-5)

| Category | Score | Weakest shot |
|---|---|---|
| Direction | 3 | 1:14-1:16 plant late on its line; floating Transformer |
| Motion craft | 3 | 0:06.6 and 1:35.0 jolts |
| Visual assets and depth | 3 | empty walls at 0:43 and 1:58; icon wall at 0:51 |
| Legibility | 3 | N4; 45-50 px secondary labels |
| Transitions | 3 | page wipe at 1:56.5 |
| Audio | 3 | no sound design; gate to digital zero at 1:21.72 |

## Calibrated score

**52/100.** The two faults Hadi named on Dec 21 that were still visible (crossing lanes, a "power station" that wasn't one) are fixed in the picture. The film has no cuts, pops, text crossings or crossing streams, and the paper scene is good. This is a real step up from round 18 (about 44) on his objective list. It is not a leap in craft: empty walls, the icon wall, rain from off-frame, the unlabelled Transformer, the duplicate "Next:" card and no sound design remain.

## Verdict

**Don't deliver.** One blocker:
- **N4**, 2:09.0-2:09.6: "today" enters clipped by the right frame edge at full opacity, outside title-safe.

Fix it (fade it in inside safe, near the word at 2:07.5), re-render that range, and check that frame range. With no other change, the gate then has no blocker.
