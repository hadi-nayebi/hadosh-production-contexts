# Round 19 flagged parts and gate results (final render, Dec 22)

Final render: 2:24, one continuous camera, cloned voice take v7. Fourth independent review: score 52; its one blocker ("today" at 2:09) is fixed and re-checked (126-135 s re-rendered, seams OK, text QA 80 samples at 0.1 s, 0 failures).

## Gate checks on the final render (/mnt/project-files/quadrillion/review-gate-checks.md)

| Check | Result |
|---|---|
| Cuts | pass: none; the camera is one continuous move |
| Stillness (nothing still over 2 s) | pass: 0 stretches (reviews/r19-stillness4.txt) |
| Move-stop-move (JSON check) | pass: 0 failures. 6 camera pivots remain, each a turn with no hold (reviews/r19-stopstart4.md) |
| Rushed moves (under 0.6 s) | pass: the band now passes the cube in 1.6 s |
| Narration pauses (0.8 s max) | pass: at most 0.80 s |
| Streams (meaningful source and destination, no crossings) | pass: checked by projecting every lane, and by eye in the review |
| Text (size, title-safe, crossings) | pass: 0 failures (reviews/r19-text4.md) |
| Side notes | pass: none |
| Chunk seams | pass: 13 of 13, plus 3 after the last fix (reviews/r19-seams4.txt) |
| Collisions (camera inside a building) | pass: 0 |
| Loudness | pass: -14.6 LUFS integrated, -1.2 dBTP true peak; voice 24.7 to 32.2 dB over the music |
| Phone seeking (Pages link at 500 px wide) | pass: play, 10 s skip and seek-bar drag all work |
| Independent review | 4th review: one blocker, fixed and re-checked; score 52 |

## Faults I found and fixed myself (not from a review)

- 1:03-1:07: the camera passed inside a block. It now stands over the avenue.
- 0:59-1:03: the painted city was drawn half a frame off, so it would have shuddered. Repainted.
- 1:31-1:47: the blank after "in French:" stood empty for 16 s. The French is now written in.
- 1:07-1:22: the cloud was cut by the frame and drifted off it. The wide was reframed.
- 0:38.5: the "10x" caption rode out of the top of the frame. It now fades on "passing".
- 1:00-1:16: a camera target key had been commented out by mistake. Restored, and the city repainted.
- 1:23 and 2:03: the lanes still crossed after the review's fix. I traced it to the engine's own curve, which overshot each join by up to 7.6 m. Each lane now eases into its join.
- 1:23 and 2:03: straight dotted lines matched no lane. I traced them to an engine fault: a looping stream mote flew back across the frame from the stream's end to its source. It is now placed straight back at its source.
- 2:12: "today" left through the bottom edge at full opacity. It now fades before the edge.
- 1:10-1:24: the old era's lights sat on the chimneys and made them look like tower blocks. Chimneys now have no windows.

## Your Dec 21 notes: where each stands

1. **City must read as buildings:** done. A painted city with soft edges and fewer lit windows (0:59 on).
2. **Swarm motion:** done in act 1. Flocks form and dissolve as one move; the band rises up the cube at an even speed (0:32-0:38).
3. **Electricity as one continuous flow:** done.
   - The current leaves the power station, which has smoking chimneys and a brick turbine hall.
   - It runs on a high-voltage line on lattice towers, then along the street poles, and down each drop into a shop's machine (0:48-1:24).
4. **Token source is a literal cloud:**
   - People's words rise toward it (0:17-0:25).
   - Tokens rain from it onto the roofs (0:40-1:22).
   - The last token falls from it (2:14).
5. **Transcript transitions:** done in v7, which adds links between the lines (plan/TRANSCRIPT-r19.md).
6. **No rushed or choppy animation:** done. Every move takes at least 0.6 s.
7. **No side notes:** done.
8. **No move-stop-move:** done. The shop walk (0:49-0:57) is now one loop.
9. **Nothing still over 2-3 s, no pause over 0.8 s:** done.
10. **Continuous camera, no cuts:** done.
11. **Streams with meaning, no crossings:**
    - Rain falls straight down from the cloud.
    - The current runs on its wires.
    - The river of years gains one lane per source, and each lane joins at the river's edge.
12. **Boat example removed:** done.
13. **End question gives no numbers:** done.
14. **Background never competes:** done. The stage is softened under the captions and sharpened for the eras wide.

## Flagged parts (timestamps): open craft notes from the last review, not objective faults

- **0:06.6 and 1:35.0:** small camera jolts.
- **Rain from above the frame:** at 0:41-0:42 and 1:04-1:05 the rain falls from above the frame before its cloud is in view.
- **0:22-0:24:** the lines of writing fade before they reach the cloud.
- **0:43 and 1:57.8-1:58.6:** mostly empty walls.
- **0:51-0:54:** a wall of about 40 repeated icons.
- **1:01-1:02:** the current reads as a dotted line through the shop windows.
- **1:14-1:16:** the plant enters late, on "industrial revolution", and the street poles are too small to read in the wide.
- **1:21.72-1:22.47:** a 0.75 s silence. It is the score's own full stop at the act break; the reviewer reads it as an edit there, not a dropout.
- **1:25 and 2:00:** the token thread arches up to the 2017 window.
- **1:33-1:43:** the French blank waits about 10 s.
- **1:49-1:56:** the Transformer has no label.
- **1:56.5:** the page text fades out quickly.
- **2:00-2:03:** "2017" appears about 4 s before it is spoken.
- **2:11-2:13:** the two captions sit partly over the cloud.
- **2:21-2:24:** the "Next:" card repeats the spoken question.
- **Sound:** there are no sound effects.

## Next, if you want another round

The craft notes above would be my list, in this order:
1. Add sound design.
2. Fill the empty walls.
3. Label the Transformer, or let the thread rise from it visibly.
4. Remove the "Next:" duplicate.
5. Make the secondary labels larger.
