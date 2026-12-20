> Review of the first round 15 render (before the veil and backdrop-size fixes in 3246d856e; both were re-rendered and checked: joins 1.5 or less, cut step +13%).

# r15 gate review: "3.2 quadrillion tokens" (render /home/claude/q4/render/r15-review.mp4, 2:35.5, 1920x1080, 30 fps)

**Verdict: DON'T DELIVER.** Eight blockers. Two are new and objective (B8, B9). Three are partly fixed (B2, B3, B4). Two are narrowed (B5, B10). B1 and B7 are fixed.

- **B8 (new). Act 3's rendered room is out of register with the engine page.**
  - 85.47 to 88.97 s: a pale rendered sheet or panel shows beside and behind the page, offset from it.
  - 89.00 s: the room behind the page jumps in one frame (frame 2670: frame difference 17.4, brightness −8%; the lamp appears and the window shifts).
  - 107.00 s: the room behind the page jumps again (frame 3210: 10.3; the shelves change to the window).
  - The page itself does not move in any of these.
- **B9 (new). A lavender veil covers every street pixel over the backdrop, 55.0 to 142.07 s.**
  - The street is now as bright as the buildings: 98 against 103 at 71.83 s, where round 14 had 51 against 76.
  - On the 2026 street (71.6 to 76 s) the median trees and kerbs are washed out: the trees show only as ghosts. The best city frame of round 14 is now a box standing on a pale plane.
  - Stepped, sawtooth edges show where the engine's block footprints meet the rendered blocks (60 to 64 s, 129 to 142 s).
  - Likely cause: in `engine/world.js` the stage grade is applied to the ground's additive pass over the backdrop.
- **B2 (partly fixed). The cut at 71.63 s.**
  - Better: the frame difference is 22.3 (round 14: 38.7), and the stream's position now matches within about 3% of the width.
  - Still wrong: brightness jumps **+27%** (70.3 → 89.0). The new pre-dim on the aerial (85 → 70 over 71.1 to 71.6 s) makes the step bigger, and the stream still changes form, from a ribbon to a dotted arch.
- **B3 (partly fixed, overcorrected). The stage, 0:55 to 2:22.**
  - The stage no longer competes, and the lit rooms are calmer and clustered.
  - But the grade, the veil (B9) and the softening together turn the city into grey-lavender fog. The golden-hour sky is gone (peach at the horizon is now grey-mauve), and detail at stage level is down about 78%.
  - The aerial still carries a warm window speckle the same hue and size as the stream's thin threads (64 to 71.5 s).
  - Act 1's city is still the engine's (8 to 55 s).
- **B4 (partly fixed). Act 3, 1:16 to 2:05.**
  - The study is now established (76.3 to 77.2 s), and the room stays visible around the page.
  - It is still one sentence per page for 36 s, with whip changes between pages.
  - Now that the room is shown, the page reads as about 1 m tall, standing on its edge. It is taller than the lamp and the books, and it fills the window when seen from outside (119 to 125 s).
- **B10 (narrowed). Swarm grammar, his Dec 19 note.**
  - 4.2 to 5.7 s: the mote becomes a hard-cusped crescent, then sprays up in a fan, like a fountain, to write the number. That is stream behaviour inside a swarm shot.
  - 7.7 to 8.5 s: the number, made of motes, warps and smears as the camera pushes.
  - 117.5 to 120.6 s: the Transformer stacks leave as a sparkler-like spray.
- **B5 (narrowed). The close, 2:16.6 to 2:22.1.** "how to live alongside it" now has about 1.4 s at full strength plus a 0.4 s fade into the cut. It is still three captions around a line, read in a Z order.
- **B1 (fixed).** The crane peaks at 2.9 per frame (round 14: 10.8), with no near buildings and no pops, and both captions are fixed to the screen.
- **B7 (fixed).** The backdrop ends on the cut at frame 4262.

**Calibrated estimate of the person's score: round 15 about 39/100 (likely range 33 to 44).**
- Whole points: 39. Half points: 40.
- Round 14 was about 37 on the same rubric (34 whole, 39 half).
- The gate blocks delivery by its own rule, whatever the number: visual assets and transitions are both at 2.

