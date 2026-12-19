# r14 gate review: "3.2 quadrillion tokens" (render /home/claude/q4/render/r14-review.mp4, 2:35.5, 1920x1080, 30 fps)

**Verdict: DON'T DELIVER.** Six blockers. One is new (B7), one got worse (B2), two are partly fixed (B1, B3), and two are unchanged or almost unchanged (B4, B5). B6 is still fixed.

- **B7 (new). A different city flashes for 3 frames after the last cut (141.60 to 141.70 s).** The Blender city keeps showing in the closing sky shot, then switches to the engine's city, which has different buildings. This is objectively a glitch.
- **B2 (worse). The cut at 71.63 s is now the harshest change in the film.** The frame difference is 38.7 (round 13: 28.6). Brightness drops 25% on the cut frame, and 37% over 0.5 s, as gold changes to blue-violet. The stream is still about 10% of the frame width apart across the cut, and it changes form.
- **B1 (partly fixed). The crane, 63.6 to 69.8 s.** The camera now peaks at 185 m/s (was 460), and the look-at point rises only to 70 m (was 184). But what the viewer sees did not get calmer: peak image motion is still 10.8 per frame at 65.4 s (round 13: 10.7), and it stays above 6 for 3.3 s (round 13: 2.2 s). "the strength of our hands" now drifts 206 px while it is read (round 13: about 154 px).
- **B3 (partly fixed). City look, 0:55 to 1:17 and 2:06 to 2:21.** The Blender city is warmer, it has a sun, trees, roof houses and brick in the old town, and the pale placeholder grid is gone. It still reads as low-poly boxes covered in a random lit-window grid, and the aerial (66 to 71 s) reads as glittering gold noise that hides the stream. The engine's cool slate shop facade sits beside warm rendered brick (56.5 to 58.5 s). Act 1's city (0 to 55 s) is still the engine's box city, so the look changes world at 57 s.
- **B4 (open, unchanged). Act 3, 1:17 to 1:53.** Still one page showing one sentence at a time (to be rebuilt in round 15).
- **B5 (narrowed). Close, 2:16.6 to 2:21.6.** The fade no longer starts during "alongside". It is still three phrases around a line, and the last one is at full strength for only about 0.85 s.

**Calibrated estimate of the person's score:**
- **Round 14: about 37/100** (likely range 32 to 42). 34 on whole points, 39 with half points.
- **Round 13: about 36/100** (31 to 40), unchanged from its review (34 whole, 38 half).
- On a like-for-like basis that is about +1. The city gained, and the transitions lost.
- Two craft categories are still at 2 (motion, transitions), and visual assets is at 2.5. So the gate blocks delivery by its own rule, whatever the number.

**Reviewer and method.**
- Reviewed by an independent agent that did not build this video.
- Skills followed: video-review-gate, with the motion-graphics-explainer and explainer-audio-mix standards.
- Nothing in /home/claude/q4/wt was changed, and render.mjs was not run: every frame came from the delivered MP4.
- Camera speeds come from `units/world.json`, sampled with the engine's own `sample`, `ease` and dolly code (`bin/cam.js`, the round 13 tool, read only).
- Everything was written under /home/claude/q4/r14-review/.

---

## 1. Calibration (done first)

### Rubric used

Unchanged from rounds 11 to 13, so the scores stay comparable.

| Category | Weight |
|---|---|
| Direction (story, scene, one idea per beat, cohesion) | 0.25 |
| Motion craft (soft, intentional, swarm/stream grammar) | 0.20 |
| Visual assets and depth (dated or not, tactile or not) | 0.20 |
| Transitions | 0.15 |
| Legibility | 0.10 |
| Audio and narration | 0.10 |

- Each category is scored 0 to 5 against the person's bar:
  - 5: he would publish it next to Section Zero.
  - 3: competent but visibly flawed.
  - 1: it fails his notes.
- Score = 100 × (weighted mean / 5)^1.5.
- Any category at 2 or below blocks delivery.

### Re-check on r4

I re-read `/home/claude/q4/r11-review/r4/sheet/s03.png` (60 to 89 s). It shows:
- a lease clipboard on a navy void
- a split-flap departure board
- a monospace "Where is the st-"
- stacked captions ("electricity: a general form of energy", "tokens: a general form of intelligence")
- an isometric "physical power / cognitive power" diorama on a dotted noise floor

