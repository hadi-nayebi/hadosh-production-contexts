# Round 19 gate: independent review (reviewer did not build the film)

Render: /home/claude/q4/render/r19/quadrillion-r19.mp4 (1920x1080, 30 fps, 144.2 s, 4326 frames, built 2026-12-22 08:41 UTC)
Evidence frames: /home/claude/q4/r19/review/ev/ (named B* = blocker, C* = craft); contact sheets /home/claude/q4/r19/review/cs/sheet_00..08.png (1 fps, 480x270, timecoded); jump tiles /home/claude/q4/r19/review/jumps/.

Timing note: in the mux the voice starts 1.63 s later than in Quadrillion-v7-take01-words.json ("Did" is at 0.12 s in the file and 1.75 s in the film). All times below are film times. Measured against that offset, the picture is in sync with the voice.

**Verdict: DON'T DELIVER.** There are 9 objective blockers: one hard cut, two visible jumps and a pop, text crossed by streams or particles twice, a stream crossing another, and the plant cut off at the frame edge and unreadable. Three of Hadi's Dec 21 notes (3, 10, 11) are open, and two (1, 4) are only partly resolved. Calibrated score: **42/100**. This is not a clear step up from round 18.

## Blockers (objective, each fails the gate)

| # | Time | Fault | Evidence |
|---|---|---|---|
| B1 | 0:36.0-0:37.3 | The rising line "Dear Maria, thank you!" (readable serif, about 50 px) runs straight through the glowing band's lines. Readable text is crossed by a line. | ev/B1_036.8_text-crossed-by-band.png |
| B2 | 0:36.07 (frames 1081-1082) | The band at the top of the cube jumps to mid-cube in one frame. This is at the 36.0 s chunk seam, which the builder's seam report marks "ok". | ev/B2_036.07_band-jumps.png (tiles 3 to 4) |
| B3 | 1:04.0-1:07.0 | The token rain streams pass through both captions ("the electron stream · energy / the token stream · intelligence"). Until about 1:05.5 they fall from above the frame with no visible source, and the cloud then enters cut off by the top edge (1:06). | ev/B3_065.2_..., ev/B3b_066.0_... |
| B4 | 1:22.57 (frame 2476 to 2477) | A hard cut from the "cognitive power" wide shot to a hazy sky and outline city. The frame difference is 22.5 against a neighbour median of 0.8. The flagged-parts claim of "no cuts" is false. | ev/B4_082.57_hard-cut.png (tiles 3 to 4) |
| B5 | 1:56.70-1:56.73 (frames 3501-3502) | Leaving the room, a dark wedge of geometry fills the lower right for one frame. The next frame jumps to an edge-on view of the paper. The camera passes through set geometry, and there is a visible jump. The collision report (0 hits) and the seam report miss it. | ev/B5_116.70_geometry-clip-jump.png (row 2, last tile, then row 3) |
| B6 | 1:59.0-2:05.0 | The orange token thread leaves the window, arcs over and comes down through the white electric stream (crossing at about x 1180, y 610 at 2:00.5). From 2:03 to 2:05 several orange threads braid over and under the wire and converge on one point at the right edge. Streams cross. This is the "arches over it" claim, and in screen space it is a crossing. | ev/B6_120.5_..., ev/B6b_124.5_... |
| B7 | 2:14.00 (frames 4019-4020) | The lit "today" buildings switch off in one frame. This is a pop. | ev/B7_134.0_lit-city-pops-off.png (tiles 2 to 3) |
| B8 | 1:10-1:22 | While "industrial revolution multiplied humanity's physical power" is spoken, the power plant is the subject. It is a small cluster of white sparkles, cut off by the left edge of the frame (x = 0), and does not read as a plant. No pylons are readable. | ev/B8_076.0_plant-illegible-cut-at-edge.png |
| B9 | 0:23.0-0:24.5 | The rising lines of writing ("Has anyone fixed this?") run into the large month cloud's particles. Readable text is crossed by particles. This is a different fault from the caption fix, which does hold. | ev/B9_024.0_writing-into-month-cloud.png |

Near-blockers, which a stricter reading fails:
- 0:06.63 (frame 199): the "3.2 quadrillion" type switches from dim to glowing in one frame, a single-frame style pop (ev/C_006.63_title-style-pop.png).
- 0:13.13: the month cloud's brightness drops in one frame (ev/C_013.13_cloud-dim-pop.png).
- 0:38-0:43: "every token of it goes to work" plays over an empty city dive and then a mostly empty grey wall. No token is on screen from 0:38 to 0:60. The line is unpaid by the picture (ev/C_040.5_no-rain.png, ev/C_042.0_empty-wall-no-tokens.png).