**Reviewer and method.**
- Reviewed by an independent agent that did not build this video.
- Skills followed: video-review-gate, with the motion-graphics-explainer and explainer-audio-mix standards.
- Nothing in /home/claude/q4/wt was changed, and `render.mjs` was not run. Every frame came from the delivered MP4.
- The measured text check (/home/claude/q4/r15/r15-text.md, 2,201 samples, 0 failures) was used and not re-run.
- Everything was written under /home/claude/q4/r15-review/.

---

## 1. Calibration (done first)

### Rubric used

The same as rounds 11 to 14, so the scores stay comparable.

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

I re-read `/home/claude/q4/r11-review/r4/sheet/s02.png` (30 to 59 s). It shows:
- an orange cube of tiles and a white cube on a navy void over a noise-textured floor
- a ring of word tiles that tears into a slab and slides off as a stream (43 to 47 s)
- a flat laptop with IBM Plex captions
- a whole wall of laptops

I **agree** with the r4 scores (1, 1, 2, 1, 2, 1). The mean is 1.30, which gives **13/100**, under the person's "below 20", so the rubric still holds.

The caution from earlier rounds still applies. The rubric rewards removing r4's failures more than it rewards reaching his "soft studio film". A score near 40 means clearly better than r4 and still far from his bar.

---

## 2. What changed, and the round 14 blockers checked against round 15

### What changed

- **Picture:** every frame differs from round 14 (`data/x14_15.npy`), because the stage grade applies to the whole film.
- **Audio:** byte-identical to round 14. The stream-copy MD5 is 958c2fcd… for both.
- **Motion:** frames with a frame difference over 8: **11** (round 14: 331; r4: 312). The film is much calmer overall.

| r14 blocker | r15 status | Evidence |
|---|---|---|
| **B1. Crane** | **FIXED.** Details below the table. | `data/crane_series_r15.txt`, `strips/crane5fps_61.5.png`, `grids/crane.png`, `grids/crane2.png` |
| **B2. Cut at 71.63 s** | **PARTLY FIXED.** Details below the table. | `grids/crane2.png` (71.43 against 71.83 s), `strips/cut10_71.0.png`, `data/diffsec.txt` |
| **B7. Backdrop pop after the last cut** | **FIXED.** The cut is frame 4262 (142.067 s). Frames 4262 and 4263 are the same engine sky, and no city frame follows. | `grids/spike142.png` |
| **B3. City look** | **PARTLY FIXED, overcorrected** (B3 and B9 below). Details below the table. | `grids/cmp14_15_60_66.png`, `grids/cmp_street.png`, `grids/res_crops.png` |
| **B4. Act 3** | **PARTLY FIXED.** Details below the table. | `grids/count.png`, `grids/a3a.png`, `grids/a3b.png`, `grids/a3c.png`, `strips/stacks_113.0.png` |
| **B5. Close** | **NARROWED.** Details below the table. | `grids/close.png` |
| **B6. Text over text** | still FIXED | — |
| **End question with numbers (his Dec 19 note)** | **FIXED.** 146 to 155.5 s show the question and the "word" tile only. | `sheet/s05.png`, `sheet/s06.png` |

#### B1. Crane

- **Image motion:** peak 2.94 per frame at 64.97 s (round 14: 10.76). It is one smooth hump, from 61.9 s to 70.4 s, and above 2.5 per frame for only 1.4 s.
- **Clearances:** at 0.2 s spacing from 61.5 to 71.3 s, no building passes near the lens or pops into frame.
- **Brightness:** it stays between 83.6 and 88.1 throughout the move.
- **Timing:** the move starts on "language" and lands on "minds", as the brief says.
- **Captions:** both captions are fixed to the screen, so "the strength of our hands" no longer drifts.
- **Residual (note):** "the reach of our minds" is on screen for about 1.5 s (70.1 to 71.6 s), under the 2 s callout minimum.

#### B2. Cut at 71.63 s

**Better**
- The frame difference is 22.3 (round 14: 38.7).
- On position: the aerial ribbon's foot is at about 51% across and 82% down, and the street's near arc rises from about 53% across at the bottom of the frame. The two now line up.

**Still wrong**
- **Brightness:** 85.1 (71.1 s) → 72.1 (71.5 s) → 70.3 (71.6 s) → **89.0 (71.633 s, +27%)** → 81.0 (72.5 s) → 78.0 (73 s). That is a dip and then a jump.
- **Form:** the stream changes from a 3 to 4 thread ribbon to a single dotted arch.

#### B3. City look