I **agree** with r4's scores:

| Category | r4 score |
|---|---|
| Direction | 1 |
| Motion craft | 1 |
| Visual assets and depth | 2 |
| Transitions | 1 |
| Legibility | 2 |
| Audio and narration | 1 |

The mean is 1.30, which gives **13/100**. The person scored r4 below 20, so the rubric is valid.

The caution from rounds 12 and 13 still applies. The rubric rewards removing r4's failures more than it rewards reaching his "soft studio film". A score in the high 30s means clearly better than r4 and still far from his bar.

---

## 2. What changed, and the round 13 blockers checked against round 14

### What changed

Per-pixel difference between r13 and r14 (`data/x13_14.npy`):
- **Changed:** 55.43 to 76.60 s (the first backdrop) and 119.23 to 141.67 s (the 2017 facade in plaster, then the second backdrop).
- **Identical to round 13:** every other frame, including the whole of Act 3 from 77 to 119 s.
- **Audio:** byte-identical to round 13. The stream-copy MD5 is aadc1d9f9381bc611cf68f221be288c5 for both.
- There is no `r14-review.mix.report.json`. Because the audio is identical, round 13's mix report still applies.

| r13 blocker | r14 status | Evidence |
|---|---|---|
| **B3. City look** | **PARTLY FIXED.** Details below the table. | `grids/cmp_60_62.png`, `grids/cmp_67_70.png` (r13 left/top, r14 right/bottom); `grids/city57_64.png`, `grids/crane_r14.png`, `grids/count72_76.png`, `grids/city_b.png`; `grids/olddistrict3.png`; `grids/sw55.png`; `phone/phone_changed.png` |
| **B1. Crane** | **PARTLY FIXED** (the camera numbers are fixed; the image motion and the caption drift are not). Details below the table. | `data/crane_r14.txt`, `data/crane_series_r14.txt`, `data/hands_caption_pos.txt`, `strips/r14crane5fps_63.2.png`, `grids/crane_r14.png` |
| **B2. Cut at 71.63 s** | **WORSE.** Details below the table. | `data/transitions_r14.txt`, `grids/cut71.png`, `strips/r14cut30_71.0.png` |
| **B5. Close** | **NARROWED.** Details below the table. | `strips/r14close10_139.4.png` |
| **B4. Act 3** | **OPEN, unchanged.** The pixels are identical to round 13 from 77 to 119 s. | `sheet/s03.png`, `sheet/s04.png` |
| **B6. Text over text at 87.6 s** | **still FIXED** (pixels identical to round 13) | — |

#### B3. City look

**Better**
- The aerial now has a city with a lit horizon, a sun glow in the west, and a brick old town around the factory chimneys. The pale-cyan placeholder grid is gone (`grids/olddistrict3.png`).
- The 2026 to 2021 street (72 to 75 s) has warm lit rooms, low brick and plaster blocks, and trees along the avenue. It is the best city frame the film has had (`grids/count72_76.png`).
- The 2017 facade is now plaster, in the city's palette (`grids/facade119.png`).

**Still dated CG**
- Every facade is an extruded box covered in a uniform window grid. About half the windows are lit at random on every building at 58 to 64 s, and nearly all of them are lit in the aerial.
- At 66 to 71 s the frame becomes a high-frequency gold mosaic. At phone width it reads as glitter (`phone/phone_changed.png`). The honey stream, the film's character, sits on honey windows and nearly disappears (68.5 s, 71.1 s).
- The cornices and roof houses are too small to read at film distance.
- The trees are lollipop low-poly.
- Side by side with round 13 at 60 and 62 s, the massing, the silhouettes and the window pattern are the same. What changed is mostly colour and light.

**New seams**
- From 56.5 to 58.5 s the engine-drawn shop facade (cool slate glass panels) sits beside warm rendered brick. Two rendering styles show in one frame (`grids/city57_64.png`, t57 and t58).
- Act 1 (8 to 55 s) is still the engine's blue-lavender box city. From 57 s the city becomes a different, warmer world. It then goes back to the engine's city for the final sky (B7).

**The switches at 55.0, 77.0 and 126.0 s are invisible.** Each happens while the frame is covered, with no frame-difference spike: 3.2 at 55.0 s, 2.9 at 77.0 s and 2.0 at 126.0 s. That part works as designed. The switch at 141.7 s does not (B7).

