# r17 gate review: "3.2 quadrillion tokens" (render /home/claude/q4/render/r17-review.mp4, 2:37.0, 1920x1080, 30 fps)

**Verdict: DON'T DELIVER.** Five blockers (N1 to N5 below). Visual assets and depth is still at 2, which blocks delivery by the gate's own rule.

**Calibrated estimate of the person's score: about 39/100 (likely range 34 to 44).** The rubric gives 41. Round 16 scores 35 on it, and round 15 scores 29 (his 30).

**Key check (his round 15 note):** 22% of narration time is WEAK, 0% RANDOM, 78% TIED (122.5 s of spoken phrases, beat by beat at 10 fps). Round 16 was 31% WEAK, 3% RANDOM, 67% TIED. The thesis improved: "cognitive power" is now tied, and "physical power" moved from RANDOM to WEAK. What stays weak is concentrated in three places:
- the electron stream (62 to 65 s)
- the Transformer learning from text (120.5 to 123.7 s)
- the series close (128.7 to 141.8 s)

**Reviewer and method.**
- Reviewed by an independent agent that did not build this video.
- Skills followed: video-review-gate, motion-graphics-explainer and explainer-audio-mix.
- Nothing in /home/claude/q4/wt was changed. render.mjs was not run: every frame comes from the delivered MP4 through ffmpeg.
- The builder's text QA (`r17/text-r17.json`, `text-fix.json`, `text-fix2.json`) was checked with `tools/qa/text_check.py`, not regenerated.
- All files are under /home/claude/q4/r17-review/.

---

## 1. Calibration (done first)

**Rubric.** The same rubric as rounds 11 to 16:
- Direction 0.25, motion craft 0.20, visual assets and depth 0.20, transitions 0.15, legibility 0.10, audio and narration 0.10. Each category is scored 0 to 5.
- Score = 100 × (weighted mean / 5)^1.5.
- Any category at 2 or below blocks delivery.

**Re-check on r4.**
- `r11-review/r4/sheet/s03.png` (1:00 to 1:29) shows a lease clipboard, then a departure board, then a navy void with an "electricity" swarm, then an isometric diorama. That is one unrelated prop per line, with IBM Plex labels on a noise floor.
- I agree with the r4 scores (1, 1, 2, 1, 2, 1). The mean is 1.30, which gives **13**, under his "below 20". The rubric holds.

**Round 15 to 16 calibration.** I keep the round 16 reviewer's recalibration of round 15: 2, 2.5, 2, 2, 3, 2. The mean is 2.20, which gives **29** against his 30. His Dec 20 note ("more than 50% random", "transcript degrading") sits in direction and narration, so those categories carry it. Round 16 (3, 2, 2, 2, 3, 3.5) gives 35. I agree with that review's scores and use them unchanged.

**Caution, unchanged:** this rubric rewards removing failures more than reaching his bar. A score near 40 means "clearly better than round 15", not "close to above average".

---

## 2. Beat by beat: what is on screen while each phrase is said

**Method**
- Word onsets come from `cues.json` (the v6 take, unchanged since round 16). They are converted to film time in `words.json`.
- Silence detection on the r17 MP4 matches round 16 exactly (`data/silence.txt`), so the timings carry over.
- Strips are 10 fps (5 fps for long beats) in `strips/`. The 1 fps contact sheets are `sheet/s00..s09.png`.
- Tally: `data/beats_tally.txt` (script `data/beats_tally.py`).

