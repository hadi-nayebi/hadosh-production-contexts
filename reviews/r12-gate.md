# r12 gate review: "3.2 quadrillion tokens" (render /home/claude/q4/render/r12-review.mp4, 2:35.5, 1920x1080, 30 fps)

**Verdict: DON'T DELIVER.** 6 blockers, in order of cost to the viewer:
- **B3. City look (unchanged).** The street and aerial city still reads as dated CG boxes. Timecodes: 0:57 to 1:16 and 2:06 to 2:21.
- **B4. Act 3 page-by-page (barely narrowed).** It is still 36 s of one page with one sentence at a time. The new step-back (88 to 91 s) shows half a lamp shade at the frame edge and bokeh; the room is still never a place. Timecode: 1:17 to 1:53.
- **B1. Crane (partly fixed).** The flash, the pop and the near tower are gone. Still wrong:
  - It is still the fastest image motion in the film: 13.8 per frame at 65.43 s, against the ≤ 6 asked for.
  - The look swings up and down: the look-at point climbs to 275 m and comes back down.
  - The amber stream leaves the frame for 1.6 s.
  - The camera itself reaches 528 m/s.
  - Timecode: 1:04.6 to 1:06.6.
- **B5. Close (narrowed).** It is still three phrases around a line on a flat grid. The phrases now leave in a 0.15 s fade, which reads as a cut. Timecode: 2:16.6 to 2:21.6.
- **B6. Text over text (new to this review; also present in r11, missed there).** "The cat sat on the mat." is drawn on top of the title page as that page slides down over it. The two texts overlap for 4 frames. Timecode: 1:27.60 to 1:27.70.
- **B2. Cut at 71.63 s (partly fixed).** The brightness step is now −8.4% (it was −26%). But it is still the biggest single-frame change in the film (28.7). The stream is absent from the first street frame, so the cut is still unmatched.

**Calibrated estimate of the person's score:** round 12 **about 35/100 (likely range 30 to 40)**. Round 11, re-scored on the same rubric: 34, with an estimate of about 33.
- The rubric score is the same for both rounds: 34.
- Round 12 removed three objective errors: the 66 s flash, the 67.7 s pop, and the −26% cut. None of them was in a category that moves his impression.
- Three craft categories stay at 2, so the gate blocks delivery on its own rule.

Reviewer: an independent agent that did not build this video. Skills followed: video-review-gate, with the motion-graphics-explainer and explainer-audio-mix standards. Nothing in /home/claude/q4/wt was changed. No render.mjs was run: every frame came from the MP4, which is enough because I judged the delivered pixels. Everything was written under /home/claude/q4/r12-review/.

---

## 1. Calibration (done first)

### Rubric used
The round 11 rubric, unchanged, so the rounds can be compared.

| Category | Weight |
|---|---|
| Direction | 0.25 |
| Motion craft | 0.20 |
| Visual assets and depth | 0.20 |
| Transitions | 0.15 |
| Legibility | 0.10 |
| Audio and narration | 0.10 |

- Each category is scored 0 to 5 against the person's bar. 5 means he would publish it next to Section Zero, 3 means competent but visibly flawed, and 1 means it fails his notes.
- Score = 100 × (weighted mean / 5)^1.5.
- Any category at 2 or below blocks delivery.
- Scores are whole numbers, as in round 11. A half-point sensitivity is given in section 8.

### r4 re-check
I re-read `/home/claude/q4/r11-review/r4/sheet/s01..s06.png`, in particular s02 (30 to 59 s) and s04 (90 to 119 s). What they show:
- An unrelated prop on a navy field for each line: cubes, a word ring, a laptop.
- An isometric "physical power / cognitive power" diorama.
- Whip blurs, at 101 s and 106 s.
- 24 to 30 px IBM Plex captions.
- Hard-edged cube compression.

