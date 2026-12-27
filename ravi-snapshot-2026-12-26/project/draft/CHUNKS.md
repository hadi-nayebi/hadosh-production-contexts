# Draft-render chunks, Units 2-6 (CHUNK-MAP-2 parity redo, H145)

Generated 2026-12-25T21:30:21+00:00. Data: [CHUNKS.json](CHUNKS.json). Script: [chunkmap-work/build_chunks.py](chunkmap-work/build_chunks.py).

**Rule for every boundary:** whole locked beats only, grouped by idea; the cut sits in the silence before the first beat of the chunk, on a frame where the picture is still for 4 frames on each side, so no flight, fade, camera move or word crosses a chunk edge. Where a camera move or shot transition fills the whole silent gap, the cut is the first frame of that move (checked by hand, marked below).

**Frame basis:** Unit 2 = GEN frames from the evaluated GEN dump (final). Units 3-6 = frames of the latest delivered render (named per unit). Their GEN rebuilds will move frames, so the same rule re-snaps each boundary on the GEN dump before that unit's first draft; the beat groups stay.

## Unit 2 — 91.6 s, 4 chunks
Source: GEN evaluated dump unit2-build/dump/gen.* (blend c39583173a97…) + Unit 2 GEN audio (identical to shipped mix) + Words.csv

| Chunk | Frames | Length | Beats | Words at start | Idea |
|---|---|---|---|---|---|
| U2-C1 | 1–598 | 19.93 s | B009, B010, B011, B012 | “One number for every word. Say canoe is…” | Numbers as name tags, then the question: what can numbers alone tell us? |
| U2-C2 | 599–1448 | 28.33 s | B013, B014, B015 | “Look at four and eight. Eight is twice…” | Arithmetic lives in the numbers, not the words (four/eight, trading labels, "twice" belongs to the numbers) |
| U2-C3 | 1449–2164 | 23.87 s | B016, B017, B018 | “Maybe we could choose the numbers more carefully.…” | Choose numbers by one property: order by size, the galleon's era, moving it left/right |
| U2-C4 | 2165–2748 | 19.47 s | B019, B020, B021 | “So one number can identify a word. And…” | Summary and the map-of-meaning question; "You guessed it right" runs into Unit 3 |

Boundary reasons:
- U2-C1 starts 1: unit start
- U2-C2 starts 599: idea break before B013: picture still 8 f around the cut, voice silent; cut 7 f before "Look"
- U2-C3 starts 1449: idea break before B016: picture still 8 f around the cut, voice silent; cut 4 f before "Maybe"
- U2-C4 starts 2165: idea break before B019: picture still 8 f around the cut, voice silent; cut 7 f before "So"