#### B1. Crane

**Fixed**
- **Camera speed:** peak 185 m/s at 67.4 s, under STYLE.md's limit of about 200 m/s (round 13: 460).
- **Look-at point:** it rises only to 70 m (round 13: 184 m).
- **Tilt rate:** peak 13.1°/s (round 13: 13.7°/s).
- **Shape:** the image-motion curve is now one hump with a shoulder, not two humps. It peaks at 10.8 at 65.4 s, sits on a plateau of about 6 from 67.0 to 68.2 s, and is calm by 69.4 s.
- **Clearances:** no building passes near the lens or pops into frame in any 0.2 s still. The largest frame-to-frame step in the move is 0.6.

**Not fixed**
1. **Peak image motion is unchanged:** 10.76 per frame at 65.4 s (round 13: 10.7). The target was ≤ 6.
2. **Time above 6 per frame is longer:** 3.3 s (round 13: 2.17 s).
   - The camera now starts 100 m up among the towers. The near rooftops and the dense window texture make large image motion even at 46 to 100 m/s (65.0 to 65.8 s).
   - The rising look-at point (−12 m to 70 m, tilting 7 to 11°/s) adds to it.
3. **"the strength of our hands" drifts more while it is read.**
   - Its left edge moves from 335 px to 129 px (206 px, about 11% of the width), and down 28 px, from 67.4 to 69.6 s.
   - It only settles when the camera stops at 69.8 s. In round 13 the drift was about 154 px.
4. **Brightness climbs from 95 to 111 (+17%)** over 64.6 to 68.8 s, as the gold windows fill the frame. It then reaches 115 at 71.0 s, just before the cut drops it to 73 (B2).

#### B2. Cut at 71.63 s

- **Last aerial frame:** brightness 96.8, after a pre-dim from 115 that starts at 71.17 s. It is a bright gold mosaic. The stream's foot is at about 51% across and 81% down, as a descending ribbon.
- **First street frame:** brightness 72.6 (−25%). It is a blue-violet street. The stream is a dotted arch with its foot at about 61 to 63% across and 91 to 100% down.
- **The frame difference is 38.7.** That is the largest single-frame change in the film (round 13: 28.6). The next largest is the 39.73 s cut at 19.8.
- What is still wrong: the change of form (ribbon to arch), the offset of about 10% of the width, and now a strong grade and colour jump. The film's "soft cut matched on a shared element" claim is not met here.

#### B5. Close

**Fixed**
- The phrases no longer start fading during "alongside" (140.76 s).
- "how to live alongside it" appears at 140.2 s and is at full strength from 140.4 to about 141.25 s.
- It dims during the last word "it" (141.36 s) and is gone by 141.5 s, before the cut at 141.59 s.

**Still wrong**
- It is at full strength for only about 0.85 s, and visible for about 1.3 s in all. The minimum for a callout is 2 s.
- It is still three serif phrases around a line on a flat, dim city, which reads as a bullet list.

---

## 3. Blockers with the exact fix

### B7 (new). Backdrop pop after the last cut, 141.60 to 141.70 s (frames 4248 to 4250)

**What happens**
- The cut into the closing sky is at `@along:end+0.3` = 141.589 s.
- `units/world.json` `backdrops[1].time` ends at the literal **141.7**, so the Blender city_b render stays on for 3 more frames.
- Exact frames, extracted with `select`: frames 4248 to 4250 show a denser, warmer city with different towers, and the token is faint. Frame 4251 switches to the engine's city.
- That is a brightness step of 71.2 → 69.2 and a frame difference of 3.2.
- The opening of `backdrops_why` says "no frame shows one city change into the other". These 3 frames contradict it.
- Evidence: `grids/end_pop_141.6.png` (frame 4248 against frame 4251), `full/fr/f01..f08.png` (frames 4246 to 4253), `data/transitions_r14.txt`.

**Fix:** in `units/world.json`, set `backdrops[1].time[1]` to the cut's own time: `"@along:end+0.3"` if the backdrop loader resolves cue strings, otherwise 141.58.
- While there, derive `backdrops[0].time` from cues too, not literals.
- Re-check frames 4246 to 4252.

### B2. Cut at 71.63 s (worse)