I **agree** with r4's scores (direction 1, motion 1, assets 2, transitions 1, legibility 2, audio 1; mean 1.30, giving **13**). If anything, assets at 2 is generous: the 2017 room is r4's only real place. At assets 1, r4 would score 10. Either way it stays under 20, as the person scored it, so the rubric is valid.

One caution about the rubric: it rewards the absence of r4's failures more than the presence of the person's "soft studio film". A cut can rise into the mid-30s without one shot he would call good. I read 35 as "clearly better than r4, still far from his bar", not as a pass.

---

## 2. Blockers (timecode, evidence, exact fix)

### B3. The city still reads as dated CG boxes (unchanged by design; waiting on the person's choice)

**Timecodes:** 57 to 76 s and 126 to 141 s, about 34 s in all.

**Evidence:** `full/t70.5.png`, `full/t62.0.png`, `full/t58.5.png`, `full/t131.0.png`, `full/t128.833.png`, and `grids/busiest.png`. The city is made of:
- untextured boxes
- facades of identical lit rectangles
- slab roofs and a flat ground
- an old district drawn as a pale cyan grid with four sticks (70.5 s)
- an empty dark lower half at 128.8 s

At 66 to 71 s the honey-lit box city fills about 75% of the frame for 5 s, under the film's key line.

**What it costs:** about 8 to 10 points on its own. It is most of the "dated" and "sharp" that he named, and it is the frame he sees during "the reach of our minds".

**Fix:** his choice between painted plates and keeping the 3D city.
- With painted plates, replace the `city` and `ground` blocks of `units/world.json` for the 57 to 76 s and 126 to 141 s stretches with layered plates under `plates`. B1 then becomes a slow push across those plates.
- A material pass on the boxes will not get there. Round 10 tried it, and nothing changed at viewing size.

### B4. Act 3 is still one page, one sentence at a time (round 10 B1 and round 11 B4; barely narrowed)

**Timecode:** 77 to 113 s.

**What changed:** from 87.8 to 91.3 s the camera steps back. The page drops to 39% of frame width (`full/t89.5.png`). A lamp shade shows as a half disc cut by the top-right corner, the window is a bokeh band, and the desk is not seen. At 91.3 to 91.9 s it pushes straight back in (`strips/r12_86.4.png`).

**What is still wrong:** the act is the same sequence, a cream page with one typed line at a time:
- the title
- the cat line
- "Once upon a time"
- the title
- the boat and horse lines
- the translations
- "Transformer"

For 36 s, his "PowerPoint" note holds in the film's longest act. The step-back lasts about 3 s and does not establish a room: there is no surface the page sits on, no light falling across a desk, and no second object.