**Done as briefed**
- Lit rooms come in 3×2 clusters, about 14% at rest.
- Unlit windows are in the wall's own colour.
- The facade fades to plaster.
- The shop facade and the rendered city now look like one world (56 to 60 s).

**What happened to the place**

The grade (saturation 0.38, contrast 0.45), the mip-bias softening and the ground veil (B9) leave a grey-lavender haze:
- **Sky:** peach (158,113,118) in round 14 is now (100,90,113).
- **Detail:** high-frequency stage detail at 58 to 68 s is about 1.1 (round 14: about 5.5), measured with `bin/sharp.py`.
- **Light and form:** the golden hour of STYLE.md's light rule is gone, and the buildings lose their form against the street.

**Resolution change at 63 s:** it is **not visible as a step**. High-frequency detail is 1.18 at 62.5 to 63.0 s and 1.14 at 63.5 s. That is because the whole backdrop is already that soft. The whole backdrop reads as low resolution: the window clusters are blocky, at `grids/res_crops.png`, c66.

#### B4. Act 3

**Better**
- The descent lands inside the window, and the desk, lamp, books, shelves and back window are seen while the title is read (76.3 to 77.2 s).
- In the reading frames the page takes about 35 to 45% of the width, with the room on both sides.

**Not changed:** one sentence per page for 36 s, with whip changes between pages.

**New:** the page is visibly out of scale with the room, and the backdrop pops (B8).

#### B5. Close

**Better**
- "how to live alongside it" enters on "and" (140.1 s) and is at full strength from about 140.4 to 141.8 s.
- It fades over 0.4 s into the cut at 142.07 s.

**Still wrong**
- It is visible for about 1.9 s in all, and at full strength for 1.4 s.
- The three phrases still stand around the line as a list. The reading order is a Z: top-left, then bottom, then top-right.

---

## 3. Blockers with the exact fix

### B8 (new). Act 3 backdrop out of register with the page: 85.47 to 89.00 s, and 107.00 s

**What happens**
- **85.467 s (frame 2564):** the room behind the stationary page changes in one frame. The bookshelf on the left is replaced by a pale panel (frame difference 4.0, 3× its neighbours).
- **85.5 to 88.97 s:** a pale rendered sheet or panel, the same height as the page, shows at the page's left side. After the page change at 87.6 to 87.8 s it shows as a larger grey sheet behind the page's right edge, from 88.2 to 88.97 s. These are double edges on the film's most-watched object.
- **89.000 s (frame 2670):** the room jumps to another framing. The lamp appears, the window shifts and the sheet vanishes. Frame difference 17.4 (median of neighbours 0.8), brightness 142.9 → 130.9 (−8%).
- **107.000 s (frame 3210):** the room jumps again, from shelves to window, 0.3 s after the whip window that ends at 106.70 s. Frame difference 10.3 (neighbours 0.3).

**Evidence:** `grids/pagecut89.png`, `grids/pop89.png` (frames 2668 to 2671), `grids/spike107.png` (frames 3209 and 3210, and frames 2563 and 2564).

**Exact fix**
- The `units/world.json` `backdrops[0]` city_d frame sequence does not follow the engine camera through the page whips. Re-render city_d for about 85 to 108 s from the engine's own `camera.pos`/`camera.target` keys, in the same frame-to-time mapping as `start`. Then check frames 2560 to 2675 and 3200 to 3215 with no spike over 3.
- Hide the rendered sheet in `tools/blender/room2017.py` wherever the engine page plates (`page17_*`) are drawn, or make it exactly the same quad, so only one page edge ever shows.

### B9 (new). Lavender veil over the street (55.0 to 142.07 s)

**What happens**
- **Street brightness:** the street is as bright as the buildings. Mean RGB:
  - 71.83 s: road (98,85,109) against building (103,91,116). In round 14 it was road (51,42,59) against building (76,68,93).
  - 62.0 s: road 85 against building 76. In round 14, 53 against 66.
- **The 2026 street (71.6 to 76 s)** is the shot round 14's review called the best city frame. Its median trees and kerbs are washed into a pale field, and the trees show only as faint ghosts near the bottom of the frame. The building looks like a box on a plain (`grids/cmp_street.png`). This is the "flat fill posing as a surface" smell.
- **Stepped, sawtooth edges** show along every block edge where the street meets a rendered building:
  - the stepped edge around the dark block under the stream foot, 60 to 64 s (`grids/res_crops.png`, c60 and c62)
  - triangle notches along the streets in the top-down view, 129 to 142 s (`crops/streaks135.png`)