| # | Phrase (film time, s) | On screen in r17 | r16 | **r17** |
|---|---|---|---|---|
| 1 | Did you know? (1.8–2.6) | one amber mote, still | T | **TIED** |
| 2 | Three point two quadrillion tokens (3.1–5.0) | The mote splits into an even disc on "Three", and the number is written by copies on "quadrillion". They still rise as an upward spray (4.0–4.8) | T | **TIED** (motion note) |
| 3 | are processed every month (5.2–6.3) | the disc turns, camera still | T | **TIED** |
| 4a | A token is a small piece of text: (6.9–8.9) | The camera pushes and the number warps and smears off the top (7.1–8.2). No token appears until 9.3 (`strips/b04a_token.png`) | W | **WEAK** (unchanged) |
| 4b | a short word, or part of a longer one (9.3–11.4) | tiles, then hamburger splits into ham/bur/ger | T | **TIED** |
| 5 | And that is Google alone, by Google's own count (12.0–14.8) | The swarm balls up; "Google · one month" lands at 14.7, after "Google" (12.55) | W | **WEAK** (unchanged) |
| 6 | grew by more than three hundred times in two years (15.4–19.2) | the May 2024 swarm steps right with the ticker; "more than 300×" on the words | T | **TIED** |
| 7a | To understand the scale, consider this: (19.8–21.6) | a tilt down to an empty aerial (`strips/b07a_scale.png`) | W | **WEAK** (unchanged) |
| 7b | the usable public text written by people (22.2–24.1) | real lines of people's writing over the city | T | **TIED** |
| 8 | is estimated at three hundred trillion tokens (24.5–26.7) | the lines gather into cream grains; "≈ 300 trillion tokens (an estimate)" | T | **TIED** |
| 9 | That's about a tenth of Google's monthly volume (27.3–29.4) | The amber cube slides in from the top (27.6–28.2), with a peak frame difference of 8.1 against 17.4 in round 16. The cream grains settle into one thin slab under it. "about a tenth" appears at 28.3 (`strips/b09_tenth.png`) | W | **TIED** (motion note) |
| 10 | Let me say that again (30.0–31.0) | hold; the cube drifts slowly | T | **TIED** |
| 11a | Every month, Google alone processes (31.9–34.2) | "about a tenth" leaves on "Every" (32.0). The cube of Google's month holds and drifts (frame difference 0.12–0.19, no longer frozen) | W | **TIED** |
| 11b | more than ten times … people (34.3–38.4) | "more than 10× that, every month"; the slab steps up through the cube | T | **TIED** |
| 12 | The same words, passing through again and again (38.9–41.3) | "Dear Maria, thank you!" passes through the cube again | T | **TIED** |
| 13 | every token of it goes to work (42.6–45.6) | the month drains into streams down into the city | T | **TIED** |
| 14 | A search comes back as a written answer (46.3–48.2) | shop 1 | T | **TIED** |
| 15 | A voice becomes text; a long document, a summary (48.8–52.1) | shops 2 and 3 | T | **TIED** |
| 16 | Millions of hours of speech become text (52.7–54.9) | pull-back: window after window turns a waveform into a line | T | **TIED** |
| 17 | Billions of searches are answered in written words (55.6–58.2) | The same wall: static dashes until 57.2, then paragraphs. No search is shown. The upper windows' answers are cream, not amber | W | **WEAK** (unchanged) |
| 18 | Words written in one language are read in another (58.9–61.6) | shop 4, Spanish under English | T | **TIED** |
| 19 | If the electron stream was a general form of energy (62.2–64.6) | The camera is still on shop 4's facade while "electron" is said (62.45). Four **bright amber token streams** climb the facade and **cross the caption** "the electron stream · energy" (63.3–64.4). The cold current enters only at 64.4, on "energy", as one white bar (`full/g62.png`, `full/g64.png`, `full/crop_electron64.png`) | W | **WEAK** (N1) |
| 20 | the token stream is a general form of intelligence (65.1–67.7) | the amber stream drops into the avenue beside the cold current; caption | T | **TIED** |
| 21a | So humanity, with its machines, (68.5–71.5) | a crane up over the city; current and ribbon side by side; nothing about humanity or machines | W | **WEAK** |
| 21b | is now processing language at this scale (71.5–73.8) | The city is wide in frame, with the current still lit (fixed). The ribbon's threads spread east into the streets | W | **TIED** |
| 22 | Think about it (74.4–75.0) | the camera stops; the current goes | T | **TIED** |
| 23 | If the industrial revolution multiplied humanity's physical power (75.9–79.2) | On "industrial" (76.1), a dotted cold silhouette of a factory with four chimneys lights on the far horizon (76.2–77.4). It is about 480×110 px, a quarter of the frame width, and no current feeds it. "physical power" lands on "physical" (78.4) and touches the silhouette's base (`full/crop_physical80.5.png`, `strips/b23_physical.png`) | **R** | **WEAK** (N2) |
| 24 | this could be the start of an era … cognitive power (79.6–83.4) | From "era" (80.9) the east district lights in amber, window cluster by window cluster, outward from the stream. "cognitive power" lands on "cognitive" (82.6). The camera holds (`full/g73_83.png`, `strips/b24_cognitive.png`) | W | **TIED** |
| 25 | What set this in motion? … twenty seventeen (84.7–88.9) | year counter 2026 → 2017 down the street, into the 2017 window | T | **TIED** |
| 26 | Attention Is All You Need (89.5–90.5) | title page | T | **TIED** |
| 27 | By then … a holy grail (91.1–96.7) | "The cat sat on the mat. in French: ____". **No jump cut** (frame difference under 0.6 through 95.5) | T | **TIED** |
| 28 | Learning to predict the next word … (97.4–101.0) | "Once upon a time"; slow drift, **no freeze** (0.3–0.5 per frame) | T | **TIED** |
| 29 | So a team at Google built … attention (101.6–104.4) | the title page drops over the sentence page (102.0–102.3); "Attention" lights | T | **TIED** (transition note) |
| 30 | It could learn which earlier words mattered … (105.0–109.9) | attention arcs, "there" | T | **TIED** |
| 31 | Try it … dock … horse … post (110.6–118.0) | boat/dock, horse/post, each on its word | T | **TIED** |
| 33a | The Transformer was born (118.7–120.0) | "Transformer" on the cleared page, with no old text under it (fixed) | T | **TIED** |
| 33b | a model of language that could learn from vast collections of text (120.5–123.7) | A blank page fills half the frame, and the dotted stacks are static (frame difference 0.2). The `corpus` motes are dust-sized; no text visibly flows in (`strips/b33_born.png`) | W | **WEAK** (unchanged) |
| 34 | The T in ChatGPT stands for Transformer (124.3–127.4) | An amber "T" on "T". "ChatGPT" at 104 px is screen-fixed, but it **fades in over the "Transformer" label** (124.8–125.0, `full/crop_chatgpt124.9.png`). Then "Generative Pre-trained Transformer" | T | **TIED** (N3) |
| 35a | In this series, we will learn how one ability grew into another (128.7–131.6) | a pull-back from the window; a dotted line runs along the wall | W | **WEAK** (unchanged) |
| 35b | how predicting the next word became (132.5–134.4) | a thin line runs east from 2017; "predicting the next word" | T | **TIED** |
| 35c | agentic systems doing jobs (134.5–136.1) | On "agentic", **dotted outlines of buildings** light in amber at the river's head, top right, at about a third of the width. They read as glitter, not windows with work in them. The caption sits under the line at the 2017 end, away from them (`full/crop_jobs135.png`) | W | **WEAK** (N4) |
| 36 | We will trace how it matured from 2017 to today (136.7–139.5) | "2017" stays on. One light runs the line west to east (137.7–139.0). "today" lands on "today" (139.2) (`strips/b36_trace.png`) | W | **TIED** |
| 37a | and build an intuitive understanding of it (140.0–141.8) | Nothing new; "2017" fades out | W | **WEAK** |
| 37b | how to use it, and how to live through it (142.2–144.0) | his two phrases on cue, above and below the line, not crossed | T | **TIED** |
| 38 | And we'll begin with a simple question … keep its meaning? (144.5–151.1) | sky, one mote, the question word by word, a "word" tile, no numbers | T | **TIED** |

