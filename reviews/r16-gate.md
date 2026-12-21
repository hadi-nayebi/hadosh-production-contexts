# r16 gate review: "3.2 quadrillion tokens" (render /home/claude/q4/render/r16-review.mp4, 2:37.0, 1920x1080, 30 fps)

**Verdict: DON'T DELIVER.** Nine blockers (B1 to B9 below). Three craft categories sit at 2 (motion, assets, transitions), which blocks delivery by the gate's own rule.

**Calibrated estimate of the person's score: about 35/100 (likely range 31 to 40).** Round 15 on the recalibrated rubric is 29, against his 30.

**Key check (his round 15 note):** 33% of narration time is WEAK or RANDOM: 31% WEAK, 3% RANDOM. 67% is TIED. That is out of 121.3 s of spoken phrases, measured beat by beat at 10 fps. He judged round 15 at "more than 50% random". The tie rate is the round's real gain. What is still weak is concentrated in the film's thesis, from the electron stream to cognitive power (62 to 83 s, his own words), and in the series close (128 to 142 s).

**Reviewer and method.**
- Reviewed by an independent agent that did not build this video.
- Skills followed: video-review-gate, motion-graphics-explainer and explainer-audio-mix.
- Nothing in /home/claude/q4/wt was changed, and render.mjs was not run. Every frame comes from the delivered MP4.
- The builder's text QA (/home/claude/q4/r16/text-r16.json, 314 samples at 0.5 s) finished during this review and was read, not re-run.
- All files are under /home/claude/q4/r16-review/.

---

## 1. Calibration (done first)

### Rubric

The same rubric as rounds 11 to 15:
- Six categories, each scored 0 to 5: direction 0.25, motion craft 0.20, visual assets and depth 0.20, transitions 0.15, legibility 0.10, audio and narration 0.10.
- Score = 100 × (weighted mean / 5)^1.5.
- Any category at 2 or below blocks delivery.

### Re-check on r4

`r11-review/r4/sheet/s01..s06.png` show a navy void with a noise floor, plastic tiles, one unrelated prop per line, a slab-tear stream and IBM Plex labels. I agree with the r4 scores (1, 1, 2, 1, 2, 1). The mean is 1.30, which gives **13**, still under his "below 20". The rubric holds.

### Where I disagree with the round 15 reviewer

The round 15 reviewer scored round 15 at 39 (3, 3, 2, 2, 3, 3). He scored it **30**. His note says why the gap exists, and in which categories:
- **Direction:** "more than 50% random; the motion graphics don't complement the transcript." That is the one-idea-per-beat test, so direction is **2**, not 3.
- **Audio and narration:** "the transcript is degrading." The narration is scored in this category, so it is **2**, not 3.
- **Motion craft:** the round 15 review gave 3 while listing three swarm-grammar faults. I score it **2.5**.

Recalibrated round 15 is 2, 2.5, 2, 2, 3, 2. The mean is 2.20, which gives **29**, matching his 30. Round 16 is scored on the same reading.

**Caution, unchanged from earlier rounds:** the rubric rewards removing failures more than it rewards reaching his bar. A score in the mid-30s means "clearly better than r4", not "close".

---

## 2. Beat by beat: what is on screen while each phrase is said

- **Method:** 10 fps strips (5 fps for the long beats) in `strips/`, the 1 fps contact sheets in `sheet/s00..s09.png`, and word onsets from `cues.json` converted to film time (`words.json`).
- **Audio timing:** silence detection on the MP4 confirms the audio is aligned to the cues within about 0.1 s (`data/silence.txt`).
- **Tally:** `data/beats_tally.txt`.