**Likely cause** (read-only code reading; confirm with one still)
- In `engine/world.js`, over a backdrop the ground draws with `AdditiveBlending` and outputs only its lamp-pool light (`GROUND_F`, the `uOnly` branch).
- But the ground material is wrapped by `staged()`, which runs `stageGrade()` on that output. With `uSCon` 0.45, a black (zero) pool term becomes `uSMid*(1-0.45)`, a constant lavender that is added to every ground pixel the engine city's depth does not cover.
- The engine city still writes depth (colorWrite false), and its footprints differ from the render's. That gives the stepped edges.

**Exact fix**
1. In `engine/world.js`, grade the ground's additive output as `stageGrade(c) - stageGrade(vec3(0.0))`, or skip `stageGrade` when `uOnly > 0.5`. The backdrop quad is already graded.
2. Or draw no engine ground over a backdrop except the pools.
3. Then re-measure the 71.63 s cut (B2), because the street's brightness will change.

### B2. The cut at 71.63 s (partly fixed)

**Fix**
1. **After B9, re-measure.** The street will be darker.
2. **Remove the aerial's pre-dim** over 71.1 to 71.6 s, the backdrop lit-room fade or grade near `@minds:end+0.4…+0.85` in `units/world.json`. Its last frame should then sit near the first street frame.
3. **Open the street river** at a value that keeps the step under 10%, not 0.85.
4. **Give the stream one form across the cut.** Either:
   - keep the aerial ribbon's threads and let them gather into the arch over 0.5 s after the cut (the amber stream's first street phase in `populations`), or
   - make the cut a push down the stream.

**Target:** brightness step ≤ 10%, frame difference ≤ 15, the same form on both sides.

### B3. The stage reads as fog, not as a quiet place (partly fixed, overcorrected)

**Fix** (after B9)
- In `units/world.json` `stage`, ease contrast to about 0.6 and saturation to about 0.5 on the backdrop only.
- Keep a little warm sky gradient. The STYLE.md light rule is golden hour going to dusk: peach at the horizon, lavender overhead.
- Get quietness from value grouping instead of a uniform veil: dark facades, a lighter sky, lit rooms below the character's value. The character is the only bright warm thing.
- Re-render the backdrop at 1280x720 or more for 63 to 142 s, and use the soften track only behind pages and captions.
- Over the aerial (64 to 71.5 s), drop the lit-room clusters under and near the stream's path, or cool them, so the stream's thin threads are not the same hue and size as the window specks.
- Act 1 still needs the same backdrop (planned for round 16).

### B4. Act 3 (partly fixed)

**Fix**
- **Scale.** In `tools/blender/room2017.py` and the engine page plates `page17_*` (`units/world.json` plates, `units/a3.json`), make the page A4 against the desk: about 30 cm, about half the lamp's height. Lay it on the desk or on a stand at a reading angle, not on its edge like a sign.
- **Camera.** Let the camera push in to read, and come back out between beats.
- **Blocking, as already planned:** wide for "People had long hoped…", in close only for the boat/horse beat, and room life (lamp light, a curtain, motes) as the secondary layer.
- **Whips.** Replace the whip page changes with turns or slides of the same sheet.

### B10. Swarm grammar (narrowed)

**Fix**
- **Birth** (`units/a1.json`, the opening population phases):
  - let the one mote divide into a small flock that turns as a murmuration (no hard-cusped crescent, no upward fan)
  - assemble "3.2 quadrillion" from the flock with staggered damped springs
  - let the number fade before the 7.7 s camera push, or pin it in screen space, so it does not warp and smear
- **Stack exit** (`units/a3.json`, 117.5 to 120.6 s): release the motes along the rows' tangent as one stream through the window, matching the river that follows, not as radial sparks.

### B5. Close (narrowed)

**Fix:** in `units/a4.json`, nodes `al1` to `al3`:
- order the phrases left to right on one side of the line, or one under another, so they do not read in a Z
- give the last phrase at least 2 s at full strength. The cut can move about 0.3 s later inside the 1 s pause (142.44 s), with the backdrop end moving with it.

The real fix is unchanged since round 11: make the beat an image, not three captions.

---

## 4. Notes (each costs score; none blocks alone)