**Totals:** TIED 95.1 s (**78%**), WEAK 27.4 s (**22%**), RANDOM 0 s (**0%**). **WEAK or RANDOM: 22%** (round 16: 33%).

---

## 3. Blockers, each with the exact fix

### N1. The electron stream is not on screen while it is named, and the token streams cross its caption (62.2 to 64.6 s; round 16 B2, half open)

**What happens**
- "electron" is said at 62.45. The camera is still on shop 4's facade.
- The current is switched on (`populations.electron.gain` is 0.5 from `@power.electron+0.3`), but its path along the avenue (y = 7) is out of frame and fades near the lens (`near` 14–30 m).
- It first shows at **64.4**, on "energy", as one white bar at the left edge. That is the same timing as round 16 (64.5).
- The `amber` gain does drop to 0.25 at `@power.electron`. On screen, though, the four shop streams climb the facade close to the lens and read at full brightness (63.3–64.4).
- Those streams **cross the caption "the electron stream · energy"** (node `s15-e`) for about 1.1 s.
- Evidence: `full/g62.png`, `full/g64.png`, `full/crop_electron64.png`, `strips/b19_electron.png`.

**Fix**
- In `units/world.json`, `camera.pos`/`camera.target` keys from `@lang:end` to `@power.energy`: pull back from shop 4 to the avenue **before** "electron" (62.45), so that the current's trunk (−640 to 700 m on x, y = 7) is in frame as it lights. Alternatively, add a path to `populations.electron.phases[current].paths` that runs along shop 4's own street in front of the lens.
- In `populations.amber.gain`, drop to about 0.05 (not 0.25) at `@power.electron` and rise on `@stream.token`. The near streams bloom at 0.25.
- Move `s15-e` (units/a2.json) clear of the shop streams' x range (they run at x ≈ 330–700 px at 64.0), or hold it until the facade streams have left the frame.

