# Section Zero · Unit 5 · Visual Inventory (Cut 16)
Unit 5 "Inside the computer" (beats B049–B056), as published in Cut 16: 3,075 frames at 30 fps (1:42.5), film 5:38.57–7:21.07. Scene work/cut16/unit-05/Direction-05.blend (byte-identical to Cut 13/15). Read-only research; nothing changed or published. Frame numbers are Unit 5 local frames (F1 = film frame 10158).
## Summary
- **56 inventory rows** covering **722 animated objects** (9,224 animated F-curves) in 42 families, plus pauses, music and sign. **Keep 36 / Keep but adjust 20 / Remove 0.**
- Of the 20 adjusts: **15 apply overnight** (match Hadi's accepted patterns) and **5 Hadi's call**.
- **Completeness 96 %**: 42/42 animated families have a row; 1872/1873 changed frames (frame-diff of the Cut 16 film) fall inside a row; every still over 2 s is listed. Not done: the approved storyboard PDF (unit-05-APPROVED-v7) was not read page by page, and the exit neighbourhood check against Unit 6 is by the Unit 5 rules only.
- **Scans** (same curve_scans.py as Unit 3, byte-identical; it caught the Unit 2 v1 canoe blink F1101–1105 and 6 exit drifts): **0 blinks, 0 effective blinks**. 2,041 overshoot flags and 1,346 exit-drift flags, all explained: 1,743 are the 429 arc objects at their invisible 1-frame start/swap (frame diff = 0 changed pixels at F1550–1552, smooth fall to 0 at F1979); the rest are camera orbit paths and head curls inside camera moves (≤ 0.004 units, not landings) and the light-sweep segments, whose travel is the intended motion. **No visible pop, blink or drift.**
- **Music**: 4→5 join PASS. **5→6 join FAIL (pre-existing)**: 2.5 s under −55 dB beneath speech, lowest −76.7 dB at film 7:19.07. Cause measured: both unit score files have fades baked in. **A clean source exists**: both scores are cut from workshop-score.f32.wav (Unit 5 at source 53.22 s, Unit 6 at 68.22 s, correlation 1.00). Objectively correct fix (C below) removes the dip *and* the 2.07 s music-free film ending - no trade-off left.
- **No sound effect is baked into Unit 5's score** (no high-band spike > 20 dB over median), consistent with the consistency audit (effects only in the Unit 3 and 4 scores).
- **Sign**: the speed-arrows photo (F538–706) lacks the LANGUAGE MODELS sign that Unit 4 shows in the same shot. Hadi's call; options below.
## Inventory
| ID | Category | What | Frames | Local | Film | Words | Reason | Critique | Verdict | Decide |
|---|---|---|---|---|---|---|---|---|---|---|
|U5-01 | Continuity | Amber CRT phosphor dot shrinks and fades (hand-off from Unit 4) | F1–25 | 0:00.00–0:00.80 | 5:38.57–5:39.37 | (before "Remember") | Carries the last light of Unit 4 into the dark of the computer, so the cut is not a hard jump. | Measured smooth 0→off in 16 f; no blink. Correct. | Keep | - |
|U5-02 | Photo | Memory 01 "the tray" photograph grows from a small print to full frame (12 objects: print, acetate, copper, edge, rebate, cuts, counter "01") | F9–64 | 0:00.27–0:02.10 | 5:38.83–5:40.67 | Remember this photograph? | Recall of the Unit 3/4 tray photo; the question needs the picture in front of the viewer. | Reaches full size at F63, 26 f after "photograph?" (F37). Reads as "here it is" after the question - acceptable. No shutter/flash: this is recalling a photo, not taking one, so the "flash on keep" pattern does not apply. | Keep | - |
|U5-03 | Accent | Print accent 00 - highlight on the SIZE badge in the photo | F124–165 | 0:04.10–0:05.47 | 5:42.67–5:44.03 | one for size | Points at the size number as it is named. | Reaches 100 % at F134; "size" is F137, so it lands 3 f early. | Keep but adjust | apply overnight |
|U5-04 | Accent | Print accents 10/11 - highlight on the RECENT (history) badge | F154–197 | 0:05.10–0:06.53 | 5:43.67–5:45.10 | one for history | Points at the history number as it is named. | Reaches 100 % at F164; "history." F165 (−1 f). On the word. | Keep | - |
|U5-05 | Arrows | 13 coloured arrows (shaft, head, pin, nucleus) draw out over the photo from the origin | F184–223 | 0:06.10–0:07.40 | 5:44.67–5:45.97 | Together they gave each word a direction. | Turns each pair of numbers into an arrow: the core idea of the beat. | Finish F223 on "direction." (F222, +1 f). Origin glow ("Distant / hearth") fades up F184–204 with them. Correct. | Keep | - |
|U5-06 | Still | Hold on photo + arrows | F193–270 | 0:06.40–0:08.97 | 5:44.97–5:47.53 | they gave each word a direction. | Lets the arrows register before the lift. | 2.6 s still. Accepted pattern: a short accent on the key word during long stills. Proposal: one glow pulse on the origin/arrow heads on "direction." (F222), Units 1–2 glow mechanism. | Keep but adjust | apply overnight |
|U5-07 | Camera | Camera move: photo desaturates, the arrows lift off the print into 3D space (B049.1 silent lift) | F268–348 | 0:08.90–0:11.57 | 5:47.47–5:50.13 | (3.7 s silent lift) | Transition from the remembered 2D photo into the 3D "inside the computer" space. | Intentional silent beat (storyboard B049.1). Head/pin location curves overshoot during the move (scan) - these are morph paths inside the transition, max 0.004 units, not landing overshoots. Keep. | Keep | - |
|U5-08 | Photo | Memory 01 photo fades out | F273–303 | 0:09.07–0:10.07 | 5:47.63–5:48.63 | (silent lift) | The photo dissolves as its arrows leave it. | Fade is right here: the photo is a memory dissolving, and Unit 5 uses fades for both photos. | Keep | - |
|U5-09 | Grid | Datum grid X/Y (26 lines) fades in under the arrows | F303–348 | 0:10.07–0:11.57 | 5:48.63–5:50.13 | (silent lift) | Gives the size/history plane a floor. | Low-contrast by design (34 %). Correct. | Keep | - |
|U5-10 | Axis | Speed axis (dashed, 26 tick objects) grows up/down through the origin | F365–402 | 0:12.13–0:13.37 | 5:50.70–5:51.93 | Then we gave speed its own axis. | Draws the third axis as it is named. | Starts on "speed" (F365). Correct. | Keep | - |
|U5-11 | Label | Axis word "speed" grows in place at the top of the axis | F379–402 | 0:12.60–0:13.37 | 5:51.17–5:51.93 | its own axis. | Names the new axis. | Grows in place (scene label, accepted). 100 % about F402, 16 f after "axis." (F386). | Keep | - |
|U5-12 | Label | Tag SPEEDBOAT (plate, lettering, leader line) fades in | F400–417 | 0:13.30–0:13.87 | 5:51.87–5:52.43 | That third number | Names the arrow that is about to rise. | Plate appears as a dark rectangle at F401 then fades up over 17 f (frame strip). Units 1–3 labels grow from a ~3 % dot with bounces; this one only fades. Accepted pattern for scene labels: grow in place with the kit bounce. | Keep but adjust | apply overnight |
|U5-13 | Motion | Speedboat arrow lifts above the plane: lift line, projection, foot mark | F436–471 | 0:14.50–0:15.67 | 5:53.07–5:54.23 | lifted some arrows above the plane | Shows the third number raising an arrow. | Starts on "lifted" (F437). Correct. | Keep | - |
|U5-14 | Label | Tag HOUSEBOAT fades in | F466–484 | 0:15.50–0:16.10 | 5:54.07–5:54.67 | above the plane and | Names the arrow that will drop. | Same as SPEEDBOAT tag: fade only, no grow. Harmonise with the speedboat tag. | Keep but adjust | apply overnight |
|U5-15 | Motion | Houseboat arrow drops below the plane (lift line, projection, foot) and five more arrows (coracle, cutter, hovercraft, runabout, trireme) dip below | F484–523 | 0:16.10–0:17.40 | 5:54.67–5:55.97 | and sent others below it. | Shows negative speed for several boats. | Group drop runs F484–523 and settles F516–523 around "below" (F517); houseboat settles F513–532. Lands on the word as a group. Keep. | Keep | - |
|U5-16 | Exit | Tags, lifts, feet, projections and grid fade out together | F530–543 | 0:17.63–0:18.07 | 5:56.20–5:56.63 | (B050→B051 gap) | Clears the 3D overlays as photo 2 comes in. | Fade is a crossfade into photo 2, where the same tags reappear as print. Correct for these assets. | Keep | - |
|U5-17 | Photo | Memory 02 "speed" photograph (6 objects, counter "02") fades in | F538–556 | 0:17.90–0:18.50 | 5:56.47–5:57.07 | Here, each boat sits at the tip of its arrow. | Recalls the Unit 4 speed-arrows photo. | Fade-in matches photo 1 exit. Inside the print the workshop has no LANGUAGE MODELS sign (see Sign). | Keep | - |
|U5-18 | Still | Hold on photo 2 | F554–614 | 0:18.43–0:20.43 | 5:57.00–5:59.00 | each boat sits at the tip of its arrow. | Reading time for 13 labels. | 2.0 s - below the ~2.5 s flag. Keep. | Keep | - |
|U5-19 | Accent | Print examples runabout + yacht highlighted | F614–649 | 0:20.43–0:21.60 | 5:59.00–6:00.17 | Size, | The small/large pair illustrates size. | 100 % at F625; "Size," F624 (+1). On the word. | Keep | - |
|U5-20 | Accent | Print example galleon highlighted | F632–668 | 0:21.03–0:22.23 | 5:59.60–6:00.80 | history, | Old ship illustrates history. | 100 % at F642; "history," F639 (+3 f late). Shift −3. | Keep but adjust | apply overnight |
|U5-21 | Accent | Print examples cutter + speedboat highlighted | F653–696 | 0:21.73–0:23.17 | 6:00.30–6:01.73 | and speed | Fast boats illustrate speed. | 100 % at F664; "speed" F661 (+3 f late). Shift −3. | Keep but adjust | apply overnight |
|U5-22 | Photo | Memory 02 photo fades out | F679–706 | 0:22.60–0:23.50 | 6:01.17–6:02.07 | how one differs from the next. | Return to 3D. | Correct; same exit as photo 1. | Keep | - |
|U5-23 | Camera | Camera re-frames the 3D arrows; size and history axes + words grow in | F709–792 | 0:23.60–0:26.37 | 6:02.17–6:04.93 | from the next. But what makes them all boats? | Rebuilds the full 3-axis picture after the photo. | Axis words "size" (full ~F739) and "history" (~F748) come ~90 f after they were spoken (F624/F639) because the photo was on screen then. They now label the axes - acceptable. | Keep | - |
|U5-24 | Pause | Gap after "But what makes them all boats?" | F773–803 | 0:25.73–0:26.73 | 6:04.30–6:05.30 | boats? → What they share | Rhetorical question needs ~1.6 s. | Measured 1.41 s. Researched value ~1.6 s → +6 frames (move voice only). Camera is still at F792–838, so a held frame exists. | Keep but adjust | apply overnight |
|U5-25 | Exit | Axis words + axes fade out | F820–859 | 0:27.30–0:28.60 | 6:05.87–6:07.17 | needs one more direction | Clears the 3 named axes before the fourth direction. | Fades during a camera move. All Unit 5 exits are fades (photos, overlays) - consistent within the unit. Kit labels in Units 1–3 shrink, but these are axis names dissolving with their axes, not flown labels. Keep; noted for neighbourhood check with Unit 6. | Keep | - |
|U5-26 | Camera | Camera orbits: the arrow star turns to face us (perpendicular view) | F838–985 | 0:27.90–0:32.80 | 6:06.47–6:11.37 | perpendicular to all three. In the workshop there was no room for it. | Prepares the "fourth direction" reveal. | Smooth. Correct. | Keep | - |
|U5-27 | Still | Hold on the arrow star | F982–1068 | 0:32.70–0:35.57 | 6:11.27–6:14.13 | no room for it. In here, there is. Look closer. | Sets up "Look closer". | 2.9 s still. Proposal: one glow pulse on the origin on "there is." (F1031), Units 1–2 glow mechanism. | Keep but adjust | apply overnight |
|U5-28 | Pause | "Look closer." pause inside take B052.1 | F1068–1171 | 0:35.57–0:39.00 | 6:14.13–6:17.57 | Look closer. … Keep the tips | Transcript-specified 3 s beat. | Intentional; camera pushes in during it. Keep. | Keep | - |
|U5-29 | Camera | Camera pushes in / around while heads keep their tips | F1063–1170 | 0:35.40–0:38.97 | 6:13.97–6:17.53 | Look closer. | Moves toward the origin. | Head location curves curl inside the move (scan: max 0.004 units) - path, not landing overshoot. | Keep | - |
|U5-30 | Accent | Tips pulse (13 heads + nuclei colour/scale) | F1165–1181 | 0:38.80–0:39.33 | 6:17.37–6:17.90 | Keep the tips where they are, | Points at the tips that must stay put. | Peaks around "Keep"/"tips" (F1171/1180). Correct. | Keep | - |
|U5-31 | Camera | Camera swings to the side: arrows trace back to a far-away origin | F1204–1348 | 0:40.10–0:44.90 | 6:18.67–6:23.47 | follow the arrows back. They don't start here. Their origin is much, much farther away. | Reveals that all arrows share a long common run from a distant origin. | Camera X/Y swing out and back (overshoot 0.26 of 0.28 span) is the orbit path by design; lands at F1348 on "away." (F1337, +11) - fine for a camera settle. | Keep | - |
|U5-32 | Still | Side view hold: long thin bundle from the origin | F1349–1438 | 0:44.93–0:47.90 | 6:23.50–6:26.47 | From the side, most of each arrow runs together. | Lets the viewer see the shared run. | 3.0 s with no visible change (diff), then the existing shimmer (next row) starts at F1439, 6 f after "together." (F1433). The still already ends in an accent near its key word - no new accent proposed. | Keep | - |
|U5-33 | Accent | Shimmer along all 13 arrows (head, shaft, pin, nucleus colour/scale pulse) | F1439–1521 | 0:47.93–0:50.67 | 6:26.50–6:29.23 | together. There are two ways to draw these arrows. | Marks the arrows as the subject of "two ways to draw". | Subtle brightening, visible in frame diff from F1471. Correct. | Keep | - |
|U5-34 | Pause | Gap B053→B053.1 ("…runs together." → "There are two ways") | F1434–1464 | 0:47.77–0:48.77 | 6:26.33–6:27.33 |  | Sentence pause. | 0.577 s; researched sentence range 0.7–0.95 s. +4 f would reach 0.7 s. Inside a still, so easy to cut. | Keep but adjust | apply overnight |
|U5-35 | Motion | Arcs bend: 429 arc objects + common run; the straight bundle bends at the local origin; camera moves to the front | F1551–1689 | 0:51.67–0:56.27 | 6:30.23–6:34.83 | As straight lines from the distant origin. Or bend them at the local origin. | Shows the second way to draw the arrows. | The bend starts at F1551 on "from the distant origin" and is mostly done by F1613 - before "bend" (F1646). The picture changes before its word. Fix would retime a 429-object block and its camera move (start on "Or" F1637, finish by "origin." F1674 = faster bend). Larger, taste-heavy change. | Keep but adjust | Hadi's call |
|U5-36 | Accent | Light sweep along the common run (14 light segments) | F1715–1779 | 0:57.13–0:59.27 | 6:35.70–6:37.83 | Their fourth coordinate is identical. | Highlights what all arrows share. | Runs across "identical." (F1739). Correct. | Keep | - |
|U5-37 | Motion | Magnify: the bent arrows spread wider apart (arcs + heads) | F1772–1845 | 0:59.03–1:01.47 | 6:37.60–6:40.03 | Here we magnify the differences in the other three. | Exaggerates the three local differences. | Starts on "Here" (F1772). Longship head overshoots ~1 span at F1803 inside the spread - small, reads as the spring of the magnify. Keep. | Keep | - |
|U5-38 | Motion | Arcs straighten again; camera back to the side view | F1846–1978 | 1:01.50–1:05.90 | 6:40.07–6:44.47 | We'll stay with the straight lines, and bring the local view back when we need it. | Returns to the straight-line drawing used for the rest of the unit. | Straightening ends F1978, after "need it." (F1953). Same sync question as the bend; decide together. | Keep but adjust | Hadi's call |
|U5-39 | Exit | Arc objects cut out at F1978 (hand-off to the straight bundle) | F1978–1978 | 1:05.90–1:05.90 | 6:44.47–6:44.47 |  | Swap from bent geometry to straight geometry. | Frame diff falls smoothly to 0 at F1979 - invisible hand-off. Scan "exit drift" flags here are the swap, not drift. | Keep | - |
|U5-40 | Boats | 13 wire-boat drawings (52 objects) draw in above/below the bundle | F1991–2120 | 1:06.33–1:10.63 | 6:44.90–6:49.20 | On the tray, those tips looked far apart, as if each boat pointed its own way. | Puts the real boats back beside their arrows. | Start on "tray," (F1997). Correct. | Keep | - |
|U5-41 | Boats | Wire boats regroup as the camera shows they point almost the same way | F2120–2380 | 1:10.63–1:19.30 | 6:49.20–6:57.87 | From here, they point almost the same way. | Same arrows, new view. | Correct. | Keep | - |
|U5-42 | Arrow | Mean (average) arrow draws out in amber along the bundle | F2233–2263 | 1:14.40–1:15.40 | 6:52.97–6:53.97 | This middle arrow is their average. | Introduces the average direction. | Ends F2263; "average." F2259 (+4). Close; keep. | Keep | - |
|U5-43 | Accent | Light sweep along the mean arrow (14 segments) | F2319–2391 | 1:17.27–1:19.67 | 6:55.83–6:58.23 | it stands for what makes a boat a boat. | Highlights the meaning of the average. | Sweeps across "boat a boat." (F2359–2374). Correct. | Keep | - |
|U5-44 | Exit | Wire boats fade out | F2381–2420 | 1:19.33–1:20.63 | 6:57.90–6:59.20 | Let's make up a word | Clears room for the word card. | Fade matches the unit's other exits. Correct. | Keep | - |
|U5-45 | Card | Word card "boatness" (porcelain + amber edge + lettering) fades in above the bundle | F2432–2447 | 1:21.03–1:21.53 | 6:59.60–7:00.10 | for it. Boatness. | The made-up word. | Lettering 100 % at F2443; "Boatness." F2447 (4 f early). Shift +4 so it lands on the word. | Keep but adjust | apply overnight |
|U5-46 | Accent | "ness" ending underlined/coloured on the card | F2486–2508 | 1:22.83–1:23.57 | 7:01.40–7:02.13 | We usually add "ness" | Points at the suffix. | 100 % at F2507; "ness" F2500 (+7 f late). Shift −7. | Keep but adjust | apply overnight |
|U5-47 | Words | "kind" appears left, then "ness" joins it (kindness) | F2544–2591 | 1:24.77–1:26.33 | 7:03.33–7:04.90 | Kind becomes kindness. | Example of the normal use of -ness. | "kind" 100 % F2565 vs word F2554 (+11); "ness" F2591 vs "kindness" F2580 (+11). Fades are centred on the word, not landing on it. | Keep but adjust | apply overnight |
|U5-48 | Words | "dark" appears right, then "ness" joins it (darkness) | F2597–2640 | 1:26.53–1:27.97 | 7:05.10–7:06.53 | Dark becomes darkness. | Second example. | "dark" F2619 vs F2608 (+11); "ness" F2640 vs F2629 (+11). Same fix: shift −11. | Keep but adjust | apply overnight |
|U5-49 | Accent | "boat" root highlighted on the card | F2650–2675 | 1:28.30–1:29.13 | 7:06.87–7:07.70 | But boat is a noun. | Contrast: noun + ness. | 100 % at F2669; "boat" F2662 (+7). Shift −7. | Keep but adjust | apply overnight |
|U5-50 | Exit | kindness / darkness fade out | F2684–2710 | 1:29.43–1:30.30 | 7:08.00–7:08.87 | We just made up a word | Leaves boatness alone. | Correct. | Keep | - |
|U5-51 | Still | Hold on "boatness" card alone | F2710–2820 | 1:30.30–1:33.97 | 7:08.87–7:12.53 | and somehow you understood it. We'll come back to that. | Lets the idea land. | 3.7 s still. Proposal: one glow on the card on "understood" (F2756). | Keep but adjust | apply overnight |
|U5-52 | Pause | Gap B055→B056 ("We'll come back to that." → "Now look back") | F2806–2833 | 1:33.50–1:34.40 | 7:12.07–7:12.97 |  | Section turn. | 0.764 s. A section shift is usually 1.1–1.5 s; but "Now look back" continues the same picture. Lengthening adds film time (see music ending). | Keep but adjust | Hadi's call |
|U5-53 | Exit | Card fades out | F2817–2832 | 1:33.87–1:34.37 | 7:12.43–7:12.93 | that. | Clears for the final turn. | Correct. | Keep | - |
|U5-54 | Camera | Camera looks back down the mean arrow: shafts line up and the star pattern of photo 2 returns | F2833–2975 | 1:34.40–1:39.13 | 7:12.97–7:17.70 | Now look back down that arrow, toward the local origin. As the shafts line up | Closes the loop to the second photograph. | Head curls inside the move (≤ 0.004 units) are path. Lands F2975 on "the" (F2976). Correct. | Keep | - |
|U5-55 | Still | End hold on the star pattern | F2975–3075 | 1:39.13–1:42.47 | 7:17.70–7:21.03 | the pattern from our second photograph comes back into view. | Final image hands to Unit 6. | 3.4 s still at the unit end while the line is spoken. Option: faint "02" photo frame ghost on "second photograph" (F3008). Creative addition - not an accepted pattern. | Keep but adjust | Hadi's call |
|U5-56 | Sign | Workshop inside the speed-arrows photo (B040-exposure.png, F538–706) has no LANGUAGE MODELS sign | F538–706 | 0:17.90–0:23.50 | 5:56.47–6:02.07 | Here, each boat sits at the tip of its arrow … | The sign is permanent in workshop scenes from Unit 1 on. | Unit 4 shows the sign behind the arrows (Cut 16 film ~4:58); Unit 5's copy of the same photo does not. See the Sign section. | Keep but adjust | Hadi's call |

## Pauses vs the researched table
| Between | Last words → next | Measured | Target | Action |
|---|---|---|---|---|
| B049→B050 | "direction." → B050 | 3.70 s | intentional silent lift (B049.1) | keep |
| B050→B051 | "it." → B051 | 0.48 s | sentence 0.7–0.95 s | Hadi's call: +7 f to 0.7 s needs a held frame at F541 - the overlays are fading into photo 2 there, so the cut point is awkward; keep unless he wants it |
| B051→B052 | "boats?" → B052 | 1.41 s | rhetorical question ~1.6 s | +6 f, apply overnight (held frame in F792–838) |
| B052→B052.1 | "is." → B052.1 | 0.79 s | sentence 0.7–0.95 s | keep |
| B052.1→B053 | "away." → B053 | 0.87 s | sentence | keep |
| B053→B053.1 | "together." → B053.1 | 0.58 s | sentence 0.7–0.95 s | +4 f, apply overnight (inside the 4.1 s still) |
| B053.1→B054 | "it." → B054 | 1.10 s | sentence | keep |
| B054→B055 | "way." → B055 | 0.72 s | sentence | keep |
| B055→B056 | "that." → B056 | 0.76 s | section turn 1.1–1.5 s | Hadi's call (adds film time) |

Pauses inside takes cannot be moved without cutting words (rule: voice takes are moved only): "Look closer." 3.05 s (intentional), 1.78 s after "distant origin." (covers the bend), others 0.47–0.78 s. "Remember this photograph?" has no internal pause after the question; the photo growing in fills it.
Net if all overnight pause changes are applied: **+10 frames** to Unit 5 (and to the film).
## Music: levels every 0.5 s across both joins
Bed = film-bed.wav (music only), voice = film-voice.wav, Cut 16 film time. Unit 5 local time in brackets. Rows under −55 dB are bold.
| Film s | Unit 5 s | Music dB | Voice dB |
|---|---|---|---|
| 332.57 | -6.0 | -46.8 | -18.6 |
| 333.07 | -5.5 | -45.9 | -18.6 |
| 333.57 | -5.0 | -47.0 | -16.1 |
| 334.07 | -4.5 | -43.8 | -31.2 |
| 334.57 | -4.0 | -43.6 | -22.7 |
| 335.07 | -3.5 | -42.0 | -14.7 |
| 335.57 | -3.0 | -43.9 | -19.0 |
| 336.07 | -2.5 | -53.0 | -23.6 |
| 336.57 | -2.0 | **-59.5** | -14.6 |
| 337.07 | -1.5 | -44.5 | -16.9 |
| 337.57 | -1.0 | -49.2 | -27.4 |
| 338.07 | -0.5 | -52.8 | -86.3 |
| 338.57 | +0.0 | **-56.5** | -80.9 |
| 339.07 | +0.5 | **-58.6** | -17.2 |
| 339.57 | +1.0 | -41.4 | -16.1 |
| 340.07 | +1.5 | -43.6 | -17.3 |
| 340.57 | +2.0 | -42.2 | -18.1 |
| 341.07 | +2.5 | -47.1 | -19.3 |
| 341.57 | +3.0 | -50.9 | -16.2 |
| 342.07 | +3.5 | -51.8 | -16.8 |
| 342.57 | +4.0 | -53.8 | -18.9 |
| 434.57 | +96.0 | -43.3 | -15.7 |
| 435.07 | +96.5 | -40.5 | -17.3 |
| 435.57 | +97.0 | -40.4 | -33.0 |
| 436.07 | +97.5 | -40.9 | -17.5 |
| 436.57 | +98.0 | -41.9 | -17.0 |
| 437.07 | +98.5 | -41.9 | -17.0 |
| 437.57 | +99.0 | -49.8 | -18.6 |
| 438.07 | +99.5 | **-58.0** | -18.1 |
| 438.57 | +100.0 | **-67.9** | -15.9 |
| 439.07 | +100.5 | **-76.7** | -16.1 |
| 439.57 | +101.0 | **-62.5** | -18.3 |
| 440.07 | +101.5 | **-57.6** | -25.6 |
| 440.57 | +102.0 | **-59.5** | -76.1 |
| 441.07 | +102.5 | -49.5 | -21.6 |
| 441.57 | +103.0 | -45.6 | -14.1 |
| 442.07 | +103.5 | -43.5 | -17.7 |
| 442.57 | +104.0 | -47.1 | -27.4 |
| 443.07 | +104.5 | -51.7 | -14.1 |
| 443.57 | +105.0 | -51.7 | -17.7 |
| 444.07 | +105.5 | -51.4 | -16.4 |
| 444.57 | +106.0 | -46.2 | -16.8 |

**4→5 (film 5:38.57): PASS** - one 0.5 s block at −59.5 dB (film 336.57) while the voice is speaking, then the join itself (338.57–339.07) falls between takes with no voice.
**5→6 (film 7:21.07): FAIL, pre-existing since Cut 13.** Music under −55 dB from film 438.07 to 440.57 s (2.5 s), lowest −76.7 dB at 439.07 s, while Hadi says "…comes back into view" and Unit 6 starts. Measured cause: u5-score.wav ends with a baked fade (its last three 0.5 s blocks −48.7, −55.7, −67.2 dB; median −44.4) and u6-score.wav starts with a baked fade-in (−79.5, −64.4, −57.4, −59.5, −51.5 dB, then normal; median −46.0). Neither is cut or looped by us - the files arrived that way.
**Fix options (whole-film music is replaced after Unit 14 anyway, but the rule is one untouched run per unit, joined seamlessly):**
1. **C - re-cut both runs from the clean source (objectively correct, recommended).** Both unit scores are the same recording, workshop-score.f32.wav (262 s): Unit 5 = source 53.22–155.72 s, Unit 6 = source 68.22–146.22 s (cross-correlation 1.00). The source has no fade at 155.7 s (levels −17 to −22 dB, normal) and runs to 262 s. So Unit 5's run can simply continue past its old baked fade, and Unit 6 can start where Unit 5 is cut ("the next unit continues where the last was cut"): Unit 6 = source 155.72 s onward, needs 78 s + 2.07 s ≈ 233.8 s, still before the source's own ending fade (~256 s). Result: **no dip, no crossfade needed, and the 2.07 s music-free film ending disappears too.** Cost: re-mix of the bed only (no video render), ~2–3 min; Unit 6's music content changes (nothing is synced to music, so allowed). Alternative C2: keep Unit 6 at source 68.22 s but take it clean (no baked fade-in) with a 1 s equal-power crossfade - also no dip, ending gap also fixable by extending Unit 6 from source.
2. **A - start Unit 6's existing score ~2.5 s earlier under Unit 5's tail with a 1 s crossfade** (the Cut 16 1→2 method). Dip shrinks to ~0.5 s. **Ending trade-off:** Unit 6's file ends 2.5 s earlier, so the music-free stretch at the film end grows from 2.07 s to ~4.6 s, under the last sentence of Unit 6.
3. **B - start Unit 6's run past its baked fade-in** (in-point +2.5 s). Same ending cost as A (~4.6 s silent end).
4. **D - leave it.** 2.5 s near-silence under speech at the 5→6 join stays until whole-film music replacement.
Recommendation: **C**. It is a structural fix at the source (Hadi 04:50: no patchwork), and it removes the ending-silence trade-off entirely, so that open Hadi call becomes moot. Note: Unit 3 v2 (−61 frames) shifts Units 4–6; the bed must be rebuilt after that cascade anyway, so C fits into that same re-mix.
## Sound effects in the score
u5-score.wav scanned in 20 ms frames: no high-frequency transient more than 20 dB above its median, no click or shutter signature. **No effect is baked into Unit 5's score.** Unit 5 has no photo-taking moment (both photos are recalled, not shot), so no shutter effect is needed; the "flash and shutter on keep" pattern does not apply here.
## Sign inside the speed-arrows photo (Hadi's call)
Unit 5 has no live workshop set. The workshop appears only inside two printed photos: photo 01 (tray, F9–303) shows the table top from above - no back wall, so no sign is expected; photo 02 (speed arrows, F538–706, local 0:17.9–0:23.5) is a still of the Unit 4 shot, made before the sign existed. In Cut 16 Unit 4 the same shot shows "LANGUAGE MODELS" glowing on the back wall behind the arrows (film ~4:58); Unit 5's print of that moment shows the dark wall with shelves and no sign. Comparison image: sign-photo-compare.jpg (top: Unit 4 live, bottom: Unit 5 photo texture).
- **Option 1 - update the photo (recommended):** replace B040-exposure.png with a still from the current Unit 4 frame (it already matches framing and labels). On screen: the 02 photo shows the sign faintly behind the arrows, exactly as in Unit 4, so the memory matches what the viewer saw 1 minute earlier. Cost: one texture swap + re-render F538–706 (169 frames). Fits "the sign never disappears".
- **Option 2 - leave it:** the photo keeps the old wall; a sharp viewer may notice the sign "missing" from a photo of a scene that had it.
## Change list
**Apply overnight (accepted patterns):**
- U5-03 Print accent 00 - highlight on the SIZE badge in the photo (F124–165): Reaches 100 % at F134; "size" is F137, so it lands 3 f early.
- U5-06 Hold on photo + arrows (F193–270): 2.6 s still. Accepted pattern: a short accent on the key word during long stills. Proposal: one glow pulse on the origin/arrow heads on "direction." (F222), Units 1–2 glow mechanism.
- U5-12 Tag SPEEDBOAT (plate, lettering, leader line) fades in (F400–417): Plate appears as a dark rectangle at F401 then fades up over 17 f (frame strip). Units 1–3 labels grow from a ~3 % dot with bounces; this one only fades. Accepted pattern for scene labels: grow in place with the kit bounce.
- U5-14 Tag HOUSEBOAT fades in (F466–484): Same as SPEEDBOAT tag: fade only, no grow. Harmonise with the speedboat tag.
- U5-20 Print example galleon highlighted (F632–668): 100 % at F642; "history," F639 (+3 f late). Shift −3.
- U5-21 Print examples cutter + speedboat highlighted (F653–696): 100 % at F664; "speed" F661 (+3 f late). Shift −3.
- U5-24 Gap after "But what makes them all boats?" (F773–803): Measured 1.41 s. Researched value ~1.6 s → +6 frames (move voice only). Camera is still at F792–838, so a held frame exists.
- U5-27 Hold on the arrow star (F982–1068): 2.9 s still. Proposal: one glow pulse on the origin on "there is." (F1031), Units 1–2 glow mechanism.
- U5-34 Gap B053→B053.1 ("…runs together." → "There are two ways") (F1434–1464): 0.577 s; researched sentence range 0.7–0.95 s. +4 f would reach 0.7 s. Inside a still, so easy to cut.
- U5-45 Word card "boatness" (porcelain + amber edge + lettering) fades in above the bundle (F2432–2447): Lettering 100 % at F2443; "Boatness." F2447 (4 f early). Shift +4 so it lands on the word.
- U5-46 "ness" ending underlined/coloured on the card (F2486–2508): 100 % at F2507; "ness" F2500 (+7 f late). Shift −7.
- U5-47 "kind" appears left, then "ness" joins it (kindness) (F2544–2591): "kind" 100 % F2565 vs word F2554 (+11); "ness" F2591 vs "kindness" F2580 (+11). Fades are centred on the word, not landing on it.
- U5-48 "dark" appears right, then "ness" joins it (darkness) (F2597–2640): "dark" F2619 vs F2608 (+11); "ness" F2640 vs F2629 (+11). Same fix: shift −11.
- U5-49 "boat" root highlighted on the card (F2650–2675): 100 % at F2669; "boat" F2662 (+7). Shift −7.
- U5-51 Hold on "boatness" card alone (F2710–2820): 3.7 s still. Proposal: one glow on the card on "understood" (F2756).
- Music fix C (bed re-mix only), done in the post-Unit 3 v2 cascade re-mix.
**Hadi's call:**
- U5-35 Arcs bend: 429 arc objects + common run; the straight bundle bends at the local origin; camera moves to the front (F1551–1689): The bend starts at F1551 on "from the distant origin" and is mostly done by F1613 - before "bend" (F1646). The picture changes before its word. Fix would retime a 429-object block and its camera move (start on "Or" F1637, finish by "origin." F1674 = faster bend). Larger, taste-heavy change.
- U5-38 Arcs straighten again; camera back to the side view (F1846–1978): Straightening ends F1978, after "need it." (F1953). Same sync question as the bend; decide together.
- U5-52 Gap B055→B056 ("We'll come back to that." → "Now look back") (F2806–2833): 0.764 s. A section shift is usually 1.1–1.5 s; but "Now look back" continues the same picture. Lengthening adds film time (see music ending).
- U5-55 End hold on the star pattern (F2975–3075): 3.4 s still at the unit end while the line is spoken. Option: faint "02" photo frame ghost on "second photograph" (F3008). Creative addition - not an accepted pattern.
- U5-56 Workshop inside the speed-arrows photo (B040-exposure.png, F538–706) has no LANGUAGE MODELS sign (F538–706): Unit 4 shows the sign behind the arrows (Cut 16 film ~4:58); Unit 5's copy of the same photo does not. See the Sign section.
- Pause B050→B051 (0.48 s, below the sentence range) - lengthening needs a cut in the crossfade to photo 2.
## Render estimate
Overnight items touch F124–165, F193–270, F400–543, F614–696, F773–838, F982–1068, F2432–2820: about 850 frames. The scene renders on the light CPU "export" path; Render speed for Unit 5 is not measured yet; at the Unit 2 v1 measured fast-path ~0.08 s/frame that is ~1.5 min, and at 0.3 s/frame ~5 min - **estimate 2–5 minutes of rendering** at one thread (measure on the first chunk), plus assembly and QA. Pause changes need no render (held frames). The sign option adds F538–706 (169 frames, already inside the batch). Hadi's-call arc retime (F1551–1978) would add ~430 frames.
