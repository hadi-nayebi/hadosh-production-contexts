# r13 gate review: "3.2 quadrillion tokens" (render /home/claude/q4/render/r13-review.mp4, 2:35.5, 1920x1080, 30 fps)

**Verdict: DON'T DELIVER.** Five blockers, ordered by how much they cost the viewer. B6 is fixed.

- **B3. City look (open, unchanged; waits on the person's decision).** The street and aerial city still read as dated CG boxes. Timecodes: 0:57 to 1:16 and 2:06 to 2:21.
- **B4. Act 3 (open, unchanged; waits on the person's decision).** It is still 36 s of one page showing one sentence at a time. Timecode: 1:17 to 1:53.
- **B1. Crane (partly fixed, better than round 12).**
  - Peak image motion is down from 13.8 to 10.7 per frame, but that is still the second-fastest motion in the film. It holds above 10 for 1 s (64.9 to 65.9 s), against the ≤ 6 asked for.
  - It still has two humps.
  - The camera still reaches 460 m/s; SOFT.md calls 280 m/s "sharp".
  - The look-at point still rises to 184 m and comes back down.
  - "the strength of our hands" still drifts across the frame while it is being read.
  - Timecode: 1:03.6 to 1:09.8.
- **B5. Close (narrowed).**
  - The fade now reads as a fade, about 0.4 s visible.
  - It is still three phrases around a line on a flat grid.
  - The last phrase is now at full strength for only about 0.8 s and starts fading while "alongside it" is still being spoken. That is new, and slightly worse.
  - Timecode: 2:16.6 to 2:21.6.
- **B2. Cut at 71.63 s (partly fixed).**
  - The stream is now present on both sides of the cut.
  - The two streams are about 9% of the frame width apart (roughly 180 px), and they look different: a three-lane ribbon on one side, a single dotted arc on the other. So the eye still has nothing to carry across.
  - It is still the largest single-frame change in the film (28.6).

**Calibrated estimate of the person's score:**
- **Round 13: about 36/100** (likely range 31 to 40). On the rubric it scores 34 in whole points and 38 with half points.
- **Round 12: about 35/100** (34 rubric), unchanged from its review.
- Three craft categories are still at 2, so the gate blocks delivery on its own rule, whatever the number.

**Reviewer and method.**
- Reviewed by an independent agent that did not build this video.
- Skills followed: video-review-gate, with the motion-graphics-explainer and explainer-audio-mix standards.
- Nothing in /home/claude/q4/wt was changed.
- render.mjs was not run. Every frame came from the delivered MP4.
- Camera speeds come from the world.json keys, sampled with the engine's own `sample`, `ease` and dolly code (`bin/cam.js`, read only). The tool reproduces round 12's 528 m/s exactly, which validates it.
- Everything was written under /home/claude/q4/r13-review/.

---

## 1. Calibration (done first)

### Rubric used

The rubric is unchanged from rounds 11 and 12, so the scores stay comparable.

| Category | Weight |
|---|---|
| Direction | 0.25 |
| Motion craft | 0.20 |
| Visual assets and depth | 0.20 |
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

I re-read `/home/claude/q4/r11-review/r4/sheet/s02.png` (30 to 59 s) and the round 11 description of the other sheets. The sheet shows:
- a caramel cube of cubes and a white cube on a navy field
- a dotted noise floor
- a word ring tearing into a slab
- a laptop on the void
- IBM Plex captions at about 24 to 30 px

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

I repeat round 12's caution. The rubric rewards removing r4's failures more than it rewards reaching his "soft studio film". A cut in the mid-30s on this rubric is clearly better than r4 and still far from his bar. It does not mean "almost there".

---

## 2. Round 12 blockers, checked against round 13

### What changed

Per-pixel difference between r12 and r13 (`data/x12_13.npy`):
- **Changed:** 62.07 to 76.97 s, 87.40 to 87.77 s and 139.5 to 141.57 s. There are also negligible changes (≤ 0.07) at 86.0 to 86.5 s.
- **Identical to round 12:** every other frame.
- **Audio:** byte-identical. The stream MD5 is 958c2fcd… for both r12 and r13, and the two mix reports are identical.

| r12 blocker | r13 status | Evidence |
|---|---|---|
| **B6. Cat line drawn over the falling title page (87.60 to 87.70 s)** | **FIXED.** "The cat sat on the mat." and "in French" fade from 87.43 s and are gone by 87.533 s, before the page edge reaches them (edge at about 87.53 s). "Once upon a time" is never drawn over the abstract: at 87.667 s the falling page covers its place and no glyph shows over the abstract text. | `strips/r13hope30_87.2.png` vs `strips/r12hope30_87.2.png` (30 fps); `grids/hope_once_87.6_87.7.png` (full-resolution crops at 87.6, 87.633, 87.667 and 87.7 s) |
| **B1. Crane** | **PARTLY FIXED (improved).** Details below the table. | `strips/r13crane5fps_63.2.png` (0.2 s spacing, 63.2 to 71.0 s); `grids/crane_cut_r13.png`; `data/series_changed.txt`; `data/crane_measures.txt`; `data/crane_r13.txt` vs `data/crane_r12_recomputed.txt` |
| **B2. Cut at 71.63 s** | **PARTLY FIXED.** Details below the table. | `strips/r13cut30_71.0.png` vs `strips/r12cut30_71.0.png`; `grids/cut_71.6_crop.png`; `grids/cut_71.6_pair.png` |
| **B5. Close** | **NARROWED.** Details below the table. | `strips/r13close10_139.4.png` vs `strips/r12close10_139.4.png` |
| **B3. City look** | **OPEN, unchanged** (by design; waits on his decision). The 66 to 71 s honey aerial still fills about 75% of the frame with untextured boxes. The pale-cyan "old district" grid with its sticks (65.6 to 69.4 s, top centre) still reads as a placeholder. | `full/t66.4.png`, `full/t67.6.png`, `full/t69.4.png`, `grids/busiest_a.png` (58.5, 62.0, 74.0) |
| **B4. Act 3 page by page** | **OPEN, unchanged** (by design; waits on his decision) | `sheet/s03.png`, `sheet/s04.png`; pixels identical to r12 apart from 87.4 to 87.8 s |

#### B1. Crane: what was fixed and what is still open

**Fixed or better**
- **No building passes near the lens or pops into frame** in any 0.2 s still.
- **No pops:** the largest frame-to-frame change in the difference series is 0.73 (r12: 1.02).
- **Lower peak image motion:** 10.7 per frame at 65.07 s (r12: 13.8). Time spent above 6 per frame falls from 2.73 s to 2.17 s.
- **Smaller brightness slide:** about −12% over 1.7 s (88.0 at 65.1 s to 77.0 at 66.8 s), against −18.3% within 1 s in r12. It is no longer a flash.
- **Slower camera:** peak speed 460 m/s at 67.4 s (r12: 528).
- **Lower look-at point:** it peaks at y = 184 m (r12: 275).
- **Slower tilt:** peak 13.7°/s (r12: 16.0).
- **The stream stays in frame.** It sits at the bottom-right edge from 66.2 to 67.2 s and does not leave, as it did in r12.

**Still wrong**
1. **It is still the second-fastest motion in the film.**
   - Per-second means: 13 s is 12.2, then 65 s is 10.3.
   - It holds above 10 for 0.97 s (64.9 to 65.9 s), on "If machines multiplied".
   - The target was ≤ 6.
2. **It is still two humps, not one bell on screen.** The first is a plateau of 10.7 and 10.6 at 65.07 to 65.53 s. It then dips to 4.5 at 66.9 s and rises to a second hump of 5.8 at 67.97 s.
   - The reason: the camera speed is a single bell, but the near rooftops dominate the image motion at low altitude. So the screen sees an early surge, then a second rise as the camera's speed peaks at 460 m/s.
3. **The camera is still too fast.** It reaches 460 m/s and stays above 280 m/s from about 66.0 to 68.5 s. SOFT.md names "280 m/s fly-backs" as the sharp style.
4. **The look-at point still swings.** It climbs to 184 m and returns to the ground, so the tilt still goes up and then down while the camera rises.
5. **"the strength of our hands" is read while it moves.**
   - It appears at 67.1 s and drifts from about 43% to 35% of the frame width, and from 51% to 48% of its height, until about 69.2 s.
   - This is unchanged from r12. It breaks the film's own rule "hold while text is read".
6. **The stream fades to a faint thread from 67.6 s.** The film's character is barely present under "the reach of our minds" (`full/t70.5.png`).

#### B2. Cut at 71.63 s: what was fixed and what is still open

**Fixed**
- The stream is now on the first street frame (71.633 s): a dotted arc at about 61 to 67% across and 65 to 100% down. In r12 it was absent until about 71.83 s.
- The brightness step is 74.1 → 68.3 (−7.8%).

**Still wrong**
- On the last aerial frame (71.6 s) the stream is a thin three-lane ribbon at about 52% across and 59 to 72% down. The two are offset by about 9% of the frame width (roughly 180 px).
- They also differ in form: a ribbon descending on one side, a single dotted arch rising on the other. To the eye they are two different things, so this is not a match cut.
- The frame difference is still 28.6, the largest single-frame change in the film.

#### B5. Close: what was fixed and what is still open

**Fixed**
- The phrases now fade visibly. They are dimmed at 141.3 s, faint at 141.4 s and gone by 141.5 s, so on screen the fade reads as a fade (about 0.4 s visible), not a cut.
- The cut into the sky (141.6 s) is still matched on position.

**Still wrong**
- It is still three serif phrases around a line on a flat grey grid, which reads as a bullet list.

**New, and slightly worse**
- The fade now starts at about 141.0 s.
- "how to live alongside it" appears at 140.2 s, so it is at full strength for only about 0.8 s (r12: about 1.2 s).
- It starts fading while "alongside it" is still being spoken (140.76 to 141.41 s).
- The skill's minimum on-screen time for a callout is 2 s.

---

## 3. Blockers with the exact fix

### B3. City look (0:57 to 1:16, 2:06 to 2:21; about 34 s)

Unchanged from the round 12 review:
- untextured boxes
- facades of identical lit rectangles
- slab roofs and a flat ground
- a pale-cyan grid as the old district
- the honey aerial filling about 75% of the frame under the film's key line

Evidence: `full/t58.5.png`, `full/t62.0.png`, `full/t67.6.png`, `full/t70.5.png`, `full/t74.0.png`, `full/t131.0.png`.

**Fix:** his decision (painted plates or the 3D city). With plates, replace the `city` and `ground` blocks of `units/world.json` for 57 to 76 s and 126 to 141 s with layered plates under `plates`, and re-block the middle minute as one slow push across them. That also removes most of B1 by construction. A material pass on the boxes will not get there: round 10 tried it.

### B4. Act 3 is one page, one sentence at a time (1:17 to 1:53)

Unchanged. Evidence: `sheet/s03.png` (77 to 89 s) and `sheet/s04.png` (90 to 119 s). The page fills the frame for 36 s. The 3 s step-back at 88 to 91 s shows only half a lamp shade and bokeh.

**Fix:** his decision. Then, in `units/world.json`, change the `camera.pos` and `camera.target` keys for Act 3:
- Open wide on "People had long hoped…" (79 to 83 s), with the desk, the lamp and the window in frame, and the page under 40% of the frame width.
- Push in only for the boat/horse beat (96.6 to 107.7 s).
- Give the room one secondary motion layer.

### B1. Crane (1:03.6 to 1:09.8)

**Exact fix:** `units/world.json` `camera.pos` and `camera.target`, the crane keys between `@stream` and `@minds`.
1. **Lower the top altitude** (600 m → about 300 to 350 m) or lengthen the travel time, so the peak speed is at or under 280 m/s. At 6.4 s for 600 m of climb plus about 1,000 m of travel, the move cannot be soft.
2. **Keep the target on the ground plane** along the stream's path, at y ≈ 0 throughout. Do not let it rise to 184 m. A constant look-down removes the up-then-down tilt.
3. **Get clear of the rooftops before the camera travels.** The near-roof parallax makes the 10.7 surge at 64.9 to 65.9 s. Either climb slowly and vertically first, at under about 40 m/s while below 200 m, or start the move from a higher street-level framing.
4. **Pin "the strength of our hands" in screen space** (its pin node in `units/a2.json`), or land the move before 67.1 s.
5. **Re-measure the frame-difference series.** The peak should be ≤ 6 per frame, with one hump.

### B5. Close (2:16.6 to 2:21.6)

**Exact fix:** `units/a4.json` nodes `al1` to `al3`.
- Start the `out` after the last spoken word: at `@along.it:end` (141.41 s), not at `@along:end-0.3`. Either:
  - shorten the fade to about 0.45 s on a sine ease, or
  - move the cut (`units/world.json` / unit timing at `@along:end+0.3`) about 0.25 s later, into the pause before "And we'll begin" (142.44 s).
- That still leaves the list. The real fix, as asked since round 11: tie each phrase to a mote leaving the river's head, and end on the river's head rising out of frame, so the beat is an image, not three bullets.

### B2. Cut at 71.63 s

**Exact fix**
- **Aerial side:** the last aerial frames, in `units/world.json` `populations`, amber stream path and gain near `@minds:end+0.85`. Bring the aerial ribbon's end to the street's arc screen position (about 64% across, 65 to 100% down).
- **Street side:** `camera.pos` and `camera.target` at the first 2026 key. Frame the street so that the arc's foot lands at about 52% across and 59 to 72% down.
- **Give the stream one look** (lane count and brightness) on both sides of the cut.
- Ideally, make the cut a push down the stream into the street instead of a hard cut from 600 m.

---

## 4. Notes (each costs score; none blocks alone)

All of these are unchanged since round 12 (identical pixels) unless marked.

1. **Pull-back at 12.9 to 14.5 s:** 12.2 mean, 13.5 peak. It is now the fastest move in the film.
2. **Electricity bolt and the 57.9 to 60.6 s move:** 9.0 to 9.3 per second.
3. **Month-cube band (30 to 35.5 s):** a bright ring sweeping up the cube (`sheet/s02.png`).
4. **Opening (0 to 4.7 s):** near-frozen, one mote.
5. **Narration pace:** many lines run 3.0 to 3.8 words per second (`data/lines.txt`). Examples: "token" 3.83, "minds" 3.53, "along" 3.62, "named" 3.44, "question" 3.42. SOFT.md asks for 2.5 to 2.8. Same take since r8.
6. **Phone width (390 px):** these lines are about 5 to 7 px tall:
   - "in French: ____"
   - "split as in OpenAI's own example"
   - "May 2024"
   - "two stacks of six layers…"
   - the "2017" river label
   - "Next · Chapter 0: …"

   The crane and close captions are about 9 to 10 px tall and readable. Evidence: `phone/phone_changed.png`.
7. **Paper glow at 76 to 77 s:** overexposed page (`full/t76.5.png`).
8. **End-card label:** "Next · Chapter 0" against the brief's description of this film as "Chapter 0's opener". This is a naming question for the person, not a fact error.
9. **Act 3 page changes are whips** (declared whip windows at 91.6, 101.15, 106.2 and 111.35 s).
10. **New: the crane now starts at 63.6 s, under "many kinds of work".** The camera starts moving while "electricity · one current / tokens · one stream" are still up (screen-pinned at the top left, so they do not drift). They had about 2 s of still reading before it. Acceptable, but it means the camera no longer holds for the whole of that beat.
11. **The builder's QA claims the crane is "one symmetric speed bell".** That is true of the camera's speed, not of what the viewer sees: the image motion has a 1 s plateau above 10 and a second hump. The ground-grid flow proxy (9.9) understates the full-frame motion (10.7). Measure the delivered pixels.

---

## 5. Measured checks

| Check | Measured | Limit | Result |
|---|---|---|---|
| Integrated loudness | −14.1 LUFS (`data/ebur_r13.txt`) | −14 | PASS |
| True peak | −1.2 dBTP | ≤ −1 | PASS |
| Loudness range | 3.9 LU | — | info |
| Audio changed since r12 | No: stream MD5 identical (958c2fcd…); mix report identical | — | info |
| Voice − music (mix report, per line) | medians 27.7 to 30.8 dB; one single-frame dip of 12.7 dB on "howmuch" | ≥ 20 | PASS (median); dip noted |
| Voice − effects; noise bed | no effects; no bed | — | PASS |
| Text size, title-safe (builder QA, `/home/claude/q4/r13/qa/a–c.md`) | 137 samples, 0 failures | tiers, 90% | PASS (size only) |
| Text over text (30 fps through 87.2 to 87.97 s) | none | none | **PASS** (B6 fixed) |
| Caption contrast in the aerial | "hands" 9.4 to 9.6:1 (67.6 s); "minds" 8.7 to 9.6:1 (70.5 s) | 4.5:1 | PASS |
| Peak image motion, crane | 10.7 per frame at 65.07 s; above 10 for 0.97 s; second hump 5.8 at 67.97 s | soft, ≤ 6, one hump | **FAIL** (B1) |
| Camera speed, crane (JSON, `bin/cam.js`) | 460 m/s at 67.4 s; above 280 m/s from about 66.0 to 68.5 s | SOFT.md: 280 m/s is "sharp" | **FAIL** (B1) |
| Look-at height, crane | rises to 184 m at 67.0 s, then back to 0 | on the ground (asked in r12) | **FAIL** (B1) |
| Pops or near buildings in the crane | none; largest frame-to-frame change 0.73; no building near the lens in 0.2 s stills | none | PASS |
| Brightness rate in the crane | about −12% over 1.7 s (about −7% per second) | under 10% per second | PASS |
| Cuts | 39.73 s: +4%, matched. 71.63 s: −7.8%, frame difference 28.6, stream offset by about 9% of width and different in form. 129.03 s: matched on the stream. 141.60 s: +7.5%, matched on position | ≤ 10% and a shared element | **FAIL** at 71.63 s (match; B2) |
| Callout minimum on screen | "how to live alongside it": about 0.8 s at full, about 1.3 s visible in total | 2 to 6 s | **FAIL** (B5, new) |
| Frames over 8 per frame | 310 (r12: 306; r4: 312) | — | info |
| Near-freeze | 0 to 4.7 s, 122.5 to 125.6 s, 149.4 to 155.5 s (intended) | listed | PASS |
| Black gaps | none | ≤ 0.5 s | PASS |

---

## 6. Per-shot smell table

| Shot | Time | Smells |
|---|---|---|
| Hook | 0 to 8.6 s | mostly empty frame from 0 to 4.7 s (note 4) |
| Tiles, month flock, Google | 8.6 to 20 s | arbitrary fast pull-back from 12.9 to 14.5 s, now the fastest move in the film (note 1); small labels (note 6) |
| People's text, cube, band | 20 to 36 s | streaky band (note 3) |
| Streams into windows | 36 to 54 s | none: the film's best stretch |
| Lift-out, electricity, one stream | 54 to 63.6 s | box city (B3); bolt and fast move from 58 to 60 s (note 2) |
| Crane: hands and minds | 63.6 to 71.6 s | second-fastest move; the look-at swing; the caption is read while moving; the character becomes a faint thread; box-city aerial; pale-grid old district (B1, B3) |
| Year count to 2017 | 71.6 to 77 s | the cut is unmatched in form and position (B2); flat walls (B3); paper glow (note 7) |
| 2017 page | 77 to 113 s | one sentence per page; the room is never established; whip page turns (B4, note 9). The text overlap is fixed. |
| Transformer, ChatGPT, out the window | 113 to 129 s | empty, dark lower half at 128.8 s (B3) |
| Series stages on the river | 129 to 136.6 s | flat grey aerial (B3) |
| Three phrases | 136.6 to 141.6 s | a list on a flat grid; the last phrase is too short and fades while it is spoken (B5) |
| Sky, question, end card | 141.6 to 155.5 s | small "Next" line at phone width (note 6) |

---

## 7. Reconciliation with the person's notes

| # | Note | Status | Evidence |
|---|---|---|---|
| 1a | Soft, not sharp (the look) | **open** | **Soft:** the dusk, lifted blacks, round motes, serif text, the held aerial (69.9 to 71.1 s), the cat-line fade, and the close fade. **Still sharp:** the 460 m/s crane with a 10.7 surge (B1), the 13.5 pull-back, the bolt, the box city (B3), and the whip page turns. |
| 1b | Softer transcript; arc of fact → what's happening → what it could mean → how it started → invitation | **resolved** (script v4, unchanged) | `wt/plan/script-v4.txt`; the film ends (142 to 155 s) on Section Zero's question |
| 2 | No randomness; a swarm stays a swarm, a stream stays a stream; directions follow meaning | **mostly resolved** | **Kept:** flocks for amounts (8 to 36 s), lanes for work (36 to 64 s), and a west-to-east river for time (129 to 141 s). The stream now stays in frame through the crane. **Open:** the look-at swing still reads as an accident. The stream changes form across the 71.63 s cut (ribbon → arch, B2). |
| 3a | Story and scene structure | **mostly resolved** | Four acts in four places, with one character. Act 3 is still told page by page (B4). |
| 3b | Visual grammar and planned choreography | **partly resolved** | The grammar is written in `video.json`. The crane still breaks "hold while text is read" and the camera-speed rule (B1). The page turns are whips (note 9). |
| 3c | Crude, predictable motion with hard regions | **mostly resolved** for the swarms | The band and the bolt are still open (notes 2 and 3) |
| 3d | Screenshot self-review | **partly resolved** | The builder caught and fixed B6 and ran text QA (0 failures). It still describes the crane as "one symmetric speed bell" while the image shows two humps, and it moved the close fade into the last spoken words (note 11; B5). |
| 3e | Unnatural narration pacing | **resolved** for sped and slowed takes; the pace is brisk | One take at 3.0 to 3.8 words per second against SOFT's 2.5 to 2.8 (note 5). Listen pending. |
| 3f | Feels dated | **open** | B3 |
| 3g | Weak, sparse animation; weak visual storytelling; thin story arc | **partly resolved** | Act 1 through the windows is rich. Act 3 (B4) and the close (B5) are sparse. |
| 4a | Style, personality, depth | **partly resolved** | The windows, the 2017 paper and the ending have them; the city does not (B3) |
| 4b | Research-backed; nothing objectively incorrect | **facts resolved** (section 9). **Picture:** the r12 objective error (B6) is fixed. | An objective flaw is still on screen: the cut at 71.63 s (B2) claims a match it does not make. |
| 4c | Not PowerPoint | **open (narrower)** | B4, B5 |

---

## 8. Craft scores, side by side

| Category | Weight | r4 | r11 | r12 | r13 | Weakest shot in r13 |
|---|---|---|---|---|---|---|
| Direction | 0.25 | 1 | 3 | 3 | 3 | Act 3, page by page (77 to 113 s) |
| Motion craft | 0.20 | 1 | 2 | 2 | 2 | crane, 64.9 to 65.9 s (10.7 per frame, 460 m/s, look swing) |
| Visual assets and depth | 0.20 | 2 | 2 | 2 | 2 | box-city aerial, 66 to 71 s |
| Transitions | 0.15 | 1 | 2 | 2 | 2 | 71.63 s: stream offset and different form, frame difference 28.6 |
| Legibility | 0.10 | 2 | 3 | 3 | 3 | phone-width labels; the overlap is gone |
| Audio and narration | 0.10 | 1 | 3 | 3 | 3 | brisk pace; listen pending |
| Weighted mean | | 1.30 | 2.45 | 2.45 | 2.45 | |
| Score, 100 × (m/5)^1.5 | | **13** | **34** | **34** | **34** | |

**Estimates**
- **Round 12: about 35/100** (30 to 40), as its review gave.
- **Round 13: about 36/100** (31 to 40).

**Sensitivity with half points**
- Credit round 13's real gains with half points: motion 2.5 (13.8 → 10.7, no flash, stream in frame) and transitions 2.5 (stream on both sides of the cut, close fade). The mean is then 2.625 and the score **38**.
- Round 12 under the same half-point treatment was 38 too, because it got motion 2.5 for removing the flash and pop. So on a like-for-like basis round 13 is about +1 to +2.
- No category reaches 3, because each fix landed below the threshold that would change his impression:
  - the crane is still the second-fastest move
  - the cut still changes the stream's form
  - the close is still a list

**Why it barely moves:** what changed sits in about 10 s of a 155 s film. The three things he named most, "dated", "PowerPoint" and "sharp", are carried by the city (B3), Act 3 (B4) and the camera (B1). All three are still on screen, and two of them wait on his decisions.

**The single change that would raise the score most:** get his decision on B3 and, with painted plates, re-block the middle minute (57 to 76 s and 126 to 141 s) in that city as one slow, high push.
- That removes "dated" from about 34 s of the film.
- It removes most of B1 by construction.
- It makes the 71.63 s match easy (one stream on one plate set).
- Worth about +8 to +10 points. Next is re-blocking Act 3 in the room (B4), about +4 to +6.

More polishing of the crane's keys inside the box city is worth under 2 points.

---

## 9. Fact check

Checked against `wt/plan/facts.md` without browsing. On-screen text outside the changed stretches is pixel-identical to round 12, which checked it all. The changed stretches add no new claims.

**Agrees with facts.md**
- **The month:** 3.2 quadrillion a month, "by its own count".
- **Growth:** more than 300× since May 2024 (9.7T; ratio about 330).
- **Public text:** about 300T tokens, shown as "(an estimate)", giving "more than 10×" (10.7).
- **Tokenizer:** ham/bur/ger, "split as in OpenAI's own example".
- **The Moon:** "About 384,400 km on average".
- **Spanish:** "¿Dónde está la estación de tren?".
- **The 2017 paper:**
  - the title and the eight authors
  - the abstract text on the title page (visible at 87.7 to 88 s in this round's 30 fps strip)
  - "Die Katze saß auf der Matte." and "Le chat était assis sur le tapis."
  - 28.4 ("a new record") and 41.8 ("a new single-model record")
  - "two stacks of six layers, as in the 2017 paper"
- **ChatGPT:** GPT = Generative Pre-trained Transformer.
- **Illustrations:** the attention arcs are labelled as an illustration.
- **The year counter:** 2026 → 2024 → 2023 → 2022 → 2019 → 2017.

**Not checked independently:** the May 2026 keynote figure itself, which facts.md cites with a quote.

No fact errors were found. The end-card chapter label is a naming question (note 8).

---

## 10. Audio

- **Unchanged since r12:** byte-identical (stream MD5 958c2fcd8616d4bed7847fc1fd71c9ac for both). The mix report `/home/claude/q4/render/r13-review.mix.report.json` is identical to r12's.
- **Delivery:** −14.1 LUFS integrated, −1.2 dBTP, LRA 3.9 LU.
- **Balance:** voice minus music, per-line medians 27.7 to 30.8 dB.
- **Effects and bed:** no effects and no noise bed.
- **Pace:** above SOFT's target (note 5).
- **The human listen is still pending.** I cannot listen. A phone-speaker and headphone listen is still needed for the pace, the music between lines, and the 99.2 to 100.2 s silence.

---

## 11. Evidence (all under /home/claude/q4/r13-review/)

**Contact sheets** (1 fps, 480x270): `sheet/s01..s06.png`. Every frame was read.

**Strips**
- `strips/r13crane5fps_63.2.png`: the crane, 63.2 to 71.0 s, every 0.2 s.
- `strips/r13cut30_71.0.png` and `strips/r12cut30_71.0.png`: the cut at 71.63 s, 30 fps, both rounds.
- `strips/r13hope30_87.2.png` and `strips/r12hope30_87.2.png`: B6, 30 fps, both rounds.
- `strips/r13close10_139.4.png` and `strips/r12close10_139.4.png`: the close, 10 fps, both rounds.

**Full frames** (`full/t*.png`)
- Transitions, 0.2 s either side: 39.533/39.933, 71.433/71.6/71.633/71.833, 128.833/129.233, 141.4/141.567/141.6/141.8.
- The crane: 63.6, 64.4, 65.0, 65.6, 66.4, 67.0, 67.6, 68.4, 69.4, 70.5.
- B6: 87.3, 87.4, 87.467, 87.5, 87.533, 87.567, 87.6, 87.633, 87.667, 87.7, 87.733.
- The close: 140.2, 140.6, 141.0, 141.2.
- The busiest moment of each shot: 7.0, 10.5, 15.5, 24.0, 30.5, 37.5, 52.0, 58.5, 62.0, 74.0, 76.5, 80.0, 89.5, 92.0, 98.5, 107.0, 112.0, 115.5, 119.0, 123.0, 127.0, 131.0, 134.0, 138.5, 145.0, 152.0.

**Grids**
- `grids/crane_cut_r13.png`
- `grids/cut_71.6_pair.png`
- `grids/cut_71.6_crop.png`
- `grids/hope_once_87.6_87.7.png`
- `grids/busiest_a.png`
- `grids/busiest_b.png`

**Phone width:** `phone/phone_changed.png` (390 px).

**Data**
- `data/r13/diff.npy`, `mean.npy`, `w250.npy`, `w235.npy`, `diffsec.txt`: per-frame and per-second motion and brightness.
- `data/x12_13.npy`: r12 vs r13 pixel difference.
- `data/series_changed.txt`: r12 vs r13 series in the changed stretches.
- `data/crane_measures.txt`
- `data/crane_r13.txt` and `data/crane_r12_recomputed.txt`: camera position, speed, look-at height and tilt rate, every 0.2 s.
- `data/world_r12.json`: the round 12 `world.json`, from `git show`, read only.
- `data/ebur_r13.txt`: loudness.
- `data/lines.txt`: the word timings and words per second.

**Scripts:** `bin/sheet.sh`, `bin/strip.sh`, `bin/frames.sh`, `bin/measure.py`, `bin/xdiff.py` and `bin/contrast.py` (from rounds 11 and 12), and `bin/cam.js` (new: camera sampling with the engine's own code).