## Measured table

| Check | Measured | Limit | Result |
|---|---|---|---|
| Hard cuts | 1 (1:22.57) and 1 jump through geometry (1:56.70) | 0 without a stated reason | FAIL |
| Single-frame jumps and pops | 0:36.07 band jump; 2:14.00 lit-city pop; 0:06.63 type pop; 0:13.13 cloud dim | 0 | FAIL |
| Chunk seams (18, 24, 28, 30, 47, 58.9, 66, 73, 81, 90, 108, 117 s) | clean (frame-difference continuous) except 36.0 (band jump at +2 frames) | no jump | FAIL at 36.0 |
| Stillness, builder metric (frame-to-frame) | 0 runs over 2 s (reproduced) | 2 s | pass, but the metric is weak: any particle twinkle counts as change |
| Stillness, blurred 1 s and 2 s lag (reviewer metric) | no full still over 2 s. Near-still: 2:21.5-2:23.3 (about 1.8 s). Static wide 1:12.9-1:20.5 (about 8 s with only rain and current dashes moving; 1 s change 0.8-1.5 of 255) | about 2-3 s | pass, with a craft note |
| Camera rests | the builder's own stop-start report lists 8 near-zero camera rests, re-labelled "allowed". Act 2 measured: pan 0:44.6-0:45.4, hold, pan 0:48.2-0:49.0, hold 0.9 s, tilt 0:50.1-0:51.5, pan 0:51.6-0:52.2, hold 1.6 s, pan 0:54.0. Jolts of 0.2-0.3 s at 0:06.8-0:07.0 and 1:34.7-1:34.9 | one continuous motion | craft fail (window-by-window step rhythm), not counted as a blocker |
| Narration gaps | max 0.80 s (three act breaks), verified from the word file | 0.8 s | pass |
| Integrated loudness | -14.6 LUFS | -14 (±1) | pass (0.6 LU low) |
| True peak | -1.2 dBTP | ≤ -1 | pass |
| LRA | 3.3 LU | n/a | n/a |
| Music in speech gaps vs adjacent voice | 18.6 to 29.9 dB below | ≥ 20 under speech; may rise between lines | pass (gaps are between lines) |
| Digital silence | 1:21.75-1:22.45 all audio at -180 dBFS (the music hard-stops, then restarts at 1:22.45). Also 0-0.6 s and 2:23.4-2:24.2 | n/a | craft: the music cuts to digital zero rather than decaying; it lands on the act-2 break, so it reads as intended. The video.json music note still says this stop was placed for the removed boat pause |
| Text size | "May 2024 / Aug 2024 / … / 2026" ticker, "2017" (2:01-2:02) and "today" (2:09-2:13) about 45 px; "in French:" and the French line 50-60 px while read at 1:43-1:47 and about 45 px at 1:49-1:56 | 48 px secondary, 63 px must-read | borderline fail for the French line (it is the payoff) |
| Text in title-safe | the builder's own text-final.txt reports 1 failure ("≈" at 0:24.75), although the flagged-parts doc says 0. In the frame the "≈" sits at about x 108 (safe edge 96) | 90% | the report contradicts the doc; visually pass |
| Text crossed by line or particles | 0:23-0:24.5 (B9), 0:36.0-0:37.3 (B1), 1:04-1:07 (B3) | 0 | FAIL |
| Readable text over a scene element | 2:12.8-2:13.6 "how to live through it" over the cloud (scrim keeps it legible) | — | craft |

## Per-section smell table (1 fps contact sheet, plus full frames)