| # | Phrase (film time) | On screen | Verdict |
|---|---|---|---|
| 1 | Did you know? (1.8–2.6) | one honey mote, still | TIED |
| 2 | Three point two quadrillion tokens (3.1–5.0) | the mote splits into an even spiral disc on "Three". The number is written on "quadrillion", but by an **upward fountain spray** (3.9–4.9) | TIED (motion note) |
| 3 | are processed every month (5.2–6.3) | the disc turns, camera still | TIED |
| 4a | A token is a small piece of text: (6.9–8.9) | the camera pushes and **the number warps and smears** (7.0–8.5); no token is shown until 9.3 | WEAK |
| 4b | a short word, or part of a longer one (9.3–11.4) | tiles "a short word" on the words; "hamburger" splits into ham/bur/ger | TIED |
| 5 | And that is Google alone, by Google's own count (12.0–14.8) | the tiles fade at 13.0; the swarm balls up fast (13–14.6, 5.9 per frame); "Google · one month" arrives at **14.7**, after the line, against "Google" at 12.6 | WEAK |
| 6 | grew by more than three hundred times in two years (15.4–19.2) | the May 2024 swarm flies right with a date ticker while the month swells; "more than 300×" lands on "three hundred times" | TIED |
| 7a | To understand the scale, consider this: (19.8–21.6) | the camera tilts down to an empty aerial | WEAK |
| 7b | the usable public text written by people (22.2–24.1) | real lines of people's writing appear across the city ("Dear Maria, thank you!", a recipe, a headline, a forum post), with the caption | TIED |
| 8 | is estimated at three hundred trillion tokens (24.5–26.7) | the lines fade into a cream grain body; "≈ 300 trillion tokens (an estimate)" lands on the number | TIED |
| 9 | That's about a tenth of Google's monthly volume (27.3–29.4) | a whip tilt. The amber swarm **bursts through the frame** (peak frame difference 17.4, brightness 68 → 96), and the cream body becomes a **white wireframe slab** under the cube. The cube is not ruled into ten slabs | WEAK |
| 10 | Let me say that again (30.0–31.0) | hold | TIED |
| 11a | Every month, Google alone processes (31.9–34.2) | **frozen** (frame difference 0.05 for 29.0–34.4); the stale "about a tenth" caption stays on | WEAK |
| 11b | more than ten times the estimated … people (34.3–38.4) | "more than 10× that, every month"; the tenth slab steps up through the cube (one tenth at a time); no count | TIED |
| 12 | The same words, passing through again and again (38.9–41.3) | the slab carries "Dear Maria, thank you!" up through the cube, twice | TIED |
| 13 | every token of it goes to work (42.6–45.6) | the month drains into streams down into the city | TIED |
| 14 | A search comes back as a written answer (46.3–48.2) | shop 1: question typed, amber answer | TIED |
| 15 | A voice becomes text; a long document, a summary (48.8–52.1) | shops 2 and 3 | TIED |
| 16 | Millions of hours of speech become text (52.7–54.9) | pull-back: window after window turns a waveform into a line | TIED (icons on a flat wall) |
| 17 | Billions of searches are answered in written words (55.6–58.2) | the same wall: static dashes for 1.6 s, then they grow into paragraphs at 57.2. No search is shown, and the answers are **cream, not amber** (the grammar says machine writing is amber) | WEAK |
| 18 | Words written in one language are read in another (58.9–61.6) | shop 4: Spanish under the English | TIED |
| 19 | If the electron stream was a general form of energy (62.2–64.6) | his caption is on time, but the picture is the **amber token stream** rising up the facade. The cold current appears only at **64.5**, as one short white bar | WEAK |
| 20 | the token stream is a general form of intelligence (65.1–67.7) | the amber stream drops into the avenue beside the white bar; caption | TIED |
| 21 | So humanity, with its machines, is now processing language at this scale (68.5–73.8) | a generic crane up. The electron current **fades out at 69.7**; there is one ribbon and no windows being fed | WEAK |
| 22 | Think about it (74.4–75.0) | the camera stops | TIED |
| 23 | If the industrial revolution multiplied humanity's physical power (75.9–79.2) | the unchanged aerial of the token stream; only a caption, on "physical power" (78.35). There is **nothing industrial**, which is his round 2 P17 note and his "cognitive revolution" note | RANDOM |
| 24 | this could be the start of an era … cognitive power (79.6–83.4) | the same static aerial; "cognitive power" lands on cue (82.6); the city's windows change everywhere, not as amber spreading east (`full/diff79_83.png`) | WEAK |
| 25 | What set this in motion? … twenty seventeen (84.7–88.9) | the year counter runs down the street, 2026 → 2017 | TIED |
| 26 | Attention Is All You Need (89.5–90.5) | the title page | TIED |
| 27 | By then … a holy grail (91.1–96.7) | "The cat sat on the mat. in French: ____" (and a jump cut at 95.47, B3) | TIED |
| 28 | Learning to predict the next word … (97.4–101.0) | "Once upon a time" → "time" (then **frozen** 98.83–101.87, B3) | TIED |
| 29 | So a team at Google built … attention (101.6–104.4) | the title page returns; "Attention" lights on the word | TIED |
| 30 | It could learn which earlier words mattered … (105.0–109.9) | attention arcs, "there" predicted | TIED |
| 31 | Try it … dock … horse … post (110.6–118.0) | boat/dock, then horse/post, each on its word | TIED |
| 33a | The Transformer was born (118.7–120.0) | "Transformer" label (over old text for 6 frames, B6) | TIED |
| 33b | a model of language that could learn from vast collections of text (120.5–123.7) | a blank page fills half the frame; static dotted stacks (frame difference 0.2); **no text flows in** | WEAK |
| 34 | The T in ChatGPT stands for Transformer (124.3–127.4) | "ChatGPT", then "Generative Pre-trained Transformer" lands on "Transformer"; the entrance is broken (B5) | TIED |
| 35a | In this series, we will learn how one ability grew into another (128.7–131.6) | a pull-back from the window; a dotted line runs along a wall | WEAK |
| 35b | how predicting the next word became (132.5–134.4) | "predicting the next word · 2017" at the west end of the river | TIED |
| 35c | agentic systems doing jobs (134.5–136.1) | the caption is on cue, but the stream ends in a **sparkler fan** over a blank grey grid; no windows, no jobs | WEAK |
| 36 | We will trace how it matured from 2017 to today (136.7–139.5) | a near-static river; "2017" is long gone; "today" lands on cue | WEAK |
| 37a | and build an intuitive understanding of it (140.0–141.8) | nothing new | WEAK |
| 37b | how to use it, and how to live through it (142.2–144.0) | his two phrases, on cue | TIED |
| 38 | And we'll begin with a simple question … keep its meaning? (144.5–151.1) | the sky and one mote; the question written word by word; a "word" tile; no numbers | TIED |