### N2. "Physical power" is a small dotted silhouette on the horizon (75.9 to 84.0 s; round 16 B1, half fixed)

**What happens**
- `era_old` lights on cue, but on screen it is a point-cloud outline of a factory about 480×110 px wide (25% of the width), at the horizon, in haze.
- Its 4,978 "windows" read as dots on chimneys, not as an old district lighting window by window.
- The cold current goes out on "Think about it" (74.4), so nothing feeds the old district when "industrial" is said.
- "physical power" (`s17-phys`) touches the silhouette's base from 78.4 to 84.0.
- The east half works: amber spreads from "era" and lands as "cognitive power" is said. So the pair reads unequal, with a big warm present and a faint ghost of a past.
- Evidence: `full/crop_factory78.png`, `full/crop_physical80.5.png`, `full/g73_83.png`.

**Fix**
- In `units/world.json`, `camera` keys `@think` to `@minds.power`: frame the west district so that it fills at least a third of the frame and sits closer than the horizon haze. Alternatively, lower `fog.density` on the west only for 75.9–84 s.
- In `populations.era_old`, raise `size`/`minPx` so the lit windows read as window rectangles, not outline dots.
- Keep `populations.electron.gain` at 0.5 from `@think` through `@minds.power:end`, with a path into the old district, so the current visibly powers it (BEATS-r16 row 23: "lit by the current").
- Move `s17-phys` (units/a2.json) at least 40 px below the silhouette's base.

### N3. Text over text at the ChatGPT entrance (124.8 to 125.0 s; round 16 B6, recurs at a new place)

**What happens:** "ChatGPT" (node `gpt`, 104 px, screen-fixed) fades in while the amber "Transformer" label is still fading out at the same spot. For about 6 frames the two words overlap, and the dark halo smudges the cream page. Evidence: `full/crop_chatgpt124.9.png`, `strips/b34_tee.png`.

**Fix:** in units/a3.json, end the page's "Transformer" label at `@tee.T` (124.48), or start `gpt`'s fade after the label's fade has finished. The amber "T" can stay, because it is the bridge.

### N4. The series close plays in a mostly empty frame, and "jobs" reads as glitter (131.8 to 144.6 s; round 16 B7, replaced but still weak)

**What happens**
- The sparkler fan and the rays across captions are gone. That is fixed.
- The replacement frame is about 70% blank grey grid.
- The `jobs` population lights as amber dotted outlines of buildings in the top-right corner, about 650×250 px. They read as a tangle of fairy lights, not windows doing work.
- "agentic systems doing jobs" (`st5`) sits under the line at the west end, about 700 px from the jobs it names.
- "and build an intuitive understanding of it" (140.0–141.8) has nothing new.
- The frame barely moves from 135 to 143.6 s (frame difference 0.2–0.4, apart from the tracer).
- The tracer itself works and is tied to the words.
- Evidence: `full/g135_143.png`, `full/crop_jobs135.png`, `strips/b35bc_jobs.png`, `strips/b37_live.png`.