Evidence: `grids/cut71.png`, `strips/r14cut30_71.0.png`, `data/transitions_r14.txt`.

**Fix 1. Grade.** Make the two sides of the cut the same light. Either:
- bring the aerial's lit-room gain down over the last 0.8 s (the lit-rooms track that feeds the backdrop and `grade` near `@minds:end+0.4` to `+0.85` in `units/world.json`), and re-render those city_a frames; or
- lift the first 2026 street frames.

Target: under a 10% brightness step at the cut and no hue jump.

**Fix 2. Match.** As asked in round 13:
- bring the aerial ribbon's foot to the street arch's screen position (about 62% across, 90% down), with the amber stream path in `populations` near `@minds:end+0.85`; or
- move the first street key in `camera.pos`/`camera.target` so the arch lands where the ribbon ends.

Give the stream one form on both sides (one ribbon), or make the cut a push down the stream instead of a hard cut.

### B1. Crane (partly fixed)

Evidence: `data/crane_series_r14.txt`, `data/crane_r14.txt`, `data/hands_caption_pos.txt`, `strips/r14crane5fps_63.2.png`.

**Fix 1. Keep the look-at point on the ground.** In `units/world.json` `camera.target`, between `@stream.stream:end+0.3` and `@minds.minds:end+0.3`, hold target y at 0. It currently rises from −12 m to 70 m. That removes most of the 7 to 13°/s tilt during the climb.

**Fix 2. Climb clear of the roofs slowly before travelling.** The surge at 64.6 to 66.2 s happens at 46 to 130 m/s while the camera is 100 to 200 m up, among towers. Either:
- start the crane at 63.0 s (it currently starts at 63.6) with a longer ease-in, so the vertical speed stays under about 40 m/s below 200 m; or
- raise the held avenue frame.

**Fix 3. Pin "the strength of our hands" in screen space** (its pin node in `units/a2.json`), or bring it in only when the camera lands (69.8 s). It currently drifts 206 px while it is read.

**Fix 4. Calm the window texture in the aerial** (see B3). It inflates every pixel of image motion.

**Target:** peak ≤ 6 per frame in the delivered pixels, one hump, measured on the MP4, not the camera curve.

### B3. City look (partly fixed)

Evidence: `grids/cmp_60_62.png`, `grids/cmp_67_70.png`, `grids/city57_64.png`, `phone/phone_changed.png`.

**Fix 1. Windows** (`tools/blender/soft_city.py`, the lit-room material):
- Drop the lit fraction on distant and middle buildings to about 10 to 20%.
- Cluster lit rooms where the JSON's lit-room tracks say people work, not at random per window.
- Fade window emission with fog distance.
- Give unlit windows the facade's own colour, not near-black. The black-and-gold checker is what reads as dated.

**Fix 2. Facades:** add surface (brick bond and plaster grain at a painterly scale), and make the cornices and roof houses big enough to read at 300 m. Apply STYLE.md's "painterly softness (edges hold, detail softens)" as a post pass on the backdrop frames.

**Fix 3. Separate the stream from the city.** In the aerial, keep the stream cream-white against honey windows, or dim the windows under its path, so the character reads (`populations`, amber stream colour and gain, 64 to 71.6 s).

**Fix 4. The shop facade:** model it in Blender with the rest, or re-grade the engine facade to plaster, so 56.5 to 58.5 s is one world.

**Fix 5. Act 1:** extend `backdrops` to Act 1's city (about 8 to 55 s), so the film has one city look, not a blue engine city and then a warm render.

### B4. Act 3 is one page, one sentence at a time (1:17 to 1:53; unchanged)

As round 13 said, and as already planned for round 15 (the lamp-lit study from `tools/blender/room2017.py`):
- Open wide on "People had long hoped…", with the desk, the lamp and the window in frame, and the page under 40% of the frame width.
- Push in only for the boat/horse beat.
- Give the room a secondary motion layer.

The `camera.pos`/`camera.target` keys for Act 3 are in `units/world.json`.

### B5. Close (2:16.6 to 2:21.6; narrowed)

**Fix:** in `units/a4.json`, nodes `al1` to `al3`, give the last phrase at least 2 s.
- It can enter earlier, on "and how" at 140.10 s, not at about 140.2 s.
- Move the cut (`@along:end+0.3`) about 0.4 s later, into the 1 s pause before "And we'll begin" (142.44 s).
- Move B7's backdrop end with it.
- The real fix is unchanged since round 11: make the beat an image, each phrase a mote leaving the river's head, not three captions.

