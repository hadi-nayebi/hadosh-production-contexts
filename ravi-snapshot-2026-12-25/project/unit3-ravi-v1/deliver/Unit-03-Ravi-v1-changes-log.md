# Unit 3 · Ravi v1 — changes log

Frames are ORIGINAL Unit 3 local frames (Cut 13/15/16), with the v1 frame and v1 time after the pause edits. Edit and verify seconds are measured by apply_u3v1.py for each step;
render seconds are the changed-range render that carried the change (one Blender at a time, 2 threads; a segment carrying several changes is listed against each).
The final picture is a full re-render of Unit 3 with the current workshop set (the permanent LANGUAGE MODELS sign): 961.9 s total.

| Step | What | Original F | v1 F (time) | Edit s | Render s | Verify s | Checks |
|---|---|---|---|---|---|---|---|
| C1-Label galleon | "LABEL GALLEON" tag flies out of the dictionary, grows from a dot, lands F219 on "galleon." | 203-238 | 203-238 (0:07.27) | 17.18 | 28.1 (r02) | 0.09 | 15/15 pass |
| C1-Label yacht | "LABEL YACHT" tag flies out of the dictionary, grows from a dot, lands F693 on "yacht?" | 677-712 | 668-703 (0:22.77) | 5.16 | 26.0 (r04) | 0.08 | 15/15 pass |
| C1-Label runabout | "LABEL RUNABOUT" tag flies out of the dictionary, grows from a dot, lands F911 on "runabout?" | 895-930 | 874-909 (0:29.63) | 6.23 | 27.4 (r05) | 0.11 | 15/15 pass |
| C1-canoe | "CANOE" tag flies out of the dictionary, grows from a dot, lands F1717 on "canoe" | 1701-1736 | 1681-1716 (0:56.53) | 5.04 | 33.1 (r07) | 0.11 | 15/15 pass |
| C1-kayak | "KAYAK" tag flies out of the dictionary, grows from a dot, lands F1737 on "kayak." | 1721-1756 | 1701-1736 (0:57.20) | 4.80 | 33.1 (r07) | 0.11 | 15/15 pass |
| C1-coracle | "CORACLE" tag flies out of the dictionary, grows from a dot, lands F2539 (unchanged landing, arrow tip) | 2523-2558 | 2503-2538 (1:23.93) | 4.80 | 28.5 (r08) | 0.09 | 15/15 pass |
| C1-longship | "LONGSHIP" tag flies out of the dictionary, grows from a dot, lands F2549 (unchanged landing, arrow tip) | 2533-2568 | 2513-2548 (1:24.27) | 4.34 | 28.5 (r08) | 0.09 | 15/15 pass |
| C1-trireme | "TRIREME" tag flies out of the dictionary, grows from a dot, lands F2559 (unchanged landing, arrow tip) | 2543-2578 | 2523-2558 (1:24.60) | 4.17 | 28.5 (r08) | 0.10 | 15/15 pass |
| C1-carrack | "CARRACK" tag flies out of the dictionary, grows from a dot, lands F2569 (unchanged landing, arrow tip) | 2553-2588 | 2533-2568 (1:24.93) | 4.39 | 28.5 (r08) | 0.10 | 15/15 pass |
| C1-hovercraft | "HOVERCRAFT" tag flies out of the dictionary, grows from a dot, lands F2579 (unchanged landing, arrow tip) | 2563-2598 | 2543-2578 (1:25.27) | 4.38 | 28.5 (r08) | 0.09 | 15/15 pass |
| C1-houseboat | "HOUSEBOAT" tag flies out of the dictionary, grows from a dot, lands F2589 (unchanged landing, arrow tip) | 2573-2608 | 2553-2588 (1:25.60) | 4.20 | 28.5 (r08) | 0.09 | 15/15 pass |
| C1-speedboat | "SPEEDBOAT" tag flies out of the dictionary, grows from a dot, lands F2599 (unchanged landing, arrow tip) | 2583-2618 | 2563-2598 (1:25.93) | 4.21 | 28.5 (r08) | 0.09 | 15/15 pass |
| C2-X1 | Exit by kit 14-frame shrink (was 72-92, 20 f): B017 / Era ticket, B020 / Other words, B020 / Keep size, B020 / Era bookmark | 72-92 | 72-92 (0:02.37) | 0.07 | 99.2 (r01) | 0.10 | 5/5 pass |
| C2-X2a | Exit by kit 14-frame shrink (was 73-90, 17 f): Ordinal / canoe plaque | 73-90 | 73-90 (0:02.40) | 0.01 | 99.2 (r01) | 0.09 | 2/2 pass |
| C2-X2b | Exit by kit 14-frame shrink (was 76-93, 17 f): Ordinal / yacht plaque | 76-93 | 76-93 (0:02.50) | 0.01 | 99.2 (r01) | 0.09 | 2/2 pass |
| C2-X2c | Exit by kit 14-frame shrink (was 79-96, 17 f): Ordinal / galleon plaque | 79-96 | 79-96 (0:02.60) | 0.01 | 99.2 (r01) | 0.09 | 2/2 pass |
| C2-X3 | Exit by kit 14-frame shrink (was 177-193, 16 f): B021 / Galleon pair | 177-193 | 177-193 (0:05.87) | 0.01 | 28.1 (r02) | 0.09 | 2/2 pass |
| C2-X4a | Exit by kit 14-frame shrink (was 200-220, 20 f): B021 / Shelf canoe.001 | 200-220 | 200-220 (0:06.63) | 0.01 | 28.1 (r02) | 0.09 | 2/2 pass |
| C2-X4b | Exit by kit 14-frame shrink (was 206-226, 20 f): B021 / Shelf yacht.001 | 206-226 | 206-226 (0:06.83) | 0.01 | 28.1 (r02) | 0.09 | 2/2 pass |
| C2-X5 | Exit by kit 14-frame shrink (was 584-608, 24 f): B017 / Era ticket.001 | 584-608 | 575-599 (0:19.13) | 0.01 | 25.3 (r03) | 0.09 | 2/2 pass |
| C2-X6a | Exit by kit 14-frame shrink (was 2462-2485, 23 f): B022 / Boat galleon.002, B022 / Boat yacht.002 | 2462-2485 | 2442-2465 (1:21.37) | 0.03 | 28.5 (r08) | 0.09 | 3/3 pass |
| C2-X6b | Exit by kit 14-frame shrink (was 2462-2485, 23 f): B022 / Boat runabout | 2462-2485 | 2442-2465 (1:21.37) | 0.01 | 28.5 (r08) | 0.09 | 2/2 pass |
| C2-X6c | Exit by kit 14-frame shrink (was 2480-2503, 23 f): B028 / Boat canoe, B028 / Boat kayak | 2480-2503 | 2460-2483 (1:21.97) | 0.03 | 28.5 (r08) | 0.09 | 3/3 pass |
| C2-X7 | Exit by kit 14-frame shrink (was 3671-3690, 19 f): B034 / houseboat, B034 / speedboat | 3671-3690 | 3627-3646 (2:00.87) | 0.03 | 14.4 (r09) | 0.09 | 3/3 pass |
| C3 | Accent rings land at 100 % without overshoot (pulse to 1.21 afterwards kept) |  |  | 0.00 | 31.1 (r06) | 0.09 | 6/6 pass |
| C4 | Size drops land on "size" (F2454), history drops and EARLIER pulse peak on "history." (F2475) |  |  | 0.00 | 28.5 (r08) | 0.09 | 5/5 pass |