**Fix**
- In `units/world.json`, `camera` keys 131.8–144.6: frame the river's head and the lit north bank larger, so that together they cover at least 50% of the width. The re-rendered plates must follow that camera.
- In `populations.jobs`, draw each lit window as a filled window quad (`size` ≥ 4 m, `minPx` ≥ 5) rather than outline points. Better still, reuse Act 2's shop-window plates with a short amber line in each, so "jobs" points back to the jobs already shown.
- Anchor `st5` (units/a4.json) beside the lit windows.
- On "intuitive understanding" (140.0), give the line one quiet action, such as the jobs' windows steadying, or the line brightening from 2017 to today.

### N5. The cut at 144.63 s steps brightness −11% (limit 10%; round 16 was −4%)

**What happens**
- Brightness goes from 76.5 to 68.1 in one frame.
- The shared element (the river head becoming the single mote) is roughly in place, at x ≈ 1590 to 1757 px. The cut is matched in position but not in level.
- Evidence: `trans/transitions.png` (last row), `data/fd17.npy`.

**Fix:** lift the question shot's first 0.3 s by about 4% in `units/world.json` (`grade` or `fog.density` at `@begin`), or lower the river's last 0.3 s, so the step is under 8%.

---

## 4. Notes (each costs score; none blocks alone)

1. **Birth (unchanged since round 15).** The number is still written by an upward spray (4.0–4.8 s), and it still warps and smears on the 7.1–8.2 s push, which is beat 4a (`strips/b02_birth.png`, `strips/b04a_token.png`).
2. **"A tenth" arrival.**
   - Much calmer than round 16: peak 8.1 against 17.4.
   - The cube still slides in from the top of the frame, and brightness rises +37% over 2 s (68 → 93).
   - The cube is not ruled into ten slabs.
   - The tenth is a white wire-like slab, the sharp element he has seen since round 15.
3. **Beat 5.** "Google · one month" arrives 2.1 s after "Google".
4. **Beat 7a.** The 1.8 s tilt to an empty aerial.
5. **Beat 17.** No search is shown, and the upper windows' answers are cream (the grammar says machine writing is amber).
6. **102.0–102.3 s.** The title page drops over the sentence page in 0.3 s (frame difference 10.4). "Once upon a time" shows under the incoming sheet's edge (`full/g102.png`). It is motivated ("So a team at Google built"), but it is the fastest move in Act 3.
7. **Beat 33b.** The `corpus` motes (size 0.45) are dust, not text. "learn from vast collections of text" still has no picture (BEATS-r16 row 33: "cream lines of writing stream off the bookshelves into the two stacks").
8. **Motion budget.**
   - Frames over 8 per frame: **96** (round 16: 146; round 15: 11; r4: 312). Frames over 12: 3 (45.37 cut, 57.8 pan, 84.10 cut).
   - The shop pans (46–58 s) are still 7 to 12 per frame.
9. **Date ticker.** `units/a1.json` keys run May 2024, Aug 2024, Nov 2024, Feb 2025, May 2025, **Nov 2025**, 2026. Aug 2025 is skipped although the "why" says "quarter by quarter". The in-between swarm sizes are not in `plan/facts.md` (round 16 note 3, unchanged).
10. **Secondary text.**
    - "an illustration · a thicker line…" is 45.7 px at 118.5 s (builder QA), under 48.
    - At phone width, "split as in OpenAI's own example", "May 2024", "≈ 300 trillion tokens", "two stacks…", "Generative Pre-trained", "2017" and "today" are about 6–7 px (`phone/phone_sheet.png`).
11. **"Think about it".** There is still no silence effect, although he praised it in round 2. `plan/SOFT.md` still says the line is gone. Decide it once in `plan/decisions.md`.
12. **End card.** "Next · Chapter 0: How would you turn a word into numbers?" (`units/a4.json` `next`) still conflicts with "this film is Chapter 0, followed by Chapter 1" (plan/decisions.md Dec 14). One of the two is wrong, and he will see it.
13. **ChatGPT's dark halo** reads as a smudge on the cream page (125–126 s). The contrast passes (8.3–10.9:1).
14. **Page scale.** Act 3's page still stands taller than the lamp (round 15 B4 scale note, unchanged).
15. **plan/facts.md** still has the v4 row "Much of it is the same text", which is no longer in the film.

---

## 5. Measured checks