**Totals:** TIED 80.7 s (67%), WEAK 37.3 s (31%), RANDOM 3.3 s (3%). **WEAK or RANDOM: 33%.**

---

## 3. Blockers, each with the exact fix

### B1. The thesis has no picture: physical power and cognitive power (75.9 to 83.4 s)

**What happens**
- For 7.5 s the screen holds a static aerial of the token stream (frame difference 0.35 to 0.40) with two captions.
- There are no industrial symbols and no cognitive-revolution image. He asked for exactly this on Nov 28 (P17: "symbols that associate with Industrial Revolution … symbols that would indicate a cognitive revolution"), and named "the cognitive revolution" again on Dec 20.
- Evidence: `strips/b23_minds.png`, `full/f83.2.png`, `full/diff79_83.png`.

**Fix**
- In `units/a2.json` beats 23 and 24 (the "physical power" and "cognitive power" caption nodes) and `units/world.json` (the west and east districts), build what BEATS-r16 already specifies:
  - From "industrial" (76.1 s): a west district of chimneys, mills and machines, lit by the cold current.
  - From "era" (80.9 s): the east district lighting window by window with amber writing, spreading east, finished by "cognitive power" (83.1 s).
- Hold the camera still.

### B2. The electron stream is shown as the token stream (62.2 to 64.6 s), and the current dies at 69.7 s

**What happens**
- The cold current enters only on "energy" (64.5 s), as one short bar.
- It fades out during "So humanity … at this scale".
- Evidence: `strips/b19_power.png`, `strips/b21_humanity.png`.

**Fix** (in `units/a2.json`)
- Start the electron-current population on "electron" (62.5 s). Run it from the power station along the avenue's wires and lamps into the streets.
- Hold the amber token stream back until "token" (65.3 s).
- Keep both streams lit through "scale" (73.8 s), with every window fed.

### B3. Act 3: a jump cut, a double sheet, and a 3 s freeze

**What happens**
- **95.467 s:** an unmotivated jump cut on a static page (frame difference 16.6, +8%), mid-sentence. After it, a pale second sheet shows above the page's top edge (95.47 to 95.7 s). This is round 15's B8 residue.
- **98.83 to 101.87 s:** 3.07 s of byte-identical frames. The room's dust and every other layer stop, across "offered a way into the patterns of language".
- Evidence: `full/g95_100.png`, `strips/cut95.png`, `trans/transitions.png`, `data/fd16.npy`.