## C5 pauses (picture: still frames dropped or held; voice: whole takes moved; music untouched)

| After original F | Change | v1 F | Pause before -> after |
|---|---|---|---|
| 420 | -9 frames | 420 | "...move it to show its history?" -> "Let's use the space above...": 1.91 s -> 1.61 s |
| 855 | -12 frames | 846 | "...the galleon. Where would it go?" -> "And where would you put a runabout?": 2.01 s -> 1.61 s |
| 1098 | +11 frames | 1077 | "...over toward the smaller boats." -> "On the line, we could...": 0.44 s -> 0.81 s |
| 1648 | -10 frames | 1638 | "...better than a single value." -> "Think about a canoe...": 1.84 s -> 1.51 s |
| 3235 | -8 frames | 3215 | "...point in similar directions?" -> "Look at houseboat and speedboat.": 1.87 s -> 1.60 s |
| 3480 | -16 frames | 3452 | "...would you expect to move faster?" -> "They're similar in size...": 2.12 s -> 1.59 s |
| 4070 | -17 frames | 4026 | "...Can you find it?" -> "You guessed it again.": 2.17 s -> 1.60 s |

Net -61 frames: Unit 3 is now 4084 frames (2:16.13) instead of 4145. Everything after Unit 3 moves 61 frames (2.03 s) earlier.