1. **Figure and ground, shot by shot.** Where the stage still competes with the character:
   - **21 to 27 s:** the engine city's lit-window flecks are the same size and value as the small cream "public text" swarm.
   - **64 to 71.5 s:** the warm window speckle against the stream's thin threads (B3).
   - **115 to 119 s:** the white bokeh of the back window sits right behind the stack rows, and reads as extra dots.

   Everywhere else the character clearly wins.
2. **Pull-back at 13.0 to 14.4 s:** still the fastest move in the film, peaking at 8.0 per frame (unchanged in kind).
3. **Month band, 30 to 35 s:** still a hard-edged white wireframe ring sweeping up the cube (sharp).
4. **Paper glow at 76.3 to 77.0 s:** the page blooms to near-white as it is revealed (brightness 109 → 131).
5. **Sky banding:** a strong 8-bit contour ring in the sky at 0 to 8 s and 142 to 155.5 s, one-level steps (`crops/sky_bands_stretched.png`). Add dither or noise to the sky gradient.
6. **Shop-window body text contrast**, unchanged since round 14: the lease and answer lines are tan on a beige blurred room. That measures about 3.2:1 against the dark glyph halo, and 1.6 to 2.4:1 against the beige (`crops/lease50.png`, `crops/win14v15_50.0.png`). It is readable at full size and weak at phone width.
7. **Phone width, unchanged:** "split as in OpenAI's own example", "two stacks of six layers…", "an illustration · a thicker line…", "2017" and the end-card "Next" line are 5 to 8 px tall (`phone/phone_r15.png`).
8. **Narration pace, unchanged take:** many lines run at 3.0 to 3.6 words per second, against SOFT.md's 2.5 to 2.8.
9. **End card:** "Next · Chapter 0: How would you turn a word into numbers?" agrees with `plan/CONTEXT.md`, where Section Zero is Chapter 0. Memory has a line calling this film "Chapter 0, followed by Chapter 1", so the naming should be settled once in the decisions doc.

---

## 5. Measured checks

| Check | Measured | Limit | Result |
|---|---|---|---|
| Integrated loudness | −14.1 LUFS (`data/ebur_r15.txt`) | −14 | PASS |
| True peak | −1.2 dBTP | ≤ −1 | PASS |
| Loudness range | 3.9 LU | — | info |
| Audio changed since r14 | No: identical stream (MD5 958c2fcd…) | — | info |
| Voice − music | the mix is round 13's (no r15 report): per-line medians 27.7 to 30.8 dB | ≥ 20 | PASS (median) |
| Effects; noise bed | none; none | — | PASS |
| Text size, title-safe, overlap | builder QA: 2,201 samples, 0 failures (`r15/r15-text.md`) | tiers, 90% | PASS |
| Shop-window body text contrast | about 3.2:1 against the halo; 1.6 to 2.4:1 against the beige room | 4.5:1 | **FAIL** (note 6, unchanged) |
| Peak image motion, crane | 2.94 per frame at 64.97 s; above 2.5 for 1.4 s | ≤ 6, one hump | **PASS** |
| Near buildings or pops in the crane (0.2 s stills) | none | none | PASS |
| Brightness in the crane | 83.6 to 88.1 | under 10% per second | PASS |
| Captions held while read (crane) | fixed to the screen | still | PASS |
| Cut at 39.73 s | frame difference 13.2, +2%, matched on the streams | ≤ 10%, shared element | PASS |
| Cut at 71.63 s | frame difference 22.3, **+27%** after a −17% pre-dim; position matched; form changes | ≤ 10%, shared element | **FAIL** (B2) |
| Cut at 129.03 s | 7.3, flat | — | PASS |
| Cut at 142.07 s | 8.7, −10%, matched on the mote; no backdrop pop | ≤ 10%, no pops | PASS (at the limit) |
| Single-frame pops | **89.00 s (17.4), 107.00 s (10.3), 85.47 s (4.0)**: backdrop jumps behind a still page | none | **FAIL** (B8) |
| Frames over 8 per frame | 11 (r14: 331; r4: 312) | — | info (much better) |
| Callout minimum on screen | "the reach of our minds" about 1.5 s; "how to live alongside it" 1.4 s full strength, 1.9 s visible | 2 to 6 s | FAIL (B5, B1 residual) |
| Backdrop resolution step at 63 s | none measurable (high-frequency detail 1.18 → 1.14) | invisible | PASS, but the whole backdrop is soft (B3) |
| Black gaps | none | ≤ 0.5 s | PASS |