**Fix**
- In `units/a3.json`, replace the cut near @hope "had" with an eased push, or keep one framing.
- Find the node or hold that pauses the engine clock over 98.8 to 101.9 s, and keep the ambient layer running.
- Hide or remove the rendered sheet in `tools/blender/room2017.py` wherever the `page17_*` plates draw.

### B4. "A tenth" arrives as a blast (26.8 to 28.6 s), then a dead hold (29.0 to 34.4 s)

**What happens**
- A whip tilt, then the amber swarm explodes across the frame.
  - The frame difference peaks at **17.4**, the fastest move in the film.
  - Brightness jumps +40%.
- The cream "people's text" turns into a white wireframe slab.
- That is followed by 5.4 s frozen, with the stale "about a tenth" caption still on through "Every month, Google alone processes".
- Evidence: `strips/b09_tenth.png`, `strips/b11_tenfold.png`, `data/persec.txt`.

**Fix** (in `units/a1.json`, beats 9 to 11)
- Hold the camera wide enough to show both bodies.
- Let the amber cube stand beside the cream body, ruled into ten amber slabs.
- Fly the cream grains into one slab, keeping them cream, at 6 per frame or less.
- Keep the cube's slow loop running through 29 to 34 s.
- Drop "about a tenth" at "Every" (31.9 s).

### B5. The ChatGPT entrance (125.0 to 125.9 s)

**What happens**
- The word enters at **2,661 px** (125.0 s) and **360 px** (125.5 s), cropped off the top-left and outside title-safe, with a dark shadow over the room. This comes from the builder's own QA, `r16/text-r16.json`.
- Brightness falls from 135 to 92 over 1 s.
- Evidence: `trans/transitions.png` (row 4), `full/g118_125.png`, `strips/b34_tee.png`.

**Fix:** in the `tee` caption node (`units/a3.json`/`a4.json`), pin "ChatGPT" in screen space at its final size, and fade it in once the camera has cleared the window (about 126.0 s).

### B6. Text crossed or overlapped

| Time | What happens | Evidence |
|---|---|---|
| 118.73 to 118.93 s | "Transformer" is drawn over "an illustration · a thicker line" (6 frames) | `strips/tt118.png` |
| 83.2 s | dotted threads cross "cognitive power" | `full/crop_cog.png` |
| 136.5 s | spark rays cross "agentic systems doing jobs" | `full/f136.5.png` |
| 143.3 s | spark rays cross "how to live through it" | `full/f143.3.png` |

**Fix**
- In `units/a3.json`, clear the old page text before the label enters.
- In `units/a2.json`/`a4.json`, route threads and rays outside the caption boxes, or move the captions.

### B7. The ending river reads as fireworks (134.6 to 144.6 s)

**What happens**
- The "sixteen streams into windows" render as a radial sparkler fan on a blank grey grid.
- No windows are visible, so "agentic systems doing jobs" has no jobs.
- This is round 15's B10 "sparkler" fault, moved to the ending.
- Evidence: `full/f136.5.png`, `strips/b35_series.png`.

**Fix** (in the `units/a4.json` river split)
- Release the streams along the river's tangent and curve each one down into a lit window. Reuse the Act 2 shop windows, so "jobs" points back to the jobs already shown.
- Give the top-down city lit windows.

### B8. Contrast fail: "two stacks of six layers, as in the 2017 paper" (119.8 to 124.4 s)

**What happens:** dark brown (71,55,40) on a lavender room (134,116,114) measures **2.6:1**, against a 4.5:1 minimum. Evidence: `full/f122.8.png`.

**Fix:** set the caption to cream with the dark halo the other captions use (the caption node in `units/a3.json`).

### B9. The cut at 84.10 s (round 15's B2, partly fixed)

**What happens**
- Brightness steps **+12%** (68.4 → 76.8), against a 10% limit.
- The frame difference is 14.4, which passes (limit 15). Round 15 was +27% and 22.3.
- The stream still changes form, from a ribbon of 3 to 4 threads to a dotted arch.
- Evidence: `strips/cut84.png`, `trans/transitions.png` (row 2).

**Fix** (in `units/world.json`)
- Lower the street river's opening level by about 3%, or lift the aerial's last 0.3 s.
- Keep the ribbon's threads across the cut and let them gather into the arch over 0.5 s.

---