| Section | Smells | Notes |
|---|---|---|
| 0:00-0:17 token cloud, number, growth ticker | static-ish blur at 0:00-0:02 (the cloud fills the top, cut by the edge); small date labels | good swarm-to-cloud language; type pop at 0:06.63 |
| 0:17-0:37 city, people's text, cube and band | none major | B1, B2 and B9 here; the cube and band read well otherwise |
| 0:38-0:43 dive into the windows | mostly empty frame (grey wall at 0:40-0:43); no character | "every token of it goes to work" has no visual |
| 0:43-0:60 shop windows (search, voice, document, grid, translation) | repeated icons (0:51-0:54 wall of tiny identical waveforms and bars); a stop-hold-pan rhythm; window contents blurred | the grid row is cut by the top edge at 0:51 |
| 1:00-1:07 electron and token stream captions | busy outline city behind the captions; rain crosses the captions (B3) | background competes |
| 1:07-1:22 wide shot: plant, line, cloud, city | mostly empty frame (the top 40% is haze); the subject (plant) unreadable and cut at the edge; the city is out-of-focus mush, not buildings; near-static for about 8 s | Hadi's notes 1 and 3 open here |
| 1:22.6 | unconnected cut | B4 |
| 1:23-1:27 year rewind | outline-icon trees repeated | acceptable |
| 1:27-1:56 paper on the desk | the French blank waits about 11 s (1:32-1:43); 12 dotted lines at 1:49-1:56 with no stated meaning (they were "two stacks of six layers" before the label was removed), static rows over the lamp and window | the best section in the film: the attention arcs are clean and the "T" match works |
| 1:56-2:10 out of the window, thread along the wire | B5 jump; mostly empty grey frame at 1:57; streams cross (B6); busy wireframe city | |
| 2:10-2:24 lit city, cloud, closing question | pop (B7); duplicate question card "Next: How would you turn a word into numbers?" under the spoken question | the end has no numbers (note 13 holds) |

## Hadi's Dec 21 notes: reconciliation

| # | Note | State | Evidence |
|---|---|---|---|
| 1 | City reads as buildings | partly resolved | 0:18-0:40 yes (ev/B9_024.0 shows a skyline). 1:08-1:22 no: blurred mass (ev/B8_076.0). 1:58-2:12 reads as buildings, but as a busy line-drawn outline city rather than soft plates |
| 2 | Swarm motion, worst early | resolved | 0:00-0:17 the cloud forms and breathes; no spray. Two small pops (0:06.63, 0:13.13) |
| 3 | Electricity: one flow, plant to posts to buildings to instruments, same picture each time | open | three different pictures: sparkles along the shop windows (1:02), a dashed line from an unreadable plant cut at the edge (1:10-1:22), a white wire along the avenue (1:58-2:10). No readable pylons. ev/B8_076.0 |
| 4 | A literal cloud; words rise in, tokens rain into buildings | partly resolved | words rise (0:21-0:25), but into a second small cloud and through the big one (B9). Rain at 1:05-1:22 is present. The builder's claimed rain at 0:40-0:44 is absent (ev/C_040.5). At 1:04-1:05 the rain falls from off-frame |
| 5 | Transitions; no listed prose | partly resolved | the transitions named in the flagged doc are in the script. 0:43-0:58 is still five short declaratives in a row, two of them near-duplicates ("A voice becomes text" / "Millions of hours of speech become text"; "A search comes back as a written answer" / "Billions of searches are answered in written words") |
| 6 | Not rushed or choppy | mostly resolved | no rushed moves found; jolts of 0.2-0.3 s at 0:06.8 and 1:34.7 |
| 7 | No side notes | resolved, with one exception | the old notes are gone. The 2:21-2:24 "Next: …" card repeats the spoken question as an add-on card |
| 8 | No move-stop-move | open (camera) | the builder's own report lists 8 near-zero camera rests. Act 2 pans, holds, pans window by window (measured above) |
| 9 | No still over 2-3 s; pauses ≤ 0.8 s | resolved | pauses max 0.80 s; no full still over 2 s; the 8 s static wide at 1:13-1:20 is a craft issue |
| 10 | No cuts | open | hard cut 1:22.57 (B4); jump through geometry 1:56.70 (B5) |
| 11 | Streams: meaningful source and destination, no crossing | open | B3, B6; rain starts from off-frame at 1:04-1:05; the 1:49-1:56 dotted rows have no readable source or destination |
| 12 | Boat removed | resolved | absent from script v7, picture and sound |
| 13 | End question gives no numbers | resolved | 2:16-2:24 (ev/C_142.5) |
| 14 | Background never competes | open in places | 1:04-1:07 busy outline city behind the captions and rain; 2:00-2:08 wireframe city as busy as the threads |

## The builder's flagged-parts claims, row by row

