# Missing-animation audit: Units 5 and 6 (v1 videos)

Research worker, Dec 23, 2026, ~14:30–15:05 EST. Read-only: nothing changed, no Blender renders.

**What was checked:** `unit5-ravi-v1/deliver/Unit-05-Ravi-v1.mp4` (3,085 f) and `unit6-ravi-v1/deliver/Unit-06-Ravi-v1.mp4` (2,346 f).
**Word times:** `cut17-prep/rehearsal-b/package/Guide/Words.csv`, local frames for Unit 5 v1 and Unit 6 v1. They match the delivered videos; spot checks agree with HADI-QUESTIONS times, e.g. Unit 5 "Or" at 0:54.9 and Unit 6 "three." ending at 0:22.4.

**Method:**
- I built a word-by-word timeline.
- I measured motion per frame from a 320×180 grey decode. "Visible change" means more than 0.02 % of pixels changing by more than 8 levels over 6 frames, or any pixel changing by more than 24. This lagged test catches slow glows that a frame-to-frame diff misses. It was calibrated on Unit 5's "there is." glow at 0:34.6, which a frame-to-frame diff reads as zero.
- I listed every "quiet" stretch of 1.5 s or more.
- I mapped every phrase that names something on screen.
- I looked at frames for every candidate.

Scripts and data: `arrows-and-gaps/work/gaps-u5-u6/`. Frames: `arrows-and-gaps/gap-frames/`.

**Verdict counts:**
- **NECESSARY: 3.** U5-G1 runs together, U6-G1 three dimensions, and U6-G2 original step shrinking to a tick, which is the Dec 22 note.
- **Nice-to-have: 2.** U5-G2 and U6-G4.
- **Leave quiet (with reason): 9.**
- **Already Hadi questions (not repeated): 4.** Unit 5 Q1, Q2 and Q4; Unit 6 Q3.
- **Label-pass flags: 3.**
- The Dec 22 long-stills note (b) is **resolved in v1**.

All added motion reuses mechanisms already in the film: the Units 1–3 glow pulse, the Unit 5 tip pulse and shimmer, the Unit 6 step flare, grow-from-dot with bounces, and camera timing. No new style is introduced.

Render-cost basis (measured earlier, `-t 1`): Unit 5 about 0.22 s per frame (674 s for 3,075 f). Unit 6 about 0.29 s per frame (124 s for 422 f). Every candidate is a splice of the touched range; the seam tests for both units passed earlier.

---

## NECESSARY

### U5-G1: "From the side, most of each arrow runs together." The shared run sits silent for 3.5 s
- **When (Unit 5 v1):** quiet from 0:45.2 to 0:48.7. Words: "From the side," 0:46.0, "most of each arrow runs together." 0:46.9–0:48.0, then "There are two ways…" from 0:49.1.
- **On screen now** (frames `U5-G1-0m46.0…`, `U5-G1-0m47.9…`): the side view of the long thin bundle from the distant origin. Nothing moves or brightens. The existing shimmer along the 13 arrows (inventory U5-33) first shows in pixels at about 0:48.7–0:49.2, after "together." has finished.
- **Why necessary:** this is a still of more than 2.5 s under continuing narration. The narration names exactly what is on screen (the shared run) and nothing points at it. It is the longest unaccented still in Unit 5 that isn't already a Hadi question.
- **Proposal (my recommendation): A.**
  - **A.** Start the existing shimmer about 30 frames earlier, so it is visibly running on "runs together" (0:47.7) and carries on through "There are two ways to draw these arrows". This is the same object and the same keys, shifted.
  - **B.** Alternative: one light sweep along the common run on "together." This is the U5-36 mechanism, which already marks the same run on "identical." 10 s later. It would use the same sweep twice on the same object.
- **Cost:** code retime of the shimmer keys. Render about F1420–1540 (about 120 f, about 30 s), then splice.

