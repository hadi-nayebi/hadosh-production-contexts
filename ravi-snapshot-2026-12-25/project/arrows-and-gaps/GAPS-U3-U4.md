# Missing-animation audit: Units 3 and 4 (research, read-only)

Dec 23, 2026, ~14:35–15:05 EST. Nothing was changed or rendered.

**Hadi's ask (14:26):** find each moment where the narration names an axis, label, boat, quantity, purpose or other on-screen thing but nothing moves or gets emphasis, so the picture goes quiet while the voice carries on. Propose only the additions that are needed. Unit 3 is "very good", so be strict.

## Sources and method
- Videos: `unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4` (4,084 f) and `unit4-ravi-v1/deliver/Unit-04-Ravi-v1.mp4` (1,928 f, the review-fix version).
- Word timings: `cut17-prep/rehearsal-a/Guide/Words.csv`. This is the Cut 17 rehearsal built from exactly these two delivered files, so local frames match the videos (the rehearsal passed its sync checks).
- Motion: every frame decoded at 320×180 grey and compared with the one before it. "Moving" means more than 0.03 % of pixels changed by more than 6 levels, or a mean change above 0.02 levels. That threshold is low enough to catch a small glow or bead.
- Each named thing was checked for any change within ±0.5 s of its word. Stills of 1.5 s or longer were listed. Every candidate was confirmed by looking at the frame itself.
- Film times assume the Cut 17 order: Unit 3 starts at film 2:16.8 (frame 4,105) and Unit 4 at film 4:33.0 (frame 8,189).
- Already open elsewhere, so not repeated as new items: Unit 4 TASTE-ITEMS 1–4 (the question pause inside a take, label size, the "…pattern, too." pause, the cutter leaving early) and Unit 3's still-open calls (deep honey, shimmer bead, optional halo).

## Result in one line
**Unit 3:** 0 necessary, 1 nice-to-have, 7 leave quiet. **Unit 4:** 3 necessary, 1 nice-to-have, 2 leave quiet. All three necessary items sit in the size/history/speed → "purpose" passage, which is exactly where Hadi pointed.

---

## Unit 4