| Row | Claim | Evidence in render? |
|---|---|---|
| 1 City | done | partly: yes at 0:00-0:58; no at 1:08-1:22; the "painted city … soft cream edge" at 1:49-2:12 is a line-drawn outline city |
| 2 Swarm | done | yes |
| 3 Electricity: substation, four pylons, pole to pole, drop to each machine | done | no: the pylons and plant are not readable, and the plant is cut at the left edge (1:10-1:22) |
| 4 Words rise 0:20-0:25; rain 0:40-0:44 and 1:03-1:22 | done | 0:20-0:25 yes (but B9); 0:40-0:44 NO rain; 1:03-1:22 yes, starting off-frame |
| 5 Transitions | done | present; middle still listed |
| 6 No rest mid-move | done | contradicted by their own stop-start report (8 rests) |
| 7 Notes removed | done | yes |
| 8 0 stop-start failures | done | 0 only because rests were re-labelled "allowed" |
| 9 Stillness 0, pauses ≤ 0.8 | done | yes |
| 10 No cuts; seams no jump | done | FALSE: cut at 1:22.57, jump at 1:56.70, band jump at the 36.0 seam |
| 11 Rain one stream per building, none crossing; thread arches over the wire (1:50) | done | FALSE: the thread crosses the wire (1:59-2:05); rain crosses the captions |
| 12 Boat removed | done | yes |
| 13 Player | see update | not testable here |
| 14 Rebuilt from plan | done | n/a |
| Fix: 1:03-1:07 camera no longer inside a block | | yes, no clipping at 1:03-1:07; but a clip occurs at 1:56.70 instead |
| Fix: 1:07-1:22 plant stacks and whole cloud in title-safe | | cloud yes; the plant body runs to x = 0 and is unreadable |
| Fix: 1:40-1:47 French filled on "attention" | | yes, filled about 1:42.5. The blank still waits about 11 s (1:32-1:43), and the narration never mentions translation results, so the payoff is unexplained |
| Fix: 0:23-0:25 caption not touched by rising lines | | yes for the caption; the lines now run into the month cloud instead (B9) |
| Fix: 0:29.9-0:32.2 slow orbit through the hold | | yes |

## Stream list

| Time | Stream | Source to destination | Crossing or convergence |
|---|---|---|---|
| 0:21-0:25 | lines of writing | windows, rising to the small people's cloud | pass through the big month cloud (B9) |
| 0:36-0:37 | lines of writing | rise back through the band | cross the band (B1) |
| 1:01-1:03 | electron sparkles | street, then along the shop windows | through the window images (acceptable) |
| 1:04-1:07 | token rain (5 thick streams to one roof, plus about 12 single streams) | off-frame, then cloud, to the roofs | cross the captions (B3); the 5-into-1 bundle echoes Hadi's "4 streams to one place" pattern |
| 1:01-1:07 | electric wire | bottom-left to the token building | none |
| 1:08-1:22 | dashed current line | unreadable plant (edge-cut) to the token building | meets the rain at the building (intended) |
| 1:08-1:22 | rain | cloud to roofs | none |
| 1:49-1:56 | 12 dotted rows (2 columns x 6) | from the page edge into the room | no source or destination meaning; first dots touch "there" at 1:53 (ev/C_113.0) |
| 1:59-2:05 | orange thread(s) | window to along the wire, to the lit district | cross the wire, braid and converge (B6) |
| 1:58-2:10 | white wire | avenue | crossed by the orange thread |

## Craft scores (0-5)

| Category | Score | Weakest shot |
|---|---|---|
| Direction | 2 | 0:38-0:43 (line unpaid, empty frame); 1:10-1:22 (subject unreadable) |
| Motion craft | 3 | act 2 window-by-window pan-hold rhythm; pops at 0:36.07 and 2:14.0 |
| Visual assets and depth | 3 | 1:10-1:22 out-of-focus city mass; blurred window contents at 0:41-0:60 |
| Legibility | 3 | B1, B3, B9; ~45 px labels; French line under 63 px |
| Transitions | 2 | hard cut at 1:22.57; jump at 1:56.70 |
| Audio | 4 | the music hard-stops to digital zero at 1:21.75 instead of decaying; the "Next:" card duplicates the voice |

Direction and transitions score 2, and a score of 2 or below blocks on its own.

## Calibrated score

42/100. Calibration: Hadi gave rounds 15-18 scores of 30, about 40 and about 44. What improved: the token cloud opening, the cube and band comparison, the paper scene with clean attention arcs and the T match, and the narration (pauses, no boat, no numbers in the end question). What Hadi will catch at once: the cut at 1:22, the jumps at 0:36 and 1:56, the plant he asked for being an unreadable smudge at the edge of the frame, streams crossing captions and each other (the exact faults he named on Dec 21), and an act 2 that steps from window to window. This is not a clear step up from round 18. The film is cleaner in sound and script, but it repeats the faults he called objective.

## Verdict

**Don't deliver.** Blockers: B1 0:36.0-0:37.3, B2 0:36.07, B3 1:04-1:07, B4 1:22.57, B5 1:56.70, B6 1:59-2:05, B7 2:14.00, B8 1:10-1:22, B9 0:23-0:24.5. Hadi's notes 3, 10 and 11 are open, and notes 1 and 4 are only partly resolved.