**Fix:** `units/world.json` `camera.pos` and `camera.target`.
- Act 3 keys from `@begin.Need:end` (key 239 in round 11's numbering) through the `@team` keys: make the room the frame, not the page.
- Open wide on "People had long hoped…" (79 to 83 s), with the desk, the lamp (`room17*` plates) and the window all fully in frame, the page under 40% of frame width, and parallax between them.
- Push in only for the boat/horse beat (96.6 to 107.7 s).
- Give the room one secondary motion layer: lamp light, or motes in the lamp's cone rather than beside the page.

### B1. The crane: the flash and pop are gone, but it is still the fastest move in the film (round 11 B1; partly fixed)

**Timecode:** 64.6 to 71.6 s. The worst stretch is 64.8 to 66.6 s, on "If machines multiplied the strength…".

**Evidence:**
- Strips at 10 fps: `strips/r12_64.4.png` (64.4 to 67.7 s) and `strips/r12_67.8.png` (67.8 to 71.1 s). That is 0.1 s spacing, finer than the 0.2 s asked for.
- Per-frame series: `data/r12/diff.npy` and `data/r12/mean.npy`.
- Camera speed from the JSON keys: `data/crane_speed.txt`.
- Frames: `full/t65.4.png`, `full/t66.0.png`, `full/t67.5.png`, `full/t70.5.png`, `grids/act3_flips_crane.png` (bottom row).

**Fixed (verified)**

| r11 failure | Round 12 |
|---|---|
| Pop at 67.67 s | None. The biggest frame-to-frame change in the difference series during the crane is 1.02, so the motion is smooth. |
| Building near the lens or popping into frame | None in any 0.1 s frame. |
| +67% flash at 66 s | Gone. Brightness stays between 72.9 and 90.2. |
| Peak motion | 13.8 per frame, down from 40.9 and 25.0. |
| Landing | The camera lands at 69.9 s, before "reach" (70.09 s), and holds still (0.02 to 0.6 per frame) until 71.1 s. "The reach of our minds" is read on a still frame. |

**Still wrong**
- **The fastest image motion in the film.**
  - The ramp runs 0.7 (64.5 s) → 13.8 (65.43 s) → 3.9 (67.0 s) → a second hump of 6.8 (68.0 s) → 0 (69.9 s).
  - The first hump ties the 13.5 s pull-back as the film's fastest move. Round 11 asked for under about 6 per frame.
  - It is a 1.8 s swing from the street view up to the aerial, on "multiplied", in the minute the person looks at hardest.
  - It is not "one smooth speed curve" on screen: it has two humps.
- **The look-at point rises and falls.** In `camera.target` keys 139 to 219, the target climbs from y = −12 to y = 275 m (keys 174 to 176) and then drops to (0, 0, −600). The tilt swings up and then down while the camera rises. That swing, not the travel, makes the first hump.
- **The camera itself is fast.** It reaches **528 m/s** at about @stream.work:end + 3.35 s (about 67.8 s), and is above 280 m/s from about 65.9 to 68.9 s. SOFT.md names "dives, 280 m/s fly-backs" as the sharp style this film left behind.
- **The film's character leaves the frame.** The amber stream exits bottom-right at 66.1 s and is back only as a faint thread at about 67.8 s (`strips/r12_64.4.png`, row 3).
- **The opening of the move is a brightness slide:** −18.3% within 1 s, from 65.5 s. That is not a flash, but it exceeds the 10% per second asked for.
- **The "hands" caption is read while moving.** It arrives at 67.1 s and drifts from about 45% to 35% of frame width and from 56% to 48% of frame height until 69.0 s. The film's own grammar says "hold while text is read".

**Exact fix:** `units/world.json` `camera.pos` and `camera.target`, keys 139 to 219.
- Start the rise earlier, inside "one stream, many kinds of work" (63.0 to 64.4 s), so the climb takes at least 3.5 s.
- Keep the look-at point on the ground plane, near the stream's path (y about 0). Do not let it rise to 275 m.
- Cap the peak at about 300 m/s, or better, lower the top altitude.
- Keep the stream in frame throughout.
- Re-measure with the frame difference series: the peak should be ≤ 6 per frame.
- Pin "the strength of our hands" in screen space, or land the move before 67.1 s.

### B5. The close still ends on three phrases around a line (round 11 B5; narrowed)

**Timecode:** 136.6 to 141.6 s.

**Fixed**
- The phrases now leave before the cut: full at 141.37 s, faint at 141.50 s, gone at 141.57 s (`strips/r12_140.6.png`).
- The dark dash at the river's west end is gone. The r11/r12 pixel difference over 129 to 141 s is tiny and localised (`data/x11_12.npy`), and `strips/r12_128.6.png` shows a small lit window at 2017 instead.
- The cut is still matched on position (river head and mote at about 76% / 59% of the frame), with a +7.8% brightness step.

**Still wrong**
- The picture is still three serif phrases around a thin line on a flat grey grid, which reads as three bullets.
- The fade-out is 0.15 s (5 frames), so on screen it still reads as the text being cut off, not leaving.

**Fix:** `units/a4.json` `al1` to `al3`.
- Fade the phrases over at least 0.45 s (SOFT's own text timing), finishing by `@along:end`.
- Tie each phrase to a mote leaving the river's head, as asked in round 11, so the beat is an image, not a list.
- `units/world.json` keys 263 to 265: end on the river's head rising out of frame.

### B6. "The cat sat on the mat." is drawn over the sliding title page (new to this review; present in r11 too)

**Timecode:** 87.60 to 87.70 s (4 frames), as the title page slides down over the hope page on "A team at Google…".

**Evidence:** `grids/overlap_87.6_r11_vs_r12.png` (r11 left, r12 right) and `strips/r12_87.4_30fps.png`.
- The cat line and "in French: ___" stay drawn on top of the sheet that is covering them.
- That text sits printed over the abstract's last lines ("…models to be superior in quality while being more parallelizable…").
- Two readable texts overlap, which fails the gate's layout rule. It is objectively wrong, if brief.
- The builder's text QA (`/home/claude/q4/r12/qa/r12-text.md`) checks size, not whether a text is hidden by geometry, so it could not catch this.

**Fix:** `units/a3.json` node `grail` (the pin that holds the cat line). Give it an `out` at `@team.A − 0.2` (quick) and an `in` at `@lookback.Before`. Alternatively, have the engine depth-test pins against the page plate they are attached to. Check every page change in Act 3 at 30 fps afterwards:
- I checked 91.8 to 92.4, 96.9 to 97.5, 101.1 to 101.7, 106.1 to 106.7 and 111.3 to 111.9 s (`strips/r12_*_30fps.png`), and found no other overlap.

### B2. The cut at 71.63 s: the brightness is fixed, but the cut is still unmatched (round 11 B2; partly fixed)

**Timecode:** 71.60 → 71.633 s.

**Evidence:** `grids/cuts_pairs.png` (rows 2 and 3), `strips/r12_70.9.png`, `full/t71.433.png`, `full/t71.6.png`, `full/t71.633.png`, `full/t71.833.png`.

**Fixed**
- The brightness step is 74.1 → 67.9 (**−8.4%**), against −26% in r11.
- The aerial dims from 89.0 (71.1 s) to 74.1 (71.6 s).

**Still wrong**
- The cut jumps from a 600 m aerial to street level (frame difference 28.7, the largest single-frame change in the film).
- The amber stream is a thread at about 52 to 67% across and 47 to 73% down in the aerial. It is **absent from the first street frame**, and appears 0.2 s later at about 62% across and 60 to 97% down. That is close in x, but not on the cut frame itself, so the eye has nothing to carry across.
- The captions are still fading during the dim (71.1 to 71.55 s), not before it, as the round 12 notes claim.

**Fix**
- `populations` (amber stream gain at `@minds:end+0.85`): have the stream visible on the first street frame, at the aerial's screen position.
- `grade.exposure`: start the dim only after the captions' `out` completes.

---

## 3. Notes (each costs score; none blocks alone)

1. **Pull-back at 12.9 to 14.5 s:** 13.5 peak, unchanged since r8. It ties the crane as the fastest move.
2. **The electricity bolt and the 57.9 to 60.6 s move:** 11.2 peak, and a near-white bolt (7.3k px at Y ≥ 250). Unchanged.
3. **The month-cube band (30 to 35.5 s):** a white ring sweeping the cube. Unchanged.
4. **Opening, 0 to 4.7 s:** near-frozen, one mote. Unchanged.
5. **Narration pace:** 3.2 to 4.3 words per second on most lines (`../r11-review/data/words.txt`). SOFT.md asks for 2.5 to 2.8. The take is the same as r8 to r12.
6. **Phone width (390 px):** `phone/phone_sheet.png`. These are about 5 to 7 px tall: "split as in OpenAI's own example", "May 2024", "≈ 300 trillion tokens (an estimate)", "two stacks of six layers…", "2017" on the river, and "Next · Chapter 0: …". Unchanged.
7. **Paper glow at 76 to 77 s:** brightness 58 → 111. Unchanged.
8. **End-card wording:** "Next · Chapter 0: How would you turn a word into numbers?" matches CONTEXT.md, which names Section Zero as Chapter 0. The brief, however, calls this film "Chapter 0's opener". If this film is itself part of Chapter 0, "Next · Chapter 0" reads as if it were not. Settle the label with the person's series naming. It is not a fact error.
9. **Act 3 page changes are whips:** declared in QA at 91.60, 101.15, 106.20 and 111.35 s, plus the slide at 87.5 to 87.8 s with a 9.2 peak. A soft film's page turns would be slower.
10. **The builder's self-review still misses things.** The changed stretch held B6, and the B1 claim of "one smooth speed curve" does not match the image motion. Per-frame measurement and 30 fps checks of each changed stretch should be part of the builder's loop.

---

## 4. Round 11 blockers checked against round 12

| r11 item | r12 status | Evidence |
|---|---|---|
| B1 crane (flash, pop, fastest move, captions read in motion) | **Partly fixed.** Flash, pop and the near tower are gone; it lands before "reach" and holds. Still: the fastest image motion (13.8), a look-at swing, 528 m/s, the stream out of frame, and the "hands" caption drifting | B1; `strips/r12_64.4.png`, `strips/r12_67.8.png`, `data/crane_speed.txt` |
| B2 cut at 71.63 s (−26%, unmatched) | **Partly fixed.** −8.4%; still unmatched on the cut frame | B2; `grids/cuts_pairs.png` |
| B3 box city | **Open** (unchanged, by design) | B3 |
| B4 Act 3 page by page | **Barely narrowed** (a 3 s step-back) | B4; `full/t89.5.png`, `strips/r12_86.4.png` |
| B5 close list | **Narrowed.** Dash removed, phrases fade (too fast); still a list | B5; `strips/r12_140.6.png`, `strips/r12_128.6.png` |
| Notes 1 to 10 | open, unchanged (the audio is byte-identical) | section 3 |
| Missed in r11 | the text overlap at 87.6 s | B6 |

---

## 5. Measured checks

| Check | Measured | Limit | Result |
|---|---|---|---|
| Integrated loudness | −14.1 LUFS (`data/ebur_r12.txt`) | −14 | PASS |
| True peak | −1.2 dBTP | ≤ −1 | PASS |
| Loudness range | 3.9 LU | — | info |
| Audio changed since r11 | No. Stream MD5 aadc1d9f… is identical, and so is the mix report | — | info |
| Voice − music (mix report, per line) | medians 27.7 to 30.8 dB; lowest single frame 12.7 dB ("howmuch") | ≥ 20 | PASS (median); single-frame dip noted |
| Voice − effects; noise bed | no effects; no bed | — | PASS |
| Text size, title-safe (builder QA) | 11 fails at 87.25 to 87.5 s on the first pass; 0 after the fix (`r12/qa/b2.md`) | tiers, 90% | PASS (size only) |
| Text over text | 87.60 to 87.70 s, the cat line over the sliding title page | none | **FAIL** (B6) |
| Caption contrast in the aerial | "hands" 9.5 to 10.1:1; "minds" 8.8 to 9.7:1 (`bin/contrast.py`, `full/t70.5.png`) | 4.5:1 | PASS |
| Fastest motion under speech | 13.8 per frame at 65.43 s (crane); 13.5 at 13.5 s | soft, under about 6 | **FAIL** (B1, note 1) |
| Camera speed (JSON) | 528 m/s at about 67.8 s | SOFT.md: 280 m/s is "sharp" | **FAIL** (B1) |
| Pops or frame-to-frame jumps in the crane | none (largest change in the difference series 1.02) | none | PASS |
| Brightness rate in the crane | −18.3% within 1 s at 65.5 s; no flash | under 10% per second | marginal (B1) |
| Cuts | 39.73 s +4.2%, matched; 71.63 s −8.4%, unmatched; 129.03 s +2.6%, matched on the stream; 141.60 s +7.8%, position-matched | ≤ 10% and shared | **FAIL** at 71.63 s (match; B2) |
| Frames over 8 per frame | 306 (r11: 321; r4: 312) | — | info |
| Near-freeze | 0 to 4.7 s, 122.5 to 125.6 s, 149.4 to 155.5 s (intended) | listed | PASS |
| Black gaps | none | ≤ 0.5 s | PASS |

**What changed between r11 and r12** (pixel difference, `data/x11_12.npy`): 64.5 to 71.6 s, 86.6 to 92.2 s, 129.0 to 132.9 s (tiny), 136.3 to 140.7 s (tiny) and 141.3 to 141.6 s. Every other frame is identical to r11.

---

## 6. Per-shot smell table

| Shot | Time | Smells |
|---|---|---|
| Hook | 0 to 8.6 s | mostly empty frame 0 to 4.7 s (note 4) |
| Tiles, month flock, Google | 8.6 to 20 s | arbitrary fast pull-back at 12.9 to 14.5 s (note 1); small labels (note 6) |
| People's text, cube, band | 20 to 36 s | streaky band (note 3) |
| Streams into windows | 36 to 54 s | none (the film's best stretch) |
| Lift-out, electricity, one stream | 54 to 64.6 s | box city, bolt, fast move at 58 to 60 s (B3, note 2) |
| Crane, hands and minds | 64.6 to 71.6 s | fastest move with a look-at swing, character out of frame, caption read in motion, box-city aerial, pale-grid old district (B1, B3) |
| Year count to 2017 | 71.6 to 77 s | unmatched cut (B2); flat walls (B3); paper glow (note 7) |
| 2017 page | 77 to 113 s | one sentence per page, the room never established, text over text at 87.6 s, whip page turns (B4, B6, note 9) |
| Transformer, ChatGPT, out the window | 113 to 129 s | empty dark lower half at 128.8 s (B3) |
| Series stages on the river | 129 to 136.6 s | flat grey aerial (B3) |
| Three phrases | 136.6 to 141.6 s | a list on a flat grid; a 0.15 s text exit (B5) |
| Sky, question, end card | 141.6 to 155.5 s | small "Next" line at phone width (note 6) |

---

## 7. Reconciliation with the person's notes

| # | Note | Status | Evidence |
|---|---|---|---|
| 1a | Soft, not sharp (look) | **open** | Soft: the dusk, lifted blacks, round motes, serif text, and the held aerial at 69.9 to 71.1 s. Still sharp: the 13.8 per frame crane at 528 m/s (B1), the 13.5 pull-back, the bolt, the box city (B3), the whip page turns, and the 0.15 s text exit (B5) |
| 1b | Softer transcript; arc of fact → what's happening → what it could mean → how it started → invitation | **resolved** (script v4, unchanged) | `wt/plan/script-v4.txt`; 142 to 155 s ends on Section Zero's question |
| 2 | No randomness; a swarm stays a swarm, a stream stays a stream; directions follow meaning | **mostly resolved** | Flocks for amounts (8 to 36 s), lanes for work (36 to 64 s), the river runs west to east for time (129 to 141 s). Open: the crane's look-at swing reads as an accident, not a choice, and the stream leaves the frame mid-move (B1) |
| 3a | Story and scene structure | **mostly resolved** | Four acts in four places, with one character (the honey mote). Act 3 is still told page by page (B4) |
| 3b | Visual grammar and planned choreography | **partly resolved** | The grammar is written in `video.json`. The crane still breaks "hold while text is read" and the camera-speed rule (B1). The page turns are whips (note 9) |
| 3c | Crude, predictable motion with hard regions | **mostly resolved** for the swarms | Band and bolt open (notes 2 and 3) |
| 3d | Screenshot self-review | **open** | The builder's QA passed a 4-frame text overlap in the very stretch it changed (B6), and described two humps of image motion as one smooth curve (B1) |
| 3e | Unnatural narration pacing | **resolved for sped/slowed takes**; the pace is brisk | One take. 3.2 to 4.3 words per second against SOFT's 2.5 to 2.8 (note 5). Listen pending |
| 3f | Feels dated | **open** | B3 |
| 3g | Weak, sparse animation; weak visual storytelling; thin story arc | **partly resolved** | Act 1 to the windows is rich. Act 3 is sparse (B4), and so is the close (B5) |
| 4a | Style, personality, depth | **partly resolved** | The windows, the 2017 paper and the ending have it; the city does not (B3) |
| 4b | Research-backed; nothing objectively incorrect | **facts resolved** (section 9). **Not resolved** in the picture | The 87.6 s overlap (B6) is objectively wrong |
| 4c | Not PowerPoint | **open (narrower)** | B4, B5 |

---

## 8. Craft scores, side by side

| Category | Weight | r4 | r11 | r12 | Weakest shot in r12 |
|---|---|---|---|---|---|
| Direction | 0.25 | 1 | 3 | 3 | Act 3, page by page (77 to 113 s) |
| Motion craft | 0.20 | 1 | 2 | 2 | crane, 64.8 to 66.6 s (13.8 per frame, 528 m/s) |
| Visual assets and depth | 0.20 | 2 | 2 | 2 | box-city aerial, 66 to 71 s |
| Transitions | 0.15 | 1 | 2 | 2 | 71.63 s, unmatched (28.7) |
| Legibility | 0.10 | 2 | 3 | 3 | phone-width labels; the 87.6 s overlap |
| Audio and narration | 0.10 | 1 | 3 | 3 | brisk pace; listen pending |
| Weighted mean | | 1.30 | 2.45 | 2.45 | |
| Score, 100 × (m/5)^1.5 | | **13** | **34** (estimate about 33) | **34** | |

**Estimate for round 12: about 35 (30 to 40).**
- **Sensitivity:** with half points for what round 12 fixed (motion 2.5 for the flash and pop removed, transitions 2.5 for the −8% cut), the mean is 2.625 and the score **38**. With B6 counted against legibility (2.5), it is about 37.
- **Why the score barely moves:** the person scores impressions. What changed sits in about 12 s of a 155 s film, and the three things he named most often, "dated", "PowerPoint" and "sharp", are carried by the city (B3), Act 3 (B4) and the camera (B1). All three are still on screen.

**The single change that would raise the score most:** settle B3 with painted plates and re-block the middle minute (57 to 76 s) in that city as one slow, high move. That removes "dated" from about 34 s of the film. It also removes most of B1 by construction: a push across plates cannot swing its look-at or fly at 500 m/s. That is about +8 to +10. Next is re-blocking Act 3 in the room (B4), about +4 to +6.

---

## 9. Fact check

Checked against `wt/plan/facts.md` without browsing. Everything on screen and in the narration agrees:
- **The month:** 3.2 quadrillion a month, "by its own count".
- **Growth:** more than 300× since May 2024 (9.7T; ratio about 330).
- **Public text:** about 300T tokens of usable public text, shown as "an estimate", giving "more than 10×" (10.7).
- **Tokenizer:** ham/bur/ger, labelled "split as in OpenAI's own example".
- **The Moon:** "About 384,400 km on average".
- **Spanish:** "¿Dónde está la estación de tren?".
- **The 2017 paper:**
  - title, all eight authors' names spelled correctly
  - the abstract text on the title page matches the arXiv abstract (checked at 89.5 s, the stretch that changed in round 12)
  - "Die Katze saß auf der Matte." and "Le chat était assis sur le tapis."
  - translation scores 28.4 ("a new record") and 41.8 ("a new single-model record")
  - "two stacks of six layers, as in the 2017 paper"
- **ChatGPT:** GPT = Generative Pre-trained Transformer.
- **Illustrations:** the attention arcs are labelled as an illustration.
- **The year counter:** 2026 → 2024 → 2023 → 2022 → 2019 → 2017. It is a count, not a claim.

Not independently confirmable here: the May 2026 keynote figure itself, which `facts.md` cites with a quote. No fact errors were found. The end-card chapter label is a naming question, not a fact (note 8).

---

## 10. Audio

- **Unchanged:** byte-identical to r11 and r10 (stream MD5 aadc1d9f9381bc611cf68f221be288c5), and the mix report is identical (`/home/claude/q4/render/r12-review.mix.report.json`).
- **Delivery:** −14.1 LUFS integrated, −1.2 dBTP.
- **Balance:** voice minus music has per-line medians of 27.7 to 30.8 dB. The lowest single frame is 12.7 dB on "howmuch", a momentary dip, with the line median at 29.0.
- **Effects and bed:** no effects and no noise bed.
- **Pace:** above SOFT's target (note 5).
- **The human listen is still pending:** I cannot listen. A phone-speaker and headphone listen is needed for the pace, the music's breath between lines, and the 99.2 to 100.2 s silence.

---

## 11. Evidence (all under /home/claude/q4/r12-review/)

- **Contact sheets** (1 fps, 480x270): `sheet/s01..s06.png`. Every frame was read.
- **Strips at 10 fps:**
  - `strips/r12_64.4.png` and `strips/r12_67.8.png`: the crane, 64.4 to 71.2 s.
  - `strips/r12_70.9.png`: the cut at 71.63 s.
  - `strips/r12_140.6.png`: the close and its cut.
- **Strips at slower rates:** `strips/r12_86.4.png` (Act 3 step-back, 5 fps) and `strips/r12_128.6.png` (river start and dash removal, 2.5 fps).
- **Strips at 30 fps (page changes):** `strips/r12_87.4_30fps.png` (B6), `r12_91.8_30fps.png`, `r12_96.9_30fps.png`, `r12_101.1_30fps.png`, `r12_106.1_30fps.png`, `r12_111.3_30fps.png`, `r12_115.6_30fps.png`.
- **Full frames** (`full/t*.png`):
  - transitions, 0.2 s either side: 39.533/39.933, 71.433/71.6/71.633/71.833, 128.833/129.233, 141.4/141.567/141.6/141.8
  - the busiest moment of each shot: 7.0, 10.5, 15.5, 24.0, 25.5, 30.5, 37.5, 52.0, 58.5, 62.0, 65.4, 66.0, 67.5, 70.5, 74.0, 76.5, 80.0, 87.633, 87.733, 89.5, 91.933, 92.0, 92.033, 98.5, 107.0, 111.5, 112.0, 115.5, 119.0, 123.0, 127.0, 130.5, 131.0, 134.0, 138.5, 145.0, 152.0
  - `full/r11_t87.633.png`: the same overlap in r11
- **Grids:** `grids/cuts_pairs.png`, `grids/busiest.png`, `grids/act3_flips_crane.png`, `grids/overlap_87.6_r11_vs_r12.png`.
- **Phone width:** `phone/phone_sheet.png` (390 px).
- **Data:**
  - `data/r12/diff.npy`, `mean.npy`, `w250.npy`, `w235.npy`, `diffsec.txt`: per-frame and per-second motion and brightness.
  - `data/x11_12.npy`: the r11 vs r12 pixel difference.
  - `data/crane_speed.txt`: camera speed from the `world.json` keys.
  - `data/ebur_r12.txt`: loudness.
- **Scripts:** `bin/sheet.sh`, `bin/strip.sh`, `bin/frames.sh`, `bin/measure.py`, `bin/contrast.py` (from round 11), and `bin/xdiff.py`.
- **Calibration source:** `/home/claude/q4/r11-review/r4/sheet/s01..s06.png` and `/home/claude/q4/r11-review/r11-gate-review.md` section 1.