| Check | Measured | Limit | Result |
|---|---|---|---|
| Integrated loudness | −14.7 LUFS (`data/ebur_r17.txt`); builder −14.64 (`render/r17/mix.report.json`) | −14 ±1 | PASS |
| True peak | −1.2 dBTP; builder −1.24 | ≤ −1 | PASS |
| Loudness range | 3.7 LU | — | info |
| Voice − music, per line | builder r17 report: 24.7–31.9 dB, median 29.8, lowest "tee" (24.7) | ≥ 20 | PASS (builder's stems; the MP4 has no stems) |
| Effects; noise bed | none; none | — | PASS |
| Speech timing | silence gaps identical to round 16 (same v6 take) | — | PASS |
| Text size (builder QA after fixes) | 46.5 s "how" fixed (`text-fix`, `text-fix2`: 0 failures); 118.5 s "an illustration…" 45.7 px; "in French:" now 48.2 px | 63 must / 48 secondary | FAIL (note 10, minor) |
| Title-safe | shop texts at 49–51 s fixed (`text-fix`: 0 failures); ChatGPT now inside | 90% | PASS |
| Contrast | stacks caption 6.3–7.8:1 (round 16: 2.6); ChatGPT 8.3–10.9:1 | 4.5:1 | PASS |
| Text overlap and crossing | **63.3–64.4 s** amber streams across "the electron stream · energy"; **124.8–125.0 s** ChatGPT over Transformer; 78.4–84 s "physical power" touches the silhouette | none | FAIL (N1, N3, N2) |
| Cuts | 45.37 s: +8%, frame difference 14.3, matched on the streams. **84.10 s: +4%, 14.0 (round 16 +12%)**. 131.77 s: +2%, 6.5. **144.63 s: −11%, 8.5** | ≤ 10%, shared element | 1 FAIL (N5) |
| Frozen stretches | none unintended: 98.8–101.9 s now 0.3–0.5 per frame, 29–34 s 0.12–0.19. Intended holds: 0–3.1 s (the opening mote), 147–157 s (end card) | intended only | PASS |
| Render chunk seams | 61.87/61.90, 89.47/89.50, 117.07/117.10, 136.97/137.00 s: frame difference 0.3–3.6, brightness steps under 0.3% | no jump | PASS |
| Black gaps | none | ≤ 0.5 s | PASS |

**Human listen: pending.** I can't listen. The voice take is v6-take01, unchanged since round 16 (`git log` on `cues.json` and `plan/script-v6.txt`).

---

## 6. Per-shot smell table

| Shot | Time (s) | Smells |
|---|---|---|
| Birth | 0–8.6 | spray; number smear on the push |
| Tiles | 8.6–13 | clean |
| Google body, growth | 13–19.5 | fast pull-back at 13 s; late label |
| People's writing | 19.5–27 | 1.8 s empty aerial |
| Tenth and ten times | 27–42 | slide-in from the top; white wire slab (sharp) |
| Streams into windows | 42–52 | clean (best stretch) |
| Millions and billions | 52–58 | repeated icons on a flat wall; cream answers |
| Electron and token streams, crane | 62–75 | current off-frame while named; streams across the caption (N1) |
| Physical and cognitive power | 75–84 | the physical half is a small, far point-cloud outline (N2); the cognitive half clean |
| Street to 2017 | 84–89 | clean (B9 fixed) |
| Study, pages | 89–118 | page scale; fast page drop at 102 s |
| Transformer, ChatGPT | 118–128 | blank half frame; static stacks; text over text 124.8 s (N3) |
| River close | 128–144.6 | mostly empty frame; jobs as glitter outlines (N4) |
| Question and end card | 144.6–157 | −11% cut in (N5); otherwise clean |

---

## 7. Reconciliation with the person's notes

| # | Note | Status | Evidence |
|---|---|---|---|
| 0a | Dec 20: transcript degrading; his wording dropped | **resolved (listen pending)** | unchanged since round 16. `plan/script-v6.txt` keeps 100% of his 345 words in order (+19.4%). "the electron stream", "the token stream", "industrial revolution … cognitive power", "holy grail", "patterns of language", "Let me say that again", "Millions … Billions", "from twenty seventeen to today" and "live through it" are all in `cues.json`. No addition weakens a line. |
| 0b | Dec 20: "the cognitive revolution" | **mostly resolved** | words on cue (78.4, 82.6 s). The cognitive half now has its picture (amber spreading east, 80.9–83.4 s, `full/g73_83.png`). The industrial half is still a faint silhouette (N2). |
| 0c | Dec 20: "human written text … random" | **resolved** | 22.2–26.7 s, real lines of people's writing (`sheet/s01.png`) |
| 0d | Dec 20: more than 50% random | **largely resolved** | 22% WEAK, 0% RANDOM (round 16: 31% and 3%). The remaining weak time is in N1, N4 and beats 4a, 5, 7a, 17, 33b and 35a. |
| 0e | Dec 20: aesthetics not above average | **open** | empty grey river frame, glitter jobs, point-cloud factory, white wire slab, sign-sized page |
| 1a | Dec 19: figure and ground, the city a quiet stage | **partly resolved** | the street and study are calm. The aerial window speckle still competes at 68–84 s, though it now carries meaning on "cognitive power". |
| 1b | Dec 19: swarm motion, density, dot count | **partly resolved** | the tenth burst is calmer and the sparkler is gone; the spray and smear at birth remain |
| 1c | Dec 19: end question must not reveal the answer with numbers | **resolved** | 147–157 s |
| 1d | Dec 19: attention to detail | **open** | N1, N3, N5; notes 9, 12 and 15 |
| 2a | Soft, not sharp | **improved** | 96 frames over 8 per frame (round 16: 146); the wire slab and the 102 s page drop remain |
| 2b | At most 1% randomness; swarm or stream per shot; directions follow meaning | **mostly resolved** | west is earlier and east later (ticker, eras, year counter, tracer). Exceptions: cream answers (beat 17) and the spray (beat 2). |
| 3 | Nothing objectively incorrect | **open** | text crossings (N1, N3); end-card chapter naming (note 12); ticker skips a quarter (note 9) |
| Nov 28 P6 | "Think about it" silence effect | **open / undecided** | note 11 |
| Nov 28 P14 | stream labels stay in frame | **answered** | top-left, in frame |
| Nov 28 P17 | industrial and cognitive symbols | **partly resolved** | factory silhouette and amber east district (N2) |

### Round 16 blockers in round 17

| Blocker | Status | Evidence |
|---|---|---|
| B1 physical vs cognitive power | **partly fixed.** The cognitive half is TIED. The physical half moved from RANDOM to WEAK: a small horizon silhouette with no current feeding it (N2). | `full/g73_83.png`, `full/crop_factory78.png` |
| B2 electron stream | **partly fixed.** It is now lit through "at this scale" (still on at 73.6 s). It is still not seen while named: it first shows at 64.4 s, on "energy". The amber streams do not visibly dip and they cross its caption (N1). | `full/g64.png`, `full/f73.6.png` |
| B3 Act 3 jump cut and freeze | **fixed.** No cut near 95.5 s; 98.8–101.9 s moves at 0.3–0.5 per frame. New, minor: the fast page drop at 102.0 s (note 6). | `strips/act3_95.png`, `strips/act3_98.png`, `full/g102.png` |
| B4 "a tenth" | **mostly fixed.** Peak 8.1 (was 17.4); the caption leaves on "Every"; the hold drifts. Remaining: it slides in from the top with +37% brightness, it is not ruled into ten, and the slab is wire-like (note 2). | `strips/b09_tenth.png`, `strips/b10_11_hold.png` |
| B5 ChatGPT | **fixed**: 104 px, screen-fixed, inside title-safe, 8.3:1. New overlap at its entrance (N3). | `full/f125.5.png`, `full/crop_chatgpt124.9.png` |
| B6 overlaps and title-safe | **partly fixed.** 118.7 s, 136.5 s and 143.3 s are clean, and "predicting…" and "2017" are inside. New crossings at 63.3–64.4 s and 124.8 s. | `full/crop_electron64.png` |
| B7 river ending | **fixed as specified** (sparkler gone; tracer tied to "trace … to today"). The new frame is weak (N4). | `strips/b36_trace.png`, `full/g135_143.png` |
| B8 towers caption contrast | **fixed**: 6.3–7.8:1 on its backing | `full/f122.0.png` |
| B9 brightness step at 84.1 s | **fixed**: +4%, frame difference 14.0 | `strips/cut84.png`, `trans/transitions.png` |

---

## 8. Craft scores, side by side

| Category | Weight | r4 | r15 (recalibrated) | r16 | **r17** | Weakest shot in r17 |
|---|---|---|---|---|---|---|
| Direction | 0.25 | 1 | 2 | 3 | **3.25** | the series close, 128.7–141.8 s (N4) |
| Motion craft | 0.20 | 1 | 2.5 | 2 | **2.5** | birth spray and smear, 4–8 s; page drop at 102 s |
| Visual assets and depth | 0.20 | 2 | 2 | 2 | **2** | empty river grid and glitter jobs; point-cloud factory; white wire slab |
| Transitions | 0.15 | 1 | 2 | 2 | **2.5** | 124.8 s text over text; 144.63 s −11% |
| Legibility | 0.10 | 2 | 3 | 3 | **3** | streams across the electron caption, 63.3–64.4 s |
| Audio and narration | 0.10 | 1 | 2 | 3.5 | **3.5** | listen pending; "Think about it" has no effect |
| Weighted mean | | 1.30 | 2.20 | 2.50 | **2.74** | |
| Score, 100 × (m/5)^1.5 | | **13** | **29** (his 30) | **35** | **41** | |

- **Estimate: about 39 (34 to 44).** I put it slightly under the rubric's 41 because the two stretches still weak (the electron line and the close) are his own words. He named the first on Dec 20, and the second is the last thing he sees before the question.
- Visual assets and depth stays at 2, so the gate blocks delivery.
- **What would move the score most:** N4 and N2. Both are framing problems in the rendered city: the subject is too small and too far away, in a frame that is mostly empty. Fixing them would lift assets from 2 to 3 and direction to about 3.5, which puts the rubric near 47.

---

## 9. Fact check (against plan/facts.md)

All narration and on-screen facts are correct, unchanged since round 16:
- 3.2 quadrillion a month, Google, by its own count (I/O May 2026)
- more than 300× in two years (9.7 trillion in May 2024; about 330)
- ≈ 300 trillion tokens, shown as an estimate (Epoch AI); about a tenth, and more than 10×
- the hamburger split, credited to OpenAI's example
- 384,400 km on average; the Spanish translation
- the 2017 paper's title, eight authors and abstract
- two stacks of six layers (N = 6)
- GPT = Generative Pre-trained Transformer

Open items:
- The ticker's in-between dates and swarm sizes are not sourced, and Aug 2025 is missing (note 9).
- The end card's chapter name conflicts with the series plan (note 12).
- The stale v4 row in facts.md (note 15).

---

## 10. Evidence (all under /home/claude/q4/r17-review/)

| Path | What it holds |
|---|---|
| `sheet/s00..s09.png` | 1 fps contact sheets, 480×270, 16 frames each, labelled in seconds |
| `strips/b02_birth … b37_live.png` | 10 fps or 5 fps strips per beat |
| `strips/cut84.png`, `cut131.png`, `cut144.png`, `act3_95.png`, `act3_98.png`, `act3_102.png` | cuts and Act 3 checks |
| `trans/transitions.png` | ±0.2 s at 45.37, 84.10, 89.0, 102.05, 125.9, 131.77 and 144.63 s |
| `full/g62.png`, `g64.png`, `crop_electron64.png` | N1 |
| `full/g73_83.png`, `crop_factory78.png`, `crop_physical80.5.png` | N2 and B1 |
| `full/crop_chatgpt124.9.png`, `f125.5.png` | N3 and B5 |
| `full/g135_143.png`, `crop_jobs135.png` | N4 |
| `full/g102.png` | note 6 |
| `full/f122.0.png` | B8 contrast |
| `phone/phone_sheet.png` | phone-width (390 px) view of every text frame |
| `data/fd17.npy`, `data/persec.txt` | per-frame and per-second brightness and frame difference |
| `data/ebur_r17.txt` | loudness |
| `data/silence.txt` | speech gaps (identical to round 16) |
| `data/beats_tally.py`, `data/beats_tally.txt` | the beat-by-beat tally |
| `words.json` | word onsets in film time |