## 4. Notes (each costs score; none blocks alone)

1. **Motion is busier than round 15.**
   - Frames with a frame difference over 8: **146** (round 15: 11; r4: 312).
   - The peaks are 27 to 28.6 s (B4), the shop pans (46, 48, 50, 57, 58 s at 10 to 12 per frame), 13 s (the pull-back, 8.2) and 125 s (B5).
2. **The birth.**
   - The number still rises as a fountain spray (3.9 to 4.9 s).
   - It still smears on the 7.0 to 8.5 s push. This is round 15's B10, half open.
3. **Date ticker.**
   - It runs May 2024, Aug 2024, Nov 2024, Feb 2025, May 2025, **Nov 2025, 2026**. It skips Aug 2025, although its "why" says "quarter by quarter".
   - The end label has no month, but the source date is May 2026.
   - The swarm's size at the in-between dates is not sourced in `plan/facts.md`.
   - Fix in `units/a1.json` (lines 75 to 255).
4. **Figure and ground on the aerial (68 to 84 s).**
   - The lit-window speckle is cream, blocky and at the same value as the stream's threads.
   - The "writing" shot (22 to 26 s) uses cream windows behind cream lines.
5. **People's writing.**
   - It is typed Lora, not handwriting.
   - It does not visibly rise from windows.
   - The cream body is a spiky burst, not a stack of pages or a cube.
6. **Act 3's page** still stands on its edge like a sign, taller than the lamp. That is round 15's B4 scale fault, unchanged.
7. **Secondary text size.** "in French:" is 35.5 px and "an illustration · a thicker line…" is 45.7 px. Both are under the 48 px minimum (builder QA).
8. **"predicting the next word"** is cropped by the left edge while still visible (134.0 to 134.4 s, builder QA).
9. **"Think about it".** In round 2 he praised the silence effect here and asked to keep it, only shorter. There is now no effect and the bed continues at about −45 dB. Decide this once in `plan/decisions.md`; `plan/SOFT.md` still says "Think about it" was removed.
10. **End card.** "Next · Chapter 0: …" still conflicts with memory's "this film is Chapter 0, followed by Chapter 1". The naming is unsettled since round 15 (note 9 there).
11. **The electron and token captions** sit at the top-left. They stay in frame (his round 2 P14 asked for this), but they are not centred as he suggested.

---

## 5. Measured checks