---

## 6. Per-shot smell table

| Shot | Time | Smells |
|---|---|---|
| Hook and birth | 0 to 8.6 s | mostly empty for 0 to 4 s; cusped crescent and fountain spray (B10); mote-text warp on the push (7.7 to 8.5 s); sky banding |
| Token tiles, month body | 8.6 to 13 s | a shapeless even field, but dim and behind the tiles (improved); small label |
| Pull-back, month and May 2024 | 13 to 20 s | fastest move in the film (note 2) |
| Public-text swarm, cubes, band | 20 to 36 s | the swarm competes with the window flecks (note 1); wireframe band (note 3) |
| Descent into streams, windows | 36 to 55 s | none: still the film's best stretch; the threads on the piers read as threads |
| Lift-out, electricity, avenue | 55 to 62 s | veil and stepped edges (B9); stage lifeless grey (B3) |
| Crane: hands and minds | 62 to 71.6 s | short "minds" callout; speckle against the threads (B3) |
| Year count to 2017 | 71.6 to 77 s | +27% cut and form change (B2); street washed to a plain (B9); paper glow (note 4) |
| 2017 study and pages | 77 to 113 s | one sentence per page, whips, page scale (B4); backdrop pops and double sheet (B8) |
| Transformer stacks, out the window | 113 to 129 s | clean rows, then a sparkler exit (B10); bokeh behind the rows (note 1); flat facade and empty lower half (127 to 129 s) |
| Series stages on the river | 129 to 136.6 s | top-down blocks dull, with sawtooth street edges and pale smears (B9, B3) |
| Three phrases | 136.6 to 142.07 s | a list, read in a Z (B5) |
| Sky, question, end card | 142.07 to 155.5 s | sky banding (note 5); small "Next" line |

---

## 7. Reconciliation with the person's notes

| # | Note | Status | Evidence |
|---|---|---|---|
| 0a | Dec 19: background and stage must not compete with the characters | **mostly resolved, overcorrected** | The character is now the brightest and most saturated thing in every shot. It still competes at 21 to 27 s, 64 to 71.5 s and 115 to 119 s (note 1). It is quiet because it is fogged and veiled, not designed (B3, B9). |
| 0b | Keep the city, the push to the windows and the return | **resolved** | 36 to 55 s; 119 to 129 s |
| 0c | Swarm motion, density and dot count not proper | **partly resolved** | Fixed: threads on the piers (40 to 55 s), the dim month body behind the tiles (9 to 12.7 s), clean stack rows of six (115 to 117 s). Open: the birth fountain, the mote-text warp, the sparkler exit (B10). |
| 0d | End question must not reveal the answer with numbers | **resolved** | 146 to 155.5 s, the question and the "word" tile only |
| 0e | Attention to detail | **open** | B8 (pops and a double sheet on the page), B9 (veil and sawtooth edges), B4 (page scale) are exactly the details he means |
| 0f | Transcript better in some parts, weak in others | **answered** (plan only) | v5 is right in direction (section 9). The film still plays v4. |
| 1a | Soft, not sharp | **partly resolved** | Camera and motion are now soft: 11 frames over 8 per frame. Still sharp: the 71.63 s jump, the band ring, the cusped crescent. The look moved from sharp to murky, not to soft-and-lit. |
| 1b | Softer transcript; arc to the next video | resolved (v4) | the ending is Section Zero's question |
| 2 | No randomness; swarm stays swarm, stream stays stream | **partly resolved** | The window clusters are no longer random-looking. Open: the birth's swarm and fountain mix, the form change across 71.63 s, the sparkler exit. |
| 3a | Story and scene structure | **mostly resolved** | four acts in four places; Act 3 is still page by page (B4) |
| 3b | Visual grammar and choreography | **partly resolved** | "hold while read" is met in the crane; the matched cut at 71.63 s is still not matched in light and form |
| 3c | Crude motion with hard regions | **mostly resolved** | the band ring and the stack sparks remain |
| 3d | Screenshot self-review | **open** | B8's double sheet and pops, and B9's veil, are visible on a single still or a frame-difference pass |
| 3e | Unnatural narration pacing | resolved for stretching; the pace is brisk | note 8; listen pending |
| 3f | Feels dated | **partly resolved** | The study is a real room. The city is still box massing, now grey and soft, so it reads low-resolution, not painterly. |
| 3g | Weak, sparse animation; thin arc | **partly resolved** | Act 1 is rich. Act 3 is static (frame difference 0.2 for most of 93 to 106 s). |
| 4a | Style, personality, depth | **partly resolved** | the study adds depth; the fog removes the city's light |
| 4b | Nothing objectively incorrect | **open** | B8, B9, B4 scale. Facts are all correct (section 10). |
| 4c | Not PowerPoint | **open (narrower)** | B4, B5 |