---

## 4. Notes (each costs score; none blocks alone)

1. **The lift-out over the avenue is harsher (57.5 to 59.5 s).** The per-second means are 11.5 and 10.5 (round 13: 9.0 and 9.3), the second-fastest stretch in the film. The cause is the textured near facades sweeping past. The pull-back at 12.9 to 14.5 s is still the fastest (12.2, unchanged).
2. **Time-of-day continuity.** Act 1 is lavender blue hour. Act 2 has a visible setting sun at 66 to 71 s. Act 4 (126 to 141 s) is mauve dusk with no sun. The sun reads as coming back after blue hour. Pick one light per act, in order.
3. **"the reach of our minds" is on screen for about 1.4 s** (about 70.1 to 71.5 s), under the 2 s callout minimum.
4. **Paper glow at 76.4 to 77.0 s:** brightness rises to 116 and the page clips (unchanged; `full/t76.5.png`).
5. **Dark, empty lower half at 127.5 to 129.0 s** (unchanged; `full/t128.0.png`, `full/t128.833.png`).
6. **Engine lamp dots over rendered roofs.** In the hazy distance of the aerial (67 s, the old district), rows of the engine's street-lamp dots show over the rendered blocks. This is minor (`grids/olddistrict3.png`).
7. **Opening (0 to 4.7 s):** near-frozen, one mote (unchanged).
8. **Month-cube band (30 to 35.5 s):** bright ring sweeping up the cube (unchanged).
9. **Narration pace:** many lines run at 3.0 to 3.6 words per second against SOFT.md's 2.5 to 2.8 (unchanged take; the "minds" line is 3.53).
10. **Phone width:** the small labels from round 13 are unchanged (5 to 7 px tall for "split as in OpenAI's own example", "May 2024", "two stacks of six layers…" and the end-card "Next" line). The crane and close captions read at about 9 to 10 px tall.
11. **End-card label:** "Next · Chapter 0", against this film being Chapter 0's opener. This is a naming question, not a fact error.
12. **Act 3 page changes are whips** (unchanged).

---

## 5. Measured checks

| Check | Measured | Limit | Result |
|---|---|---|---|
| Integrated loudness | −14.1 LUFS (`data/ebur_r14.txt`) | −14 | PASS |
| True peak | −1.2 dBTP | ≤ −1 | PASS |
| Loudness range | 3.9 LU | — | info |
| Audio changed since r13 | No: identical (stream-copy MD5 aadc1d9f…) | — | info |
| Voice − music | as round 13's mix report: per-line medians 27.7 to 30.8 dB; one single-frame dip of 12.7 dB on "howmuch" | ≥ 20 | PASS (median) |
| Effects; noise bed | none; none | — | PASS |
| Caption contrast in the aerial | "hands" 8.2 to 9.6:1 (68.5 s, 71.1 s); "minds" 7.1 to 7.8:1 (71.1 s) | 4.5:1 | PASS |
| Text over text | none in the changed stretches | none | PASS |
| Camera speed, crane (JSON, `bin/cam.js`) | 185 m/s at 67.4 s | about 200 (STYLE.md) | **PASS** |
| Look-at height, crane | −12 m to 70 m, then back to 0 | on the ground | **FAIL** (smaller) |
| Peak image motion, crane | 10.76 per frame at 65.4 s; above 6 for 3.3 s; above 10 for 0.6 s | ≤ 6, one hump | **FAIL** (B1) |
| Caption hold while read ("hands") | drifts 206 px horizontally and 28 px vertically, 67.4 to 69.6 s | still while read | **FAIL** (B1) |
| Pops or near buildings in the crane | none; largest frame-to-frame step 0.6 | none | PASS |
| Brightness rate in the crane | +17% over 4.2 s | under 10% per second | PASS |
| Cuts | 39.73 s: +4%, matched. **71.63 s: −25%, frame difference 38.7, stream offset by about 10% and different in form.** 129.03 s: +8.5%, frame difference 14.5, matched on the stream. 141.59 s: +5%, matched on position, **then a backdrop pop at 141.70 s.** | ≤ 10% and a shared element; no pops | **FAIL** at 71.63 s (B2) and 141.70 s (B7) |
| Backdrop switches at 55.0, 77.0 and 126.0 s | no spike (3.2, 2.9, 2.0); frame covered | invisible | PASS |
| Callout minimum on screen | "how to live alongside it" about 0.85 s at full strength, about 1.3 s visible; "the reach of our minds" about 1.4 s | 2 to 6 s | FAIL (B5, note 3) |
| Frames over 8 per frame | 331 (r13: 310; r4: 312) | — | info (worse) |
| Black gaps | none | ≤ 0.5 s | PASS |
| Text size and title-safe | unchanged text; builder QA from round 13 (137 samples, 0 failures) | tiers, 90% | PASS (size only) |