## Unit 3 — 136.13 s, 6 chunks
Source: Unit-03-Ravi-v6.mp4 (4,084 f, the rebuild reference; v6 frames, NOT the inventory's pre-retime frames)

| Chunk | Frames | Length | Beats | Words at start | Idea |
|---|---|---|---|---|---|
| U3-C1 | 1–842 | 28.07 s | B021, B022, B023, B024 | “You can add one more number to every…” | Build the plane: a second number, galleon placed by era, era above/below the line, the modern yacht |
| U3-C2 | 843–1302 | 15.33 s | B025, B026 | “And where would you put a runabout? It's…” | Runabout placed; line vs plane comparison |
| U3-C3 | 1303–2188 | 29.53 s | B027, B028, B029 | “Now draw an arrow from the center to…” | Arrows from the centre: two numbers point in a direction; canoe/kayak question and answer, yacht |
| U3-C4 | 2189–2948 | 25.33 s | B030, B031, B032 | “With one number, we could only say bigger…” | Direction says more than bigger/smaller; more vessel words; canoe/kayak clue |
| U3-C5 | 2949–3461 | 17.1 s | B033, B034 | “Let's keep that picture for later. Now, back…” | Keep the picture (photo print + shutter), back to the tray, houseboat and speedboat |
| U3-C6 | 3462–4084 | 20.77 s | B035, B035.1, B036 | “They're similar in size and history, but the…” | Speedboat is faster: speed needs its own perpendicular direction; "You guessed it again" |

Boundary reasons:
- U3-C1 starts 1: unit start
- U3-C2 starts 843: idea break before B025: picture still 8 f around the cut, voice silent; cut 2 f before "And"
- U3-C3 starts 1303 (re-snapped Dec 26 on v6 dump, live table draft/u3/chunks.json; plan cut was 1301): FLAG: no fully still frame in the silent gap before B027 (continuous motion, e.g. a camera drift or shot transition); cut at the quietest silent frame (motion 0.01 levels/frame, 37 f before the voice). Re-snap on the GEN dump; if a camera move is crossing, move the cut to that move's first frame
- U3-C4 starts 2189: idea break before B030: picture still 8 f around the cut, voice silent; cut 2 f before "With"
- U3-C5 starts 2949: idea break before B033: picture still 8 f around the cut, voice silent; cut 16 f before "Let's"
- U3-C6 starts 3462 (re-snapped Dec 26 on v6 dump, live table draft/u3/chunks.json; plan cut was 3471): idea break before B035: picture still 8 f around the cut, voice silent; cut 9 f before "They're"

## Unit 4 — 65.4 s, 3 chunks
Source: Unit-04-Ravi-v5.mp4 (1,962 f, latest delivered/watched)

| Chunk | Frames | Length | Beats | Words at start | Idea |
|---|---|---|---|---|---|
| U4-C1 | 1–680 | 22.67 s | B036, B037, B038, B039 | “We need a third number, pointing straight up…” | Third number straight up: reference-speed grid, speedboat rises, map with speed |
| U4-C2 | 681–1298 | 20.6 s | B040, B041, B042, B043, B044 | “Let's keep a picture of this pattern, too.…” | Keep the picture; which arrows still match: houseboat and cutter; where does purpose show? |
| U4-C3 | 1299–1962 | 22.13 s | B045, B046, B047, B048 | “Move it this way, and its size changes.…” | Every direction used: a fourth number has no room; step inside the computer |

Boundary reasons:
- U4-C1 starts 1: unit start
- U4-C2 starts 681: idea break before B040: picture still 8 f around the cut, voice silent; cut 13 f before "Let's"
- U4-C3 starts 1299: idea break before B045: picture still 8 f around the cut, voice silent; cut 28 f before "Move"

## Unit 5 — 107.87 s, 6 chunks
Source: Unit-05-Ravi-v7-Ab.mp4 (3,236 f, line A version carried in the Dec 24 joined film)

| Chunk | Frames | Length | Beats | Words at start | Idea |
|---|---|---|---|---|---|
| U5-C1 | 1–530 | 17.67 s | B049, B050 | “Remember this photograph? We gave each boat word…” | Recap: the photograph, two numbers, then speed's own axis |
| U5-C2 | 531–1066 | 17.87 s | B051, B052 | “Here, each boat sits at the tip of…” | Boats at their arrow tips; what they share needs one more direction |
| U5-C3 | 1067–1538 | 15.73 s | B052.1, B053 | “Look closer. Keep the tips where they are,…” | Look closer: arrows do not start here; from the side they run together |
| U5-C4 | 1539–2128 | 19.67 s | B053.1 | “There are two ways to draw these arrows.…” | Two ways to draw the arrows (straight from the distant origin vs bent): the key bent-space passage |
| U5-C5 | 2129–2956 | 27.6 s | B054, B055 | “On the tray, those tips looked far apart,…” | Tips far apart on the tray vs together here; the middle arrow is their average (concept space) |
| U5-C6 | 2957–3236 | 9.33 s | B056 | “Now look back down that arrow, toward the…” | Look back down that arrow toward the local origin as the shafts line up (closing move) |

Boundary reasons:
- U5-C1 starts 1: unit start
- U5-C2 starts 531: checked by hand: last still, silent frame before the shot transition into B051 (frames 532-556 change the whole picture; 521-531 still; the last B050 word ends at 529 on the voice trace, 530-531 silent); odd start (draft parity) one frame before the transition, so the whole transition opens the new chunk instead of being split (533 would split it)
- U5-C3 starts 1067: checked by hand: first frame of the eased camera push (moves 1068-1190, bell-shaped speed, peak ~1121); "Look closer" starts ~1070 on that push and the next sentence at 1178, so B052.1 really starts ~1070 (the auto onset 1178 picked the longer gap); cut at 1067: still since 1043 and silent
- U5-C4 starts 1539: idea break before B053.1: picture still 8 f around the cut, voice silent; cut 1 f before "There"
- U5-C5 starts 2129: idea break before B054: picture still 8 f around the cut, voice silent; cut 3 f before "On"
- U5-C6 starts 2957: FLAG: no fully still frame in the silent gap before B056 (continuous motion, e.g. a camera drift or shot transition); cut at the quietest silent frame (motion 0.01 levels/frame, 30 f before the voice). Re-snap on the GEN dump; if a camera move is crossing, move the cut to that move's first frame; under 15 s: the closing look-back move is its own action; joined to B054-B055 it makes ~37 s

## Unit 6 — 78.2 s, 4 chunks
Source: Unit-06-Ravi-v5b.mp4 (2,346 f, latest delivered/watched; Unit 7 starts from its frame 2346)

| Chunk | Frames | Length | Beats | Words at start | Idea |
|---|---|---|---|---|---|
| U6-C1 | 1–674 | 22.47 s | B057, B058, B059, B059.1 | “Our workshop map had a limit. The houseboat…” | The workshop map's limit (home vs patrol), why three properties, choose a different three |
| U6-C2 | 675–1322 | 21.6 s | B060, B061 | “Try price, how much a boat can carry,…” | Price, carrying capacity, time on board; what boats are for |
| U6-C3 | 1323–1870 | 18.27 s | B062, B063 | “Look at the houseboat. That little step from…” | The houseboat's little step from boatness; a copy carried back to the common origin |
| U6-C4 | 1871–2346 | 15.87 s | B064, B065 | “That step points toward the idea of a…” | The step points to "house"; the house arrow resolves into a cluster (hands off to Unit 7) |

Boundary reasons:
- U6-C1 starts 1: unit start
- U6-C2 starts 675: idea break before B060: picture still 8 f around the cut, voice silent; cut 55 f before "Try"
- U6-C3 starts 1323: checked by hand: trough between two actions, no fully still frame exists here: small changes 1311-1322 (two humps, peaks 1314 and 1320, under/after the last words of B061) ease to 0.049 levels into 1323, then the camera push toward the houseboat rises from 1324 (~1.7 levels/frame by 1347); 1323 is the lowest-motion odd frame within 4 frames, silent, before "Look at the houseboat"; FLAG: re-snap on the GEN dump (evaluated scene gives exact rest frames)
- U6-C4 starts 1871: idea break before B064: picture still 8 f around the cut, voice silent; cut 10 f before "That"

## Caveats

- Units 3-6 beat onsets were found automatically (speech-band energy, locked cue order, Cut 16 timing as a guide); no transcription tool is installed on this machine, so beat-to-onset mapping is checked by trace, not by words. Unit 2's method, tested against its word list, found 10 of 13 beat onsets within 2 frames and 1 within 3; two (B012, B015) were 11-15 frames off, so every boundary was also checked on the motion trace.
- Unit 3 frames are v6 frames (4,084 frames), not the inventory's pre-retime frames.
- Unit 5 uses v7-Ab (line A). If Hadi picks B or C the B055 timing changes; the beat groups stay.
- Unit 2 B021 ("You guessed it right") runs across the Unit 2→3 join; it belongs to U2-C4 and the music stays one run per unit.