---

## 8. Craft scores, side by side

| Category | Weight | r4 | r11 | r12 | r13 | r14 | **r15** | Weakest shot in r15 |
|---|---|---|---|---|---|---|---|---|
| Direction | 0.25 | 1 | 3 | 3 | 3 | 3 | **3** | Act 3, page by page (77 to 113 s) |
| Motion craft | 0.20 | 1 | 2 | 2 | 2 | 2 | **3** | birth fountain and mote-text warp (4.2 to 8.5 s); sparkler exit (117.5 to 120.6 s) |
| Visual assets and depth | 0.20 | 2 | 2 | 2 | 2 | 2 (2.5) | **2** (2.25) | the 2026 street washed to a plain (71.6 to 76 s); page scale (77 to 125 s) |
| Transitions | 0.15 | 1 | 2 | 2 | 2 | 2 | **2** | backdrop pop at 89.00 s; +27% cut at 71.63 s |
| Legibility | 0.10 | 2 | 3 | 3 | 3 | 3 | **3** | phone-width labels; shop-window body text |
| Audio and narration | 0.10 | 1 | 3 | 3 | 3 | 3 | **3** | brisk pace; listen pending |
| Weighted mean, whole points | | 1.30 | 2.45 | 2.45 | 2.45 | 2.45 | **2.65** | |
| Score, 100 × (m/5)^1.5 | | **13** | **34** | **34** | **34** | **34** | **39** | |

### Half points, like for like

**Round 14:** mean 2.65, score 39 (as its review gave).

**Round 15**
- **Motion 3.0.**
  - Gained: the crane is fixed and the frames over 8 dropped from 331 to 11.
  - Still open: the swarm-grammar slips (B10).
- **Visual assets 2.25.**
  - Gained: the real study.
  - Lost: the city's light and form (B3, B9), and now a visible page scale error.
- **Transitions 2.0.**
  - Gained: the 71.63 s position match, B7 fixed, and a better close fade.
  - Offsetting them: three new backdrop pops and a double sheet in Act 3 (B8), and the brightness step at 71.63 s.
- **Mean 2.70, score 40.**

### Estimate

**Round 15: about 39/100** (33 to 44). That is about +2 on round 14.

The person will see a calmer film whose characters now clearly lead, which is what he asked for on Dec 19. He will also see:
- a grey, foggy, low-detail city that has lost its dusk
- a room whose paper is the size of a door
- three visible jumps behind the page in the minute he reads most closely

Those are the "attention to detail" failures he named.

**The single change that would raise the score most:** a clean-up pass on the stage and backdrop, worth about +5 to +6.
- Fix B9, the veil bug: a one-line grade change in `engine/world.js`.
- Re-render the backdrop at 720p or more for 63 to 142 s, in register through Act 3 (B8).
- Re-grade the stage to quiet-but-lit (B3): dusk sky back, value grouping instead of fog.

The next biggest gain is the Act 3 re-blocking with a correctly scaled page (B4), worth about +4 to +5. B2's brightness match and B10's birth and stack exits are cheap and should go in the same round.

---

## 9. Transcript: v5's choices

**v4 as heard**
- No fact errors. Its soft lines work ("Did you know?", the token definition, the boat/horse example, the T in ChatGPT, the closing question).
- But it is only 41% his words, against his rule of 80% his and 20% room to grow.
- So the main problem with v4 is the rule breach `plan/TRANSCRIPT-r15.md` describes, not any single line.

**v5 is right in direction**
- It is 81% his words and 405 words (+17.4%).
- It restores his thesis ("the token stream may be a general form of intelligence"). Softening "is" to "may be" is correct for a claim that is not measured.
- It restores the repetition beat ("Let me say that again…") and "cognitive power". It keeps the additions that earned their place.
- Dropping the two repeated job lines is sound.