---

## 6. Per-shot smell table

| Shot | Time | Smells |
|---|---|---|
| Hook | 0 to 8.6 s | mostly empty frame from 0 to 4.7 s (note 7) |
| Tiles, month flock, Google | 8.6 to 20 s | arbitrary fast pull-back from 12.9 to 14.5 s, the fastest move in the film; small labels |
| People's text, cube, band | 20 to 36 s | streaky band (note 8); engine box city, now a different world from Act 2's (B3) |
| Streams into windows | 36 to 54 s | none: still the film's best stretch |
| Lift-out, electricity, one stream | 54 to 63.6 s | engine slate facade beside the rendered brick (B3); random window checker; harsher lift-out (note 1) |
| Crane: hands and minds | 63.6 to 71.6 s | surge of 10.8 per frame; the caption is read while moving; a gold-glitter aerial; the character is camouflaged (B1, B3) |
| Year count to 2017 | 71.6 to 77 s | the cut is unmatched in grade, form and position (B2); paper glow (note 4). The rendered street itself is good. |
| 2017 page | 77 to 113 s | one sentence per page; the room is never established; whip page turns (B4) |
| Transformer, ChatGPT, out the window | 113 to 129 s | empty, dark lower half at 127.5 to 129 s (note 5) |
| Series stages on the river | 129 to 136.6 s | dim, flat mauve aerial; the city is textured but lifeless |
| Three phrases | 136.6 to 141.6 s | a list; the last phrase is too short (B5) |
| Sky, question, end card | 141.6 to 155.5 s | a 3-frame city pop at 141.6 to 141.7 s (B7); small "Next" line |

---

## 7. Reconciliation with the person's notes

| # | Note | Status | Evidence |
|---|---|---|---|
| 1a | Soft, not sharp (the look) | **open** | **Softer:** the dusk sky, the warm plaster facades, the 2026 street with trees (72 to 75 s), and the crane camera speed (185 m/s). **Still sharp:** the black-and-gold window checker and the glitter aerial (B3), the 10.8 image surge (B1), the 71.63 s jump of −25% and 38.7 (B2), the 141.7 s pop (B7), the 13 s pull-back, and the lift-out (note 1). |
| 1b | Softer transcript; arc of fact → what's happening → what it could mean → how it started → invitation | **resolved** (script v4, unchanged) | `wt/plan/script-v4.txt`; the film ends (142 to 155 s) on Section Zero's question |
| 2 | No randomness; a swarm stays a swarm, a stream stays a stream; directions follow meaning | **partly resolved** | **Kept:** flocks for amounts, lanes for work, a west-to-east river. **Open:** the lit windows are visibly random per window (B3); the stream changes form across 71.63 s (B2); two city looks plus a 3-frame third (B3, B7) read as accidents. |
| 3a | Story and scene structure | **mostly resolved** | Four acts in four places, with one character. Act 3 is still page by page (B4). |
| 3b | Visual grammar and planned choreography | **partly resolved** | The crane camera now meets STYLE.md's speed rule. The "hold while text is read" rule is broken more than before (206 px drift). The cut at 71.63 s breaks "soft cut matched on a shared element". |
| 3c | Crude, predictable motion with hard regions | **mostly resolved** for the swarms | The band, the bolt and the lift-out are still open (notes 1 and 8) |
| 3d | Screenshot self-review | **partly resolved** | `backdrops_why` says no frame shows one city change into the other; frames 4248 to 4250 show exactly that (B7). The crane was judged by camera speed, not by delivered pixels (B1). |
| 3e | Unnatural narration pacing | **resolved** for sped and slowed takes; the pace is brisk | note 9; listen pending |
| 3f | Feels dated | **partly resolved** | The rendered city is warmer and more real, but it is still box massing with a random window checker and lollipop trees (B3) |
| 3g | Weak, sparse animation; weak visual storytelling; thin story arc | **partly resolved** | Act 1 through the windows is rich. Act 3 (B4) and the close (B5) are sparse. |
| 4a | Style, personality, depth | **partly resolved** | The windows, the 2017 paper, the 2026 street and the ending have them. The aerial is noisy, not tactile. |
| 4b | Research-backed; nothing objectively incorrect | **facts resolved** (section 9). **Picture:** two objective flaws are on screen. | B7 (3-frame pop) and B2 (a "matched" cut that is not matched) |
| 4c | Not PowerPoint | **open (narrower)** | B4, B5 |