| Check | Measured | Limit | Result |
|---|---|---|---|
| Integrated loudness | −14.7 LUFS (`data/ebur_r16.txt`); builder −14.64 | −14 | PASS (0.7 LU low, inside ±1) |
| True peak | −1.2 dBTP | ≤ −1 | PASS |
| Loudness range | 3.7 LU | — | info |
| Voice − music, per line | builder `render/r16/mix.report.json`: 24.7 to 31.9 dB, median 29.8 (lowest: "tee" 24.7) | ≥ 20 | PASS (builder's stems; not re-measured, since the MP4 has no stems) |
| Effects; noise bed | none; none | — | PASS |
| Narration pace | 2.76 words per second overall; lines 2.2 to 5.0 (short lines fastest) | SOFT 2.5–2.8 | PASS |
| Text size (builder QA) | smallest "in French:" 35.5 px; "an illustration…" 45.7 px | 48 px secondary | FAIL (note 7) |
| Title-safe | ChatGPT at 2,661 and 360 px (125.0, 125.5 s); "predicting…" at 134 s; window texts during pans (49–51, 111 s) | 90% | FAIL (B5) |
| Contrast | stacks caption 2.6:1 | 4.5:1 | FAIL (B8) |
| Text overlap and crossing | 118.73–118.93 s; 83.2, 136.5, 143.3 s | none | FAIL (B6) |
| Cuts | 45.37 s: +8%, difference 14.3, matched on the streams. 84.10 s: +12%, 14.4 (B9). 95.47 s: +8%, 16.6, an unmotivated jump cut (B3). 131.77 s: +2%, 6.5. 144.63 s: −4%, 5.0 | ≤ 10%, shared element | 2 FAIL |
| Frozen stretches | **98.83–101.87 s (3.07 s, identical frames)**; 29.0–34.4 s near-frozen (0.05) | listed intended holds only | FAIL (B3, B4) |
| Old backdrop pops at 89.00 and 107.00 s | none detected | none | FIXED |
| Black gaps | none | ≤ 0.5 s | PASS |

**Human listen: pending.** I can't listen. The take was synthesised per sentence (Chatterbox, base seed plus sentence index) and force-aligned to `plan/script-v6.txt`, with "read" respelled as "red". Its word list is therefore the script by construction. Only a listen can confirm that the voice said those words, and how it sounds.

---

## 6. Per-shot smell table

| Shot | Time | Smells |
|---|---|---|
| Birth | 0–8.6 s | fountain spray; number smear on the push |
| Tiles | 8.6–13 s | clean |
| Google body, growth | 13–19.5 s | fast pull-back (13 s); late label |
| People's writing | 19.5–27 s | 1.6 s empty aerial; cream-on-cream windows; spiky cream burst |
| Tenth and ten times | 27–42 s | burst (B4); 5.4 s freeze; white wireframe slab (sharp, unchanged since round 15) |
| Streams into the windows | 42–52 s | none, still the best stretch |
| Millions and billions | 52–58 s | repeated icons on a flat wall; answers in the wrong colour |
| Electron and token streams, crane | 62–75 s | the current is late and one bar, then dies (B2) |
| Physical and cognitive power | 75–84 s | static after a fade; captions only (B1); speckle |
| Street to 2017 | 84–89 s | +12% cut (B9); half-empty road |
| Study, pages | 89–118 s | page scale; jump cut and double sheet; 3 s freeze (B3) |
| Transformer, ChatGPT | 118–128 s | text over text; blank half frame; static stacks; giant cropped word (B5, B6, B8) |
| River | 128–144.6 s | blank grey grid; sparkler fan; rays across text (B6, B7) |
| Question and end card | 144.6–157 s | clean |

---

## 7. Reconciliation with the person's notes

| # | Note | Status | Evidence |
|---|---|---|---|
| 0a | Dec 20: transcript degrading; his wording dropped | **resolved (listen pending)** | `plan/script-v6.txt` holds 100% of his words in order, plus four additions (412 words, +19.4%). The take is aligned to it. "the electron stream", "the token stream", "industrial revolution … cognitive power", "holy grail", "patterns of language", "Let me say that again", "Millions … Billions", "from twenty seventeen to today", "live through it" are all heard and timed in `cues.json`. None of the additions weakens a line. |
| 0b | Dec 20: "the cognitive revolution" | **words resolved; picture open** | The words are spoken and captioned (78.35, 82.6 s). The cognitive-revolution image he asked for (P17, Nov 28) is not built (B1). |
| 0c | Dec 20: "human written text … the animation is just random" | **resolved** | 22.8–24.8 s: real lines of people's writing on "written by people" (`full/f24.2.png`) |
| 0d | Dec 20: more than 50% random | **partly resolved** | 33% WEAK or RANDOM (3% RANDOM), concentrated at 62–84 s and 128–142 s |
| 0e | Dec 20: aesthetics not above average | **open** | city speckle, flat icon wall, blank river grid, sign-sized page |
| 1a | Dec 19: figure and ground (the city is a quiet stage) | **partly resolved** | the veil is gone on the street (road darker than the buildings at 85.5 s, `full/f85.5.png`); the aerial speckle still competes (68–84 s) |
| 1b | Dec 19: swarm motion, density, dot count | **partly resolved** | the birth disc is even; fountain and smear remain; the burst at 27 s; the sparkler at 135 s |
| 1c | Dec 19: end question must not reveal the answer with numbers | **resolved** | 147–157 s |
| 1d | Dec 19: attention to detail | **open** | B3, B5, B6, B8, note 3 |
| 2a | Soft, not sharp | **partly resolved; regressed in motion** | 146 frames over 8 per frame (round 15: 11) |
| 2b | At most 1% randomness; swarm or stream per shot; directions follow meaning | **partly resolved** | west to east is kept (ticker, year counter, river). The fountain in a swarm shot and the sparkler fan break it. The answers are cream, not amber (beat 17). |
| 3 | Nothing objectively incorrect | **open** | B3 freeze, B5, B6, B8 |
| Nov 28 P6 | "Think about it" silence effect, keep it | **open / undecided** | note 9 |
| Nov 28 P14 | stream labels stay in frame | **answered** | in frame, top-left |

### Round 15 blockers in round 16

| r15 blocker | Status in round 16 |
|---|---|
| B8 (backdrop pops and double sheet) | **partly fixed.** No pops at 89 or 107 s. The double sheet is back at 95.5 s, with a new jump cut. |
| B9 (veil) | **mostly fixed.** |
| B2 (the cut) | **partly fixed.** It is now at 84.10 s: +12%, against round 15's +27%. |
| B3 (stage) | **partly fixed.** |
| B4 (Act 3) | **partly fixed.** Slides replace the whips, but the page scale is unchanged and there is a new freeze. |
| B10 (swarm grammar) | **partly fixed.** The birth disc is fixed. The fountain and smear remain, and the sparkler has moved to the river. |
| B5 (close) | **narrowed.** Two phrases in his words now, but "how to live through it" is visible about 1.7 s and crossed by rays. |

---

## 8. Craft scores, side by side

| Category | Weight | r4 | r15 as reviewed | r15 recalibrated | **r16** | Weakest shot in r16 |
|---|---|---|---|---|---|---|
| Direction | 0.25 | 1 | 3 | 2 | **3** | physical and cognitive power, 75.9–83.4 s (B1) |
| Motion craft | 0.20 | 1 | 3 | 2.5 | **2** | the burst at 27–28.6 s; the freeze at 98.8–101.9 s; the sparkler at 135 s |
| Visual assets and depth | 0.20 | 2 | 2 | 2 | **2** | blank river grid; icon wall; sign-sized page |
| Transitions | 0.15 | 1 | 2 | 2 | **2** | the jump cut at 95.47 s; the ChatGPT entrance at 125 s |
| Legibility | 0.10 | 2 | 3 | 3 | **3** | stacks caption at 2.6:1; rays over captions |
| Audio and narration | 0.10 | 1 | 3 | 2 | **3.5** | listen pending; "Think about it" has no effect |
| Weighted mean | | 1.30 | 2.65 | 2.20 | **2.50** | |
| Score, 100 × (m/5)^1.5 | | **13** | 39 | **29** (his 30) | **35** | |

- **Estimate: about 35 (31 to 40).** The transcript and the tie rate are real gains, and they answer his two loudest Dec 20 notes.
- New motion faults (B3, B4, B5) and the empty thesis section (B1) give some of that back.
- Motion, assets and transitions are all at 2, so the gate blocks delivery.
- **What would move the score most:** build B1 and B2. That is 21 s of his own thesis words, which currently play over a static aerial and the wrong stream. It is the stretch he will judge hardest after his "cognitive revolution" note.

---

## 9. Fact check (against plan/facts.md)

All narration and on-screen facts are correct:
- 3.2 quadrillion a month; Google, by its own count; more than 300× in two years
- about 300 trillion tokens, shown as an estimate; about a tenth, and more than 10×
- the hamburger split, credited to OpenAI's example; 384,400 km; the Spanish translation
- the 2017 paper, its eight authors and its abstract
- two stacks of six layers; GPT = Generative Pre-trained Transformer

Two open items:
- The date ticker's in-between dates and swarm sizes are not sourced (note 3).
- `plan/facts.md` still lists rows for the removed translation-score page and the v4 line "Much of it is the same text". Tidy it so the file matches the film.

---

## 10. Evidence (all under /home/claude/q4/r16-review/)

| Path | What it holds |
|---|---|
| `sheet/s00..s09.png` | 1 fps contact sheets, 480×270, 16 frames each, timecoded |
| `strips/b01_hook … b36_along.png` | 10 fps or 5 fps strips per beat |
| `strips/cut84.png`, `cut95.png`, `tt118.png`, `chat125.png` | strips of the cuts and faults |
| `trans/transitions.png` | ±0.2 s at every cut |
| `full/f24.2`, `f83.2`, `f85.5`, `f122.8`, `f136.5`, `f143.3.png` | full-size frames |
| `full/g95_100.png`, `full/g118_125.png` | full-size grids around B3 and B5 |
| `full/crop_cog.png`, `full/diff79_83.png` | crop and difference image for B1 and B6 |
| `data/fd16.npy` | per-frame brightness and frame difference |
| `data/persec.txt` | per-second motion and brightness |
| `data/ebur_r16.txt` | loudness |
| `data/silence.txt` | detected speech gaps |
| `data/beats_tally.txt` | the beat-by-beat tally |
| `words.json` | word onsets in film time |