### U6-G1: "We chose three because we can picture three dimensions at once." The three axes are on screen, then 2.1 s of quiet
- **When (Unit 6 v1):** "We chose three" 0:16.9–0:17.3; "three dimensions" 0:18.4–0:18.7; "at once." 0:19.1–0:19.3. Quiet from 0:19.0 to 0:21.1. "So let's choose" starts 0:21.1.
- **On screen now** (`U6-G1-0m18.6…`, `U6-G1-0m16-0m22-axes-crop-sheet.jpg`):
  - the star, with the three dashed axis lines through the origin, and the three drums reading size / age / speed;
  - the drum glow on "properties." (0:15.9) is over by about 0:16.5;
  - the three axes stay at full strength with no change through "three dimensions at once", and only fade at about 0:21.4–0:22.4 as the drums start rolling.
- The inventory's fade time (F505–565) does not match v1 pixels. Measured on the v1 video, the axes are unchanged from 0:16.0 to 0:21.0.
- **Why necessary:** this is Hadi's exact case. The narration names the axes ("three dimensions"), they are on screen, and nothing marks them. The quiet 2.1 s after it is the second-longest quiet in Unit 6.
- **Proposal (recommended):** one glow pulse along the three axis lines on "three dimensions" (peak about 0:18.6), using the Units 1–3 glow mechanism.
  - The dashed lines are grey-blue on dark, so a glow brightens them and passes the "accent must raise contrast" rule. This still needs a pixel check.
  - Optional, same render: start the axes' existing fade on "once." instead of about 0:21.4. The fade then fills the 0:19.3–0:21.1 gap and the stage is clear before the drums roll.
- **Cost:** emission and alpha keys on the axis objects (code). Render about F540–650 v1 (about 110 f, about 32 s), then splice.

### U6-G2: the original step shrinks to a tick on "it still points the same way" (Ravi's Dec 22 note a; verified on v1)
- **When (Unit 6 v1):** "Let's take a copy of that little step back to the common origin." 0:54.6–0:57.2. "As the copy grows, it still points the same way." 0:58.9–1:01.1. Then a 1.2 s pause before "That step points toward…" at 1:02.6.
- **On screen now** (`U6-G2-0m50-1m06-step-and-copy-sheet.jpg`, `U6-G2-original-step-crops-0m55-1m01.jpg`):
  - At 0:57.2 both arrows are easy to read side by side. The copy is travelling along the boatness arrow, and the original step stands between the boatness tip and the houseboat tip (`U6-G2-0m57.2-both-steps-readable.png`).
  - From about 0:58.5 the camera pulls back to the full view from the common origin. By 1:00.5, just as "points the same way" is spoken, the original step is a white tick about 15–20 px long. It is buried in the cluster of arrow tips at the far right (`U6-G2-1m00.5-original-step-is-a-tick.png`), which is about 6 px on a phone. The copy at the origin is long and bright.
  - So the sentence asks the viewer to compare two arrows, and only one of them can be seen.
- **Dec 22 history:** Ravi flagged exactly this from the Cut 13 check (film 8:15–8:21). It never reached any later list, and the Unit 6 inventory has no row for it (U6-34 says "keep picture").
- **Why necessary:** the line is a claim the picture has to prove. Right now the picture hides one side of the comparison.
- **Options:**
  - **A. Keep as is.**
  - **B (my recommendation). Re-time the camera pull-back:**
    - hold a framing where both the original step and the growing copy are readable, like the 0:57.2 framing, widened just enough for the copy's growth, through "points the same way." (1:01.1);
    - finish the pull-back in the 1.2 s pause before "That step points toward the idea of a house.";
    - no word moves and the unit length doesn't change;
    - first prove with **one test frame at 1:00.5** that both arrows fit and read, because the copy grows long. If they don't fit, fall back to C.
  - **C. Keep the camera; flare both steps together on "same way."** (about 1:00.8), using the existing step flare from 0:52.0 (white plus halo) on the original step and the copy at once. This is cheap, but the original is still a tick, so it only helps the eye find it.