---

## 8. Craft scores, side by side

| Category | Weight | r4 | r11 | r12 | r13 | r14 | Weakest shot in r14 |
|---|---|---|---|---|---|---|---|
| Direction | 0.25 | 1 | 3 | 3 | 3 | 3 | Act 3, page by page (77 to 113 s) |
| Motion craft | 0.20 | 1 | 2 | 2 | 2 | 2 | crane surge, 64.6 to 66.2 s (10.8 per frame); caption drifting 206 px |
| Visual assets and depth | 0.20 | 2 | 2 | 2 | 2 | 2 (2.5) | glitter aerial, 66 to 71 s; slate facade beside brick, 57 to 58 s |
| Transitions | 0.15 | 1 | 2 | 2 | 2 | 2 | 71.63 s (−25%, 38.7); 141.6 s pop |
| Legibility | 0.10 | 2 | 3 | 3 | 3 | 3 | phone-width labels; the stream lost in the aerial |
| Audio and narration | 0.10 | 1 | 3 | 3 | 3 | 3 | brisk pace; listen pending |
| Weighted mean, whole points | | 1.30 | 2.45 | 2.45 | 2.45 | 2.45 | |
| Score, 100 × (m/5)^1.5 | | **13** | **34** | **34** | **34** | **34** | |

### Half points, like for like

**Round 13**, as its review gave:
- Motion 2.5 and transitions 2.5, other categories as in the table.
- Mean 2.625, score **38**.

**Round 14**
- **Visual assets 2.5:** a real gain. The city is rendered, warm and lit, with a sun, an old town and trees. It still reads as CG boxes, so it does not reach 3.
- **Motion 2.5:** the camera numbers are fixed, but the image motion is the same and the caption drift is worse. So it stays where it was.
- **Transitions 2.0:** down. The 71.63 s cut is harsher, and there is a new pop at 141.7 s. The close fade and the three invisible backdrop switches do not offset that.
- Mean 2.65, score **39**.

### Estimates

- **Round 13: about 36/100** (31 to 40), as before.
- **Round 14: about 37/100** (32 to 42).

**Why it barely moves:**
- The person will notice the warmer city first. That is the change he asked for.
- Then he will see the same box city underneath it, a glittering gold aerial, and a hard cut from gold to blue.
- The three things he named most are "dated", "PowerPoint" and "sharp":
  - "dated" is only partly answered (B3)
  - "PowerPoint" is untouched (B4, B5)
  - "sharp" moved from the camera curve into the image itself (B1, B2)

**The single change that would raise the score most:** the round 15 Act 3 rebuild in the lamp-lit study (B4), done with the same care as the 2026 street.
- It replaces 36 s of one page with one room, and it removes "PowerPoint" from a quarter of the film.
- Worth about +5 to +7 points.

The next biggest gain is a second pass on the city render, about +3 to +5:
- calmer windows (10 to 20% lit, clustered, fading with fog, unlit windows in facade colour)
- painterly softening
- the stream separated from the windows
- Act 1 on the same backdrop

B7 and the grade match at 71.63 s are cheap and should go in the same round: each is a one-field or one-track change. More tuning of the crane's camera keys alone is worth under 2 points unless the look-at point is held on the ground and the caption is pinned.

---

## 9. Fact check

Checked against `wt/plan/facts.md` without browsing.