**Four points to settle before the new take is recorded**
1. **"learn".** STYLE.md lists "text never says the model learns" as his standing rule. v5 has "It could learn which earlier words mattered" and "a model of language that could learn from vast collections of text". Both are his published words. Settle which rule holds and correct STYLE.md, or spend budget on "pick out" and "be trained on".
2. **"You thought dock, because of boat."** This is clipped and tells the viewer what they thought. One word of budget, "You probably thought dock, because of boat.", keeps Section Zero's way of asking.
3. **Jargon for a general audience:** "architecture" and "agentic systems doing jobs". Both are his words and acceptable. "design" and "AI agents doing whole jobs" fit the 20% if needed.
4. **"how to live through it"** is his phrase. It reads more ominous than v4's "alongside". It is his to keep, so keep it unless he says otherwise.

**Timing:** v5 needs a full re-time of `cues.json`. Every cue-anchored timecode in this review will move.

---

## 10. Fact check

Checked against `wt/plan/facts.md` without browsing. On-screen text is unchanged from round 14 except that the end row of numbers was removed. Every item still agrees:
- 3.2 quadrillion; "Google · one month"
- May 2024; "more than 300×"
- "usable public text written by people", "≈ 300 trillion tokens (an estimate)"
- "more than 10× that, every month"
- ham/bur/ger, "split as in OpenAI's own example"
- 384,400 km on average
- the lease (illustrative)
- the Spanish sentence
- the paper's title, authors and abstract
- the German and French sentences, with 28.4 ("a new record") and 41.8 ("a new single-model record")
- "two stacks of six layers, as in the 2017 paper"
- "ChatGPT / Generative Pre-trained Transformer"
- the stage names
- the year counter (2026 → 2017)

The narration (v4 take) agrees with facts.md. **No fact errors were found.**

---

## 11. Audio

- **Identical to round 14:** same stream MD5.
- **Delivery:** −14.1 LUFS integrated, −1.2 dBTP, LRA 3.9 LU.
- **Balance:** per round 13's mix report, which still applies: voice minus music per-line medians 27.7 to 30.8 dB.
- **Effects and bed:** none.
- **The human listen is pending.** I cannot listen. A phone-speaker and headphone listen is needed for the pace, the music between lines, and the pause before "And we'll begin".

---

## 12. Evidence (all under /home/claude/q4/r15-review/)

**Contact sheets** (1 fps, 480x270): `sheet/s01..s06.png`. Every frame was read.

**Full frames:** `full/t*.png` (58 timecodes). Round 14 comparisons are in `full14/`.

**Grids**
- `grids/a1_birth.png`, `a1_tok.png`, `a1_cube.png`
- `cut39.png`, `lift.png`, `crane.png`, `crane2.png`, `count.png`
- `a3a.png`, `a3b.png`, `a3c.png`, `a4a.png`, `a4b.png`, `close.png`
- `cmp14_15_60_66.png`, `cmp_street.png`, `res_crops.png`
- `pagecut89.png`, `pop89.png`, `spike107.png`, `spike142.png`

**Strips**
- 10 fps: `strips/birth10_4.0.png`, `cut10_71.0.png`, `a3cut_88.0.png`, `a3turn_106.4.png`
- 5 fps: `strips/crane5fps_61.5.png`, `desc5_35.5.png`
- 4 fps: `strips/tok5_7.0.png`
- 2.5 fps: `strips/stacks_113.0.png`

**Frames:** `fr/f2666..f2672.png` (89 s), `fr/g3208..g3211.png` (107 s), `fr/g2562..g2565.png` (85.5 s), `fr/g4259..g4264.png` (the closing cut).

**Crops**
- `crops/lease50.png`, `win14v15_*.png`
- `streaks135.png`, `sky_bands_stretched.png`
- `c58.0..c66.0.png`

**Phone width:** `phone/phone_r15.png`.

**Data**
- `data/diff.npy`, `mean.npy`, `diffsec.txt` (per-second motion and brightness)
- `data/x14_15.npy` (per-frame difference from round 14)
- `data/crane_series_r15.txt`
- `data/ebur_r15.txt`
- `data/words.txt` (absolute word timings from cues.json)

**Tools:** `bin/` holds round 14's helpers with the paths changed, plus `bin/sharp.py` (stage detail) and `bin/contrast2.py`.