### U4-G1 · NECESSARY: three axis names spoken over a 3.5 s still
- **When:** local **0:35.5–0:39.0** (film about 5:08.5–5:12.0). The still runs from frame 1067 to 1172.
- **Words:** "On our map, it comes close to the houseboat in **size,** (0:36.4) **history,** (0:36.9) **and speed.** (0:37.7) But…"
- **On screen now:** the 3D eleven-arrow star in the workshop, with the HOUSEBOAT and CUTTER tags and arrows highlighted and the cutter model on its leader. The approved amber glow on both arrows peaks on "close" (frame 1067, change C6). After that, nothing moves for 3.5 s while the three axis names are spoken. Measured change at each of the three words: 0.0000. Frame: [U4-G1](sandbox://workspace/projects/section-zero-blender/arrows-and-gaps/gap-frames/U4-G1-size-history-speed-f1100.png).
- **Proposed:** a 12-frame glow-up-and-back on each axis line, in turn, peaking on its word: the size axis on "size,", the history axis on "history," and the vertical speed axis on "speed.". This uses the same glow mechanism as C6 (the Bounce emission the fast renderer sees), in the axis colour. Under the new label standard (14:35) that colour is reserved for axes, so the viewer reads "these are the three axes". It also sets up the SIZE / HISTORY / SPEED underlines that land on their words eight seconds later (change C7), so both moments read the same way.
- **Alternative:** dashed drop-guides from both arrow tips to each axis, one axis per word. That is the dashed-guide style already used in Unit 3 (1:57) and Unit 4 (0:13). It explains "close" better but adds three lines to an already busy star. I recommend the axis glow.
- **Why it's necessary:** these are the three axis names, and they are the exact case Hadi described.
- **Cost:** about 70 frames, 1085–1155, with a static camera. Similar stretches (s08, 1060–1075) rendered at about 1.3 s per frame, so about 1.5–2 min of render. Edit is one script touching three axis materials. Unit length doesn't change.

### U4-G2 · NECESSARY: "home" and the first "purpose", nothing moves
- **When:** local **0:39.2–0:42.1** (film about 5:12.2–5:15.1). Frames 1184–1263 are static apart from one trace at 1213.
- **Words:** "But the houseboat was designed to be a **home.** (0:40.5) Where does that **purpose** (0:41.6) show up?" Then the 1.58 s question pause, then "Move it this way" at 0:44.0.
- **On screen now:** the houseboat model sits on its leader next to the HOUSEBOAT tag. It arrived on "houseboat" (frames 1172–1181), so on "home." and "purpose" it just sits there. Frame: [U4-G2](sandbox://workspace/projects/section-zero-blender/arrows-and-gaps/gap-frames/U4-G2-home-purpose-f1230.png).
- **Proposed:** on "home." (frame 1216) the houseboat model does a small lift and settles with the film's three shrinking bounces (contacts at +0/+9/+15/+19 frames, the same grammar Hadi approved). That ties the word "home" to the boat. The question pause after "show up?" stays still on purpose so the viewer can think.
- **Why it's necessary:** this is where "purpose" is introduced, the unit's key new idea and the passage Hadi singled out. Right now the picture says nothing about it.
- **Cost:** about 40 frames, 1210–1250, static camera, about 1 min of render. One object's location keys.

### U4-G3 · NECESSARY: "give purpose a direction of its own", 2.8 s still
- **When:** local **0:49.8–0:52.6** (film about 5:22.8–5:25.6). Frames 1495–1579.
- **Words:** "To give **purpose** (0:50.9) a **direction of its own,** (0:51.3) we'd need a **fourth number.** (0:53.1)"
- **On screen now:** the readout [ SIZE , HISTORY , SPEED ] sits under the houseboat and its small three-axis icon. Nothing moves until the "?" slot starts growing at frame 1580 and lands on "number." That part is good. On "purpose" and "a direction of its own", the measured change is 0.0003, so nothing. Frame: [U4-G3](sandbox://workspace/projects/section-zero-blender/arrows-and-gaps/gap-frames/U4-G3-purpose-direction-f1540.png).
- **Proposed:** on "purpose" (frame 1527), the same underline highlight used for SIZE / HISTORY / SPEED (change C7, colour and width unchanged) sweeps into the empty space after "SPEED ,", where the fourth number will appear. The "?" then grows into that spot on "fourth number." as it does now. The viewer sees where purpose would go before the narration says it.
- **Alternative:** the houseboat model glows on "purpose" (same glow as C6). That is simpler but weaker, because it points at the boat, not at the missing number.
- **Why it's necessary:** this is the second time "purpose" is named, again with nothing on screen, and it's the sentence that defines the purpose direction.
- **Cost:** about 55 frames, 1520–1575, static camera, about 1–1.5 min of render. One underline object reused.
- **Combined G1–G3:** about 165 frames in three static-camera stretches, roughly 4–5 min of render at `-t 1`. Unit 4 length is unchanged (+0 f), so nothing downstream shifts. Note the warning in `unit4-ravi-v1/deliver/CHANGES-LOG.md`: renders at or after frame 1788 need a backdrop offset. None of these ranges goes past 1580, so it doesn't apply.

### U4-G4 · nice-to-have: "Its mark on the tray stays put."
- **When:** local **0:13.1–0:15.5**, a 1.6 s still at frames 418–466.
- **Words:** "Its **mark** (0:13.1) on the **tray** (0:13.5) stays put. Speed changes without touching size or history."
- **On screen now:** the speedboat has just finished rising (until 0:12.1). The ring mark under the dashed line sits on the tray. Frame: [U4-G4](sandbox://workspace/projects/section-zero-blender/arrows-and-gaps/gap-frames/U4-G4-mark-stays-put-f395.png).
- **Proposed:** one 12-frame glow on the ring on "mark", so the viewer knows which thing "mark" means.
- **Verdict:** nice-to-have. The stillness is the point ("stays put"), and the ring is already the only thing under the dashed line. About 25 frames, under 1 min.

### Leave quiet (Unit 4)
- **0:27.3–0:29.9:** "Which two arrows still point almost the same way?" plus the question pause, 2.6 s still. This is a deliberate thinking pause; the answer ("Look at the houseboat and the cutter") highlights the pair on its words. Frame: [U4-Q](sandbox://workspace/projects/section-zero-blender/arrows-and-gaps/gap-frames/U4-Q-question-pause-f860.png).
- **0:53.2–0:54.7:** right after the "?" lands, before "Where could its arrow go?". The orange trial arrow starts at 0:54.7. 1.5 s is an ordinary breath.
- (0:23.9–0:25.7, the still photo after "…pattern, too.", is already TASTE-ITEMS call 3.)

## Unit 3 (strict, since Hadi called it very good)

### U3-N1 · nice-to-have: "Their arrows point almost the same way." (houseboat and speedboat)
- **When:** local **1:49.6–1:55.5**, the longest still in Unit 3 at 5.9 s (frames 3288–3466). Film about 4:06.4–4:12.3.
- **Words:** "Look at houseboat and speedboat. **Their arrows point almost the same way.** (1:49.9–1:51.6) Which one would you expect to move faster?" Then the question pause.
- **On screen now:** HOUSEBOAT and SPEEDBOAT, their arrows and both models light up on the names (frame 3281, 0.6 s before "Their arrows"). Then nothing moves through the sentence and the question pause. Frame: [U3-N1](sandbox://workspace/projects/section-zero-blender/arrows-and-gaps/gap-frames/U3-N1-same-way-f3330.png).
- **Proposed:** a 12-frame glow-up-and-back on both arrows, peaking on "same way." (frame 3341). This is the same treatment Unit 4 gives the very same idea on "close" (C6), so it would make Units 3 and 4 consistent.
- **Verdict:** nice-to-have, not necessary. The pair is already highlighted when it's named, and most of the 5.9 s is the question pause, which should stay still. About 25 frames, under 1 min.

### Leave quiet (Unit 3), checked and justified
- **0:50.9–0:54.7** (3.8 s): "And a direction fits words and their meanings better than a single value." This comes straight after the approved galleon glow on "direction." (0:50.4–0:50.8). It's the thesis sentence over three finished arrows, and nothing new is named. A breathing still. [frame](sandbox://workspace/projects/section-zero-blender/arrows-and-gaps/gap-frames/U3-Q-thesis-still-f1580.png)
- **1:00.0–1:03.1** (3.0 s): "Which way would their arrows point?" is a question with its pause. The arrows draw on the answer, "They point…". [frame](sandbox://workspace/projects/section-zero-blender/arrows-and-gaps/gap-frames/U3-Q-which-way-f1850.png)
- **1:17.5–1:20.8** (3.3 s): "…canoe and kayak are alike in more than one way:". Canoe and kayak are already highlighted (from "With a direction," 1:16.7), and "in size and in history" has motion at 1:21.
- **1:26.6–1:31.0:** the recap "pointed almost the same way. Their direction gave us a clue…". The pair highlights on "canoe" at 1:26.0.
- **1:33.5–1:36.1** (2.6 s): "Their arrows point almost opposite ways." Canoe and hovercraft light up on their names, and the approved deep-honey arrowheads land on "both" at 1:37.1.
- **1:41.5–1:47.3** (5.8 s): "…back to the tray. Can you spot another pair whose arrows point in similar directions?" plus the pause. All arrows turn dark as the camera returns, and the viewer is being asked to search. Motion here would give the answer away. [frame](sandbox://workspace/projects/section-zero-blender/arrows-and-gaps/gap-frames/U3-Q-another-pair-f3140.png)
- **1:58.8–2:01.0:** "…but the speedboat is faster. Where could that show on this map?" plus the pause. The dashed size/history guides are on screen. "Faster" has no place on the map yet, which is the point; the answer comes with the slide at 2:03.5. [frame](sandbox://workspace/projects/section-zero-blender/arrows-and-gaps/gap-frames/U3-Q-faster-f3530.png)
- **2:08.2–2:10.4:** "So speed needs its own direction," is covered 1 s later by the approved shimmer bead on "perpendicular". [frame](sandbox://workspace/projects/section-zero-blender/arrows-and-gaps/gap-frames/U3-Q-own-direction-f3880.png)
- **2:12.4–2:16.1** (3.7 s): "Can you find it? You guessed it again." is the question pause at the end of the unit, and Unit 4 answers it at once with the speed axis rising. [frame](sandbox://workspace/projects/section-zero-blender/arrows-and-gaps/gap-frames/U3-Q-find-it-f4020.png)
- **0:38.5 / 0:41.4–0:42.1** ("by size", "both size and history"): small guide motion was measured at frames 1134–1182 (0:37.8–0:39.4) and from 1225 (0:40.8) on, so these are not silent.

## Extra check: readout digit size (open-items sweep asked about "about 14 px")
I measured glyph heights in the delivered frames at 720p (connected bright pixels inside the readout box). Crops: [U3 f3780 / U4 f400](sandbox://workspace/projects/section-zero-blender/arrows-and-gaps/gap-frames/readouts-U3-f3780-U4-f400-crop-x3.png), [U4 f30 / f100](sandbox://workspace/projects/section-zero-blender/arrows-and-gaps/gap-frames/readouts-U4-f30-f100-crop-x3.png).

| Unit, frame | Readout | Digit height |
|---|---|---|
| U3 3780 | [7, 4] | **21 px** |
| U3 3880 | [6, 2] | **23 px** |
| U4 30 | [6, 2, 0] | **23–24 px** |
| U4 100 (3D view) | [6, 2, 0] | **22–23 px** |
| U4 240 | [6, 2, 3] | **23–24 px** |
| U4 400 | [6, 2, 4] | **23 px** |
| U3 60 (close-up) | [8, -5] | larger, about 30 px by eye (not measured) |

- **Finding:** I found no readout digits at about 14 px in the delivered Unit 3 v2 or Unit 4 v1. They measure 21–24 px, which is at or just under the 24 px phone minimum. The "~14 px" line in `unit4-inventory/unit4-inventory.md` (U4-02, Cut 16 frames 563 and 1809) doesn't hold for these files. Neither frame shows a readout in the delivered Unit 4 (563 is the grow-back of the tags; 1809 is the [ SIZE , HISTORY , SPEED , ? ] word bracket). It was probably a different measure, such as point size or x-height. The 21 px [7, 4] in Unit 3 is the only one clearly under 24.
- **Smaller text that is under the minimum** (for the label-standard pass, not animation):
  - Unit 3's **date tag "c. 1600"** at frame 379 (wide shot): digits **18 px**. [crop](sandbox://workspace/projects/section-zero-blender/arrows-and-gaps/gap-frames/U3-date-tag-c1600-f379-crop-x4.png)
  - Unit 3's axis-end word **"smaller"** (lowercase italic): x-height **11 px**, ascenders 17 px. It is visible through most of Unit 3. Under Hadi's new label standard (14:35, axis names in CAPITALS in the axis colour, about 24 px), this word breaks the axis rule in both case and size. [crop](sandbox://workspace/projects/section-zero-blender/arrows-and-gaps/gap-frames/U3-axis-word-smaller-f379-crop-x4.png)
  - Unit 4 frames 1–30: the tray axis titles (EARLIER / SIZE / RECENT) are only a few pixels tall while the camera pulls away into 3D. This lasts under 1 s and happens during the camera move. Flag only.

## Counts by verdict
| | Necessary | Nice-to-have | Leave quiet |
|---|---|---|---|
| Unit 3 | 0 | 1 (U3-N1) | 7 |
| Unit 4 | 3 (G1, G2, G3) | 1 (G4) | 2 |

Render if all of Unit 4 G1–G3 are approved: about 165 frames in three static stretches, about 4–5 min at `-t 1`. Adding U3-N1 and U4-G4 means about 50 more frames, about 2 min. No length changes, so no downstream shift, and music, captions and Cut 17 inputs need only the new video files.

Frames folder: `arrows-and-gaps/gap-frames/` (U3-*, U4-*, readouts-*).