- **Cost:**
  - B: camera keys (code), then render about F1740–1880 (about 140 f, about 40 s), then splice. The "common origin" label (Q3) sits inside this range, so decide Q3 at the same time and render once.
  - C: about 25 f.
- **This is Hadi's call:** it changes a camera move. I recommend B, proved by one frame first.

---

## Dec 22 note (b): long stills of about 4.5 s (film 8:10) and about 8 s (film 8:21). Resolved in v1, no action
- **About 4.5 s (now v1 0:50.3–0:55.2, the step hold, "…sets it apart. Where does that direction come from?"):**
  - v1 added the step flare on "direction" (0:52.0) and cut the question pause to 1.57 s;
  - what's left is 1.7 s of near-still (only slow camera drift) on "sets it apart. Where does that", then the flare, then the intentional question pause (0:52.7–0:54.3);
  - nothing more is needed.
- **About 8 s (now v1 1:01–1:09):** v1 now has, in order:
  - the "common origin" label;
  - two light sweeps (1:02.3–1:04.2);
  - "house" growing from a dot with bounces on "house." (1:04.2);
  - a glow on "live on." (1:07.6).
- The longest quiet left is **2.3 s (1:05.2–1:07.5)**, under the 2.5 s flag, ending in the "live on" glow. Nothing more is needed.

---

## Nice-to-have (not recommended for the lock)

### U5-G2: "Here, each boat sits at the tip of its arrow." on photo 02
- **When:** 0:18.4–0:20.5 (2.0 s still); "tip" 0:19.8, "arrow." 0:20.2.
- **On screen now** (`U5-G2-0m19.0…`): the speed-arrows print with 13 tags and arrow tips, unchanged until the Size / history / speed highlights (0:20.8 onward).
- **Possible addition:** the Unit 5 tip pulse (U5-30, used on "Keep the tips") on the print's tip dots, on "tip".
- **Why only nice-to-have:** the still is under 2.5 s, and three on-word highlights follow within a second. The photo is also being re-exposed (Q5 sign, label pass), so add it then only if Hadi wants it.
- **Cost:** about 25 f.

### U6-G4: "Together, they turn boats with similar uses toward similar directions."
- **When:** quiet from 0:30.3 to 0:32.0 under "Together, they turn boats". The arrowhead glow lands on "directions." at 0:33.5 (v1 fix U6-20).
- **On screen now** (`U6-overview-0m16-0m33.jpg`): the arrows already regrouped from 0:28.0 to 0:30.2, right after the third drum locks on "time aboard" (about 0:28.9). That is about 1.5–2.5 s before the sentence says "turn".
- **Possible change:** retime the regroup to start on "Together" (0:30.9).
- **Why I'd leave it:** the regroup reads as *caused* by the third lock, and the glow lands on "directions.". Retiming would move 13 arrows, the follow labels and the drum timing (about 100 f) for a small gain. It's the same picture-before-word pattern as Unit 5 Q1. Mention it only as "same family as Q1" if Hadi wants consistency there.

---

## Leave quiet (reason given)