**Changed stretches (55 to 77 s and 119 to 141.7 s)**
- No new claims. On-screen text:
  - "electricity · one current / tokens · one stream"
  - "the strength of our hands"
  - "the reach of our minds"
  - the year counter (2026 → 2025 → 2023 → 2021 → 2017; intermediate years pass as a count)
  - "ChatGPT / Generative Pre-trained Transformer"
  - "predicting a word", "writing", "conversation", "using tools", "agents doing whole jobs"
  - "how it works", "how to use it well", "how to live alongside it"
- All agree with facts.md (GPT = Generative Pre-trained Transformer; the stage names are given as an illustration with no dates beyond 2017).

**Everything else:** pixel-identical to round 13, which checked all of it:
- 3.2 quadrillion a month, "by its own count"
- more than 300× since May 2024
- about 300T tokens, shown "(an estimate)"
- "more than 10×"
- ham/bur/ger, labelled "split as in OpenAI's own example"
- 384,400 km on average
- the Spanish sentence
- the 2017 paper's title, authors and abstract
- the German and French cat sentences
- 28.4 and 41.8
- "two stacks of six layers, as in the 2017 paper"

No fact errors were found.

---

## 10. Audio

- **Byte-identical to round 13:** stream-copy MD5 aadc1d9f9381bc611cf68f221be288c5.
- **Delivery:** −14.1 LUFS integrated, −1.2 dBTP, LRA 3.9 LU.
- **Balance:** per round 13's mix report, which still applies (there is no round 14 report): voice minus music per-line medians 27.7 to 30.8 dB.
- **Effects and bed:** none.
- **Pace:** above SOFT.md's target (note 9).
- **The human listen is still pending.** I cannot listen. A phone-speaker and headphone listen is needed for the pace, the music between lines, and the pause before "And we'll begin".

---

## 11. Evidence (all under /home/claude/q4/r14-review/)

**Contact sheets** (1 fps, 480x270): `sheet/s01..s06.png`. Every frame was read.

**Strips**
- `strips/r14crane5fps_63.2.png`: the crane every 0.2 s, 63.2 to 70.8 s.
- `strips/r14cut30_71.0.png`: the 71.63 s cut at 30 fps.
- `strips/r14lift10_54.6.png`: the backdrop start and the lift-out, 10 fps.
- `strips/r14b77_76.2.png` and `strips/r14b126_125.4.png`: the backdrop switches at 77 and 126 s.
- `strips/r14close10_139.4.png`: the close, 10 fps.

**Full frames**
- r14: `full/t*.png`. Transitions 0.2 s either side, the crane every 1 s, and the busiest moment of each changed shot.
- Exact frames 4246 to 4253: `full/fr/f01..f08.png`.
- r13 at the same times: `full13/t*.png`.

**Grids**
- `grids/sw55.png`: the switch at 55 s.
- `grids/city57_64.png`
- `grids/cmp_60_62.png` and `grids/cmp_67_70.png`: r13 against r14.
- `grids/crane_r14.png`
- `grids/olddistrict3.png`
- `grids/cut71.png`
- `grids/count72_76.png`
- `grids/facade119.png`
- `grids/city_b.png`
- `grids/cut129.png`
- `grids/cut141.png`
- `grids/end_pop_141.6.png`: B7.
- `grids/hero58.png`, `grids/heroblock.png`, `grids/dash.png`

**Crops:** `crops/*.png`.

**Phone width:** `phone/phone_changed.png` (390 px: 62.0, 68.5, 71.1, 72.0 and 140.6 s).

**Data**
- `data/r14/diff.npy`, `mean.npy`, `w250.npy`, `w235.npy`, `diffsec.txt`: per-frame and per-second motion and brightness.
- `data/x13_14.npy`: r13 against r14 pixel difference.
- `data/transitions_r14.txt`: per-frame series at each transition.
- `data/crane_series_r14.txt`
- `data/crane_r14.txt`: the camera from the JSON every 0.2 s.
- `data/hands_caption_pos.txt`
- `data/ebur_r14.txt`
- `data/world_r14.json`: a copy of `units/world.json`, read only.

**Scripts:**
- From round 13: `bin/sheet.sh`, `bin/strip.sh` (output path changed), `bin/frames.sh`, `bin/measure.py`, `bin/xdiff.py`, `bin/contrast.py` and `bin/cam.js`.
- New: `bin/grid.py`.
