# Round 19: every part Hadi flagged on Dec 21, and where it stands in this render

Times are round 19 (film 2:24). "Done" means the evidence is visible in this render; "open" means it is not.

| # | Hadi's note (Dec 21) | Where it was (round 16/18) | Where it is now (round 19) | State |
|---|---|---|---|---|
| 1 | City must read as buildings with soft edges, not a sea of windows | the whole city, worst 1:00-1:25 | 0:00-0:58: dark buildings with lit rooms, rooftops against the haze (0:40). 0:59-1:30 and 1:49-2:12: the painted city, every building with a soft cream edge on its roofline and corners, about 30% of rooms lit (1:03, 1:08) | done |
| 2 | Swarm motion poor, worst early | 0:00-0:40 (spray, smear, blob) | the swarm is now a cloud of tokens (0:00-0:40): it forms, breathes and lights from inside; nothing sprays or flocks. People's writing rises in one straight column into its own small cloud (0:20-0:25) | done |
| 3 | Electricity: one continuous flow, plant to grid posts to buildings to instruments | 1:03-1:15 (a trunk with branches) | one line from the plant's substation over four pylons, then pole to pole along the avenue and in by a drop to each shop's machine (1:01-1:05 at the shops, 1:07-1:22 the whole line from plant to city) | done |
| 4 | Token source is a literal cloud in the sky; words rise into it, tokens come down | (not in round 16) | words rise from the windows into the cloud (0:20-0:25); tokens fall from it as rain onto the roofs (0:40-0:44 and 1:03-1:22) | done |
| 5 | Transcript middle and third quarter: transitions, not listed prose | 0:59, 1:08, 1:37, 1:58 | "One stream does all of this." (0:57), "And so humanity..." (1:05), "And learning to predict..." (1:33), "The Transformer was born, the T in ChatGPT: ..." (1:46); his words kept in order, 390 words (+13%) | done |
| 6 | Animations rushed and choppy | camera moves of 1.2 s, stepped growth | every camera key passed through at matched speed (no rest mid-move); worst camera speed 0.97 of its depth a second; the 10x band rises in one move (0:32-0:36) | done |
| 7 | No side notes | the "hamburger" tokenizer note, "(an estimate)", "two stacks of six layers" | all removed | done |
| 8 | No move-stop-move | 300x and 3x growth in about 4 stops | stop-start check on every camera key, plate and swarm phase: 0 failures (reviews/r19-stopstart.md) | done |
| 9 | Nothing still over about 2-3 s; no unnatural pauses | 5 s still frames; pauses over 1 s | stillness check on the render: 0 stretches over 2.0 s (reviews/r19-stillness.txt); narration gaps all 0.80 s or less (reviews/r19-pauses.md) | done |
| 10 | Continuous camera, no cuts | cuts at 0:45, 1:06, 1:24, 2:11, 2:24 | no cuts: every scene change is a camera move (decisions.md lists each cut and its replacing move); seams between render parts show no jump (reviews/r19-seams.txt) | done |
| 11 | Streams: no "4 to one place + 1 random crossing"; every stream has a source and destination | 0:52-0:58 and 1:03-1:15 | rain falls straight down from the cloud onto roofs, one stream per building, none crossing (0:40-0:44, 1:03-1:22); current runs only on wires; the river's lanes never cross (1:50-2:05); the one thread that meets the wire arches over it (1:50) | done |
| 12 | Boat example: improve or remove | 1:58-2:06 | removed from picture and sound | done |
| 13 | Player must seek on Android | Pages player | touch seek bar, 10 s skips and time display (round 18 player fix); retest at phone size with this round's link | see the update |
| 14 | Plateau rule: rebuild from a plan | rounds 13-18 patched | rebuilt from plan/CHOREOGRAPHY-r19.md | done |

## Faults I found and fixed myself after the first full render
- 1:03-1:07: the camera passed inside a block: moved over the avenue; collision check 0 hits (reviews/r19-collision.txt).
- 0:59-1:03: painted city drawn half a frame off, which would have shuddered against the foreground: repainted on exact frames.
- 1:07-1:22: the cloud sat in the corner and was cut off at 1:11: reframed so the plant and the whole cloud stay in frame.
- 1:31-1:47: the blank after "in French:" stood empty 16 s: the French is written in on "attention" (the Transformer paper's first result was English-to-French translation).
- 0:23-0:25: rising lines of writing ran into the people's-text caption: caption and column separated; caption inside title-safe (text check 0 failures).
- 0:29.9-0:32.2: the cube hold showed no visible change for 2.4 s (stillness check): the camera now orbits the two volumes slowly through the hold.