| # | Unit / time | Words | Why it stays quiet |
|---|---|---|---|
| U5-G3 | U5 0:02.2–0:04.2 (2.0 s) | "We gave each boat word two numbers, one…" | Under 2.5 s, and the SIZE (0:04.6) and RECENT (0:05.5) badge highlights answer "two numbers" within 1 s. |
| U5-G5 | U5 0:29.2–0:30.7 | "one more direction, perpendicular to all three" | The fourth direction can't be drawn. The camera orbit is moving through it (not quiet), the "there is." glow lands at 0:34.6, and the direction is revealed later as the distant common run. |
| U5-G6 | U5 1:30.3–1:34.0 | "…somehow you understood it. We'll come back to that." | Not quiet. The card's amber edge warms visibly (about 3 % of the frame changing at 1:32.0). The inventory missed it once; it is confirmed in v1 pixels. |
| U5-G7 | U5 0:24.0–0:26.4 | (axis words size/history grow in without being spoken) | Not a gap. They re-label the axes after the photo. |
| U6-G3 | U6 0:00–0:01.6 | "Our workshop map had a limit." | Join hold from Unit 5's last image (continuity), and motion starts at 0:01.4. |
| U6-G5 | U6 0:12.2–0:13.8 and 0:52.7–0:54.3 | after "axes?" and "come from?" | Intentional researched question pauses (about 1.6 s). Hadi wants the beat. |
| U6-G6 | U6 1:05.2–1:07.5 | "It is part of what makes the houseboat a boat you can live on." | 2.3 s, under the flag. The houseboat drawing and label are on screen, and the v1 glow lands on "live on." 1 s later. |
| U6-G7 | U6 1:16.1–1:18.1 | after "…was its average." | End hold of Units 1–6. The glint lands on "average.", the music fades to the last frame. |
| U6-G8 | U6 0:03.7–0:05.0 | "size, age, and speed" | Not quiet. The three drums rise in with the words readable from about 0:04.3. |

---

## Already Hadi questions (not repeated here; this audit agrees)
- Unit 5 **Q1**: the arrows bend before "bend" (0:52.0–1:06.2).
- Unit 5 **Q2**: no accent on "direction." (0:07.3–0:08.9 is the 1.6 s quiet; the measured contrast fail stands).
- Unit 5 **Q4**: end hold of 3.2 s quiet (1:39.5–1:42.7) on "second photograph"; recommendation is keep.
- Unit 6 **Q3**: the "common origin" label. Decide it together with U6-G2, which is the same frames.

## Label-pass flags (for the label standard Hadi set at 14:35, not animation gaps)
1. **Unit 6 "staying aboard"** (appears 0:40.7, crop `U6-staying-aboard-vs-houseboat-crop2x.png`) is about two-thirds the size of the other three purpose-group labels (transport / sport / patrol), which are the same kind of label. **"cruise ship"** (about 21 px tall including the descender) is smaller than "houseboat" / "cutter" (about 26 px). Same asset type, different sizes, in the same shot: harmonise in the label pass. Also, all four purpose labels fade in while the boat labels grow (already OPEN-ITEMS 2.6).
2. **Readout digits around 14 px in Units 5–6:** none found. Neither unit shows numeric readouts in the picture. The sub-24 px text that does exist is printed text inside the photos:
   - Unit 5 photo 01 boat tags measure **13–14 px cap height** (KAYAK 13, CORACLE 14, LONGSHIP 13);
   - the axis-end word "smaller" is **about 11 px** (`U5-photo01-tags-13px-crop2x.png`);
   - photo 02 tags are similar;
   - these are prints of the Unit 3/4 tray, so they follow automatically if the photos are re-exposed after the Units 3–4 label and readout pass. List it so the re-expose step isn't forgotten: one texture per photo, about 170 f each for the 02 photo plus the 01 photo range.
3. Under Hadi's 14:35 standard (axis names in CAPITALS in an axis colour; boat names lowercase), Unit 5 photo tags (capitals) and the Unit 5/6 live axis words ("speed", "size", "history", lowercase) will both change style when the label pass runs. That is not a gap, just a dependency.

## Suggested build order if Hadi approves (one Blender slot)
1. Unit 6: U6-G2 test frame (1 frame).
2. Unit 6: one shared render for U6-G1, plus U6-G2 (B or C) and Q3 if decided, folded into the Unit 6 arrow and label re-render if that goes whole-unit.
3. Unit 5: U5-G1 inside the Unit 5 arrow and label re-render.

If the arrow standard forces whole-unit re-renders of Units 5 and 6 anyway, all three NECESSARY items cost **no extra render time**, only scene edits (about 5 min each).
