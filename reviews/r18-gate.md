# r18 gate review: "3.2 quadrillion tokens" (render /home/claude/q4/render/r18-review.mp4, 2:37.0, 1920x1080, 30 fps)

**Verdict: DON'T DELIVER.** One hard blocker is left: N6, the end card's "Next · Chapter 0" label, which contradicts the series plan. It is a one-line fix. All five round 17 blockers (N1 to N5) are fixed or mostly fixed. No craft category is at 2 or below any more: visual assets and depth moved from 2 to 2.5. His Dec 20 note that the aesthetics are "not above average" is still open.

**Calibrated estimate of the person's score: about 44/100 (likely range 39 to 49).** The rubric gives 46. On the same rubric, round 17 scores 41 and round 15 scores 29 (his 30).

**Key check (his round 15 note):**
- Narration time is 84% TIED, 16% WEAK and 0% RANDOM, over 122.5 s of spoken phrases.
- Round 17 was 78% TIED, 22% WEAK and 0% RANDOM. Round 16 was 67% TIED.
- Three beats moved from WEAK to TIED: the electron stream (19), "industrial … physical power" (23) and "agentic systems doing jobs" (35c).
- The weak time left (20.1 s) is in eight beats, all unchanged since round 17: 4a, 5, 7a, 17, 21a, 33b, 35a and 37a.

**Reviewer and method.**
- Reviewed by an independent agent that did not build this video. Skills followed: video-review-gate, with the motion-graphics-explainer and explainer-audio-mix standards.
- Nothing in /home/claude/q4/wt was changed (`git status` is the same as before the review). render.mjs was not run: every frame comes from the delivered MP4 through ffmpeg, and exact frames were selected by frame number (`select=eq(n,N)`).
- The builder's round 18 text QA (`r18/qa-mid.json`, `qa-gpt.json`, `qa-close.json`) was checked with `tools/qa/text_check.py`, not regenerated.
- Everything is under /home/claude/q4/r18-review/.

**What actually changed (measured).**
- I compared r17 and r18 frame by frame (`tools/cmp17.py`, `data/diff17_18.txt`). Frames differ only at **62.50–65.63 s, 74.03–84.10 s and 133.43–146.43 s**, plus a sub-threshold change at 124.0–124.5 s (ChatGPT; mean difference 0.72).
- Everything else is identical to round 17 (mean difference ≤ 0.08 per frame). The round 17 verdicts for those stretches therefore carry over. I re-read them on the 1 fps sheets and agree with them.
- The audio track is bit-identical to round 17: the decoded PCM md5 matches, and `render/r18/mix.wav` is the same file as `render/r17/mix.wav`. So the v6 word timings (`../r17-review/words.json`) apply unchanged.

---

## 1. Calibration (done first)

**Rubric.** The same rubric as rounds 11 to 17 (`r11-review/r11-gate-review.md` §1):
- Weights: direction 0.25, motion craft 0.20, visual assets and depth 0.20, transitions 0.15, legibility 0.10, audio and narration 0.10.
- Each category is scored 0 to 5. Score = 100 × (weighted mean / 5)^1.5.
- Any category at 2 or below blocks delivery.

**Re-check on r4.** `r11-review/r4/sheet/s02.png` (30–59 s) shows:
- plastic orange cubes on a navy void
- orbiting word tiles around a cube (42–46 s)
- a laptop prop, then a departure board
- IBM Plex labels on a dotted noise floor

That is one unrelated prop per line, with no place and no grammar. I agree with r4's scores (1, 1, 2, 1, 2, 1). The mean is 1.30, which gives **13**, under his "below 20". The rubric holds.

**Round 15.** I keep the round 16 and 17 reviewers' recalibration (2, 2.5, 2, 2, 3, 2). The mean is 2.20, which gives **29** against his 30. I agree with round 17's scores as given (mean 2.74, which gives 41).

**Caution, unchanged:** this rubric rewards removing failures more than reaching his bar. A score in the mid 40s means "clearly better than round 15, every line now has its picture". It does not mean "above average to his eye". His Dec 20 aesthetics note is still the ceiling: the painted city, the white wire slab, the point-cloud districts and the empty roof grid at the close.

---

## 2. Beat by beat: what is on screen while each phrase is said

**Method**
- Word onsets come from `cues.json` (v6 take01), in film time from `../r17-review/words.json`. The audio is identical, so the onsets are too.
- 10 fps strips of every changed beat are in `strips/`. Full frames are in `full/`. The 1 fps contact sheets are `sheet/s00..s09.png`.
- Tally: `data/beats_tally.py` and `data/beats_tally.txt`.

| # | Phrase (film time, s) | On screen in r18 | r17 | **r18** |
|---|---|---|---|---|
| 1 | Did you know? (1.8–2.6) | unchanged: one amber mote | T | **TIED** |
| 2 | Three point two quadrillion tokens (3.1–5.0) | unchanged: disc, number written by copies (upward spray 4.0–4.8) | T | **TIED** (motion note) |
| 3 | are processed every month (5.2–6.3) | unchanged | T | **TIED** |
| 4a | A token is a small piece of text (6.9–8.9) | unchanged: the number warps and smears on the push; no token until 9.3 (`sheet/s00.png` 7–8 s) | W | **WEAK** |
| 4b | a short word, or part of a longer one (9.3–11.4) | unchanged: tiles, ham/bur/ger | T | **TIED** |
| 5 | And that is Google alone … own count (12.0–14.8) | unchanged: "Google · one month" lands at 14.7 | W | **WEAK** |
| 6 | grew by more than three hundred times … (15.4–19.2) | unchanged | T | **TIED** |
| 7a | To understand the scale, consider this (19.8–21.6) | unchanged: tilt to an empty aerial | W | **WEAK** |
| 7b–8 | usable public text … three hundred trillion (22.2–26.7) | unchanged | T | **TIED** |
| 9–13 | a tenth … every token of it goes to work (27.3–45.6) | unchanged | T | **TIED** |
| 14–16 | shops; millions of hours (46.3–54.9) | unchanged | T | **TIED** |
| 17 | Billions of searches … written words (55.6–58.2) | unchanged: static dashes, no search, cream answers | W | **WEAK** |
| 18 | Words written in one language … (58.9–61.6) | unchanged: shop 4, Spanish | T | **TIED** |
| 19 | If the electron stream was a general form of energy (62.2–64.6) | **Changed.** On "electron" (62.45), a cold current lights along the shop windows' sill in frame: beaded at 62.5, a solid white line by 63.2. The camera then follows it down the street (63.5–64.6). The amber streams dim to faint threads, and the caption sits above the current. (`full/g_N1.png`, `strips/b19_electron.png`) | W | **TIED** (note 1: the faint threads behind the caption) |
| 20 | the token stream is a general form of intelligence (65.1–67.7) | amber returns in the street at 65.3–65.5, beside the cold current; caption | T | **TIED** |
| 21a | So humanity, with its machines (68.5–71.5) | unchanged: crane up; nothing about humanity or machines | W | **WEAK** |
| 21b | is now processing language at this scale (71.5–73.8) | unchanged: whole city, current and ribbon | T | **TIED** |
| 22 | Think about it (74.4–75.0) | the camera holds on the wide city | T | **TIED** |
| 23 | If the industrial revolution multiplied humanity's physical power (75.9–79.2) | **Changed.** On "industrial" (76.09), chimneys light cold-white on the west horizon (76.2). The camera flies west (76.3–78.0) while the old district lights outward around them. By 78.0 the district spans about 1360×620 px, roughly 70% of the width. "physical power" lands above it on "physical" (78.39). The cold current stays lit in the street at lower left. (`full/g_N2a.png`, `strips/b23_physical.png`) | W | **TIED** (note 2: point-cloud look; the current does not reach the district) |
| 24 | this could be the start of an era … cognitive power (79.6–83.4) | **Changed.** The camera holds on the old district through "this could be the start", then flies east (80.5–81.3). The east district lights amber from "that multiplies" (81.0–81.8). "cognitive power" lands on "cognitive" (82.54). (`full/g_N2b.png`, `strips/b24_cognitive.png`) | T | **TIED** |
| 25–31 | What set this in motion … horse … post (84.7–118.0) | unchanged | T | **TIED** |
| 33a | The Transformer was born (118.7–120.0) | unchanged | T | **TIED** |
| 33b | a model of language that could learn from vast collections of text (120.5–123.7) | unchanged: blank half page, static dotted stacks, dust-sized motes | W | **WEAK** |
| 34 | The T in ChatGPT stands for Transformer (124.3–127.4) | **Changed.** The page's "Transformer" label is a ghost at 124.30 and gone by 124.5. The amber "T" stands alone (124.5–124.8). "ChatGPT" forms around it from 124.9, with no text under it. (`full/crop_N3_gpt.png`) | T | **TIED** |
| 35a | In this series, we will learn how one ability grew into another (128.7–131.6) | unchanged: pull-back from the window, a dotted line on the wall | W | **WEAK** |
| 35b | how predicting the next word became (132.5–134.4) | "predicting the next word" at 2017. On "became" (133.71) it leaves, and the camera travels east along the line | T | **TIED** |
| 35c | agentic systems doing jobs (134.5–136.1) | **Changed.** The camera arrives at the river's head as "agentic" is said. North-bank windows light outward and fill about 75% of the width (135.2–136.2). The caption sits under the line, directly beneath them, on "systems doing" (135.2). The windows now read as lit windows on building faces, not glitter. (`full/n4086.png`, `strips/b35bc_jobs.png`) | W | **TIED** |
| 36 | We will trace how it matured from 2017 to today (136.7–139.5) | The camera rises to the whole line (136.5–137.3). The tracer runs west to east (137.4–139.0). "2017" is dated on "twenty" (138.1) and "today" on "today" (139.2). (`strips/b36_trace.png`) | T | **TIED** |
| 37a | and build an intuitive understanding of it (140.0–141.8) | The camera drifts very slowly toward today; "2017" fades. Nothing new happens (`strips/b37_live.png`) | W | **WEAK** |
| 37b | how to use it, and how to live through it (142.2–144.0) | both captions on cue, under the line by today | T | **TIED** |
| 38 | And we'll begin with a simple question … (144.5–151.1) | sky, one mote, the question word by word, a "word" tile, no numbers | T | **TIED** |

**Totals:** TIED 102.4 s (**83.6%**), WEAK 20.1 s (**16.4%**), RANDOM 0 s (**0%**). **WEAK or RANDOM: 16%.** Round 17 was 22%, round 16 33%, and round 15 more than 50% by his account.

---

## 3. Blockers, each with the exact fix

### N6 (new as a blocker; round 17 note 12, unchanged). The end card names the next film "Chapter 0" (147–157 s)

**What happens**
- The last line on screen for 9 seconds is "Next · Chapter 0: How would you turn a word into numbers?" (`units/a4.json`, node `next`).
- `plan/decisions.md` (Dec 14) and his notes say this film is Chapter 0 and is followed by Chapter 1.
- So either the label or the plan is wrong. Either way, the film's final words contradict the series structure he set. Under his rule 3 (nothing objectively incorrect may reach him), it blocks delivery.
- Evidence: `sheet/s09.png` (152–156 s).

**Fix**
- In `units/a4.json`, change `next.text` to the name his Section Zero/Section 1 repos use for that film.
- If that name can't be confirmed from those sources, drop the chapter number: "Next: How would you turn a word into numbers?".
- Write the reason in the node's `why` and in `plan/decisions.md`. He doesn't want to be asked: decide it from the repos.

No other hard blocker remains. Notes 1 to 5 below are the next fixes in order of score impact.

---

## 4. Notes (each costs score; none blocks alone)

1. **Faint amber threads behind the electron caption, 63.0–64.7 s.**
   - The dimmed (0.05) shop streams still run behind "the electron stream · energy", under "electron" and "stream", inside its dark backing (`full/crop_N1_caption.png`).
   - They are much fainter than round 17's bright crossing and the text stays legible. Strictly, though, a line still crosses text.
   - Fix: in `units/world.json`, set `populations.amber.gain` to 0 from `@power.electron+0.3` to `@stream.token`.
2. **The old district reads as an LED wireframe, not windows, and the current does not feed it (76–80 s).**
   - It now fills the frame and lights outward on cue, which settles B1 and N2.
   - But its lit "windows" are cold dotted outlines of blocks and chimneys, the same point-cloud look round 17 called glitter. The jobs district has already moved past that.
   - The cold current runs in a separate street at lower left and never reaches it. BEATS-r16 row 23 says "lit by the current".
   - Fix: in `units/world.json`, draw `populations.era_old` as filled window quads like `jobs` (raise `size`/`minPx`). Add an `electron` path from the avenue into the old district, keyed `@minds.industrial` → `@minds.physical`.
3. **The jobs blink out just before the last cut, 144.47–144.60 s.**
   - The lit windows fade over 4 frames (0.13 s) and the captions over about 0.2 s. Then comes the cut to the mote (`trans/cut144_frames.png`).
   - The cut itself is now clean (see N5), but the subject vanishing in 4 frames reads as a flicker, not a soft close.
   - Fix: in `units/world.json`, start `populations.jobs` gain's fade-out at the end of "live through it" (143.9) and run it over about 0.5 s. Alternatively, keep the windows to the cut, since the river head is already matched to the mote.
4. **The close is still mostly empty roof grid, 137.3–144.5 s.**
   - From "We will trace" on, the lit windows cover about 35% of the width in the top-right quarter. The rest is flat grey roofs.
   - Several **tilted grey slabs** at the frame edges read as loose floating panels: 133.4 s top right, 136.2 s bottom right, 138–143 s right edge (`full/n4002.png`, `full/n4086.png`). They look like near-camera roofs at an oblique angle.
   - "intuitive understanding" (140.0–141.8) still has no action: beat 37a, WEAK.
   - Fix: in the `units/world.json` camera keys from `@along:end+0.7`, end the descent closer to today, so the windows and the line fill at least half the frame. Cull or darken the near-camera buildings in the re-rendered plates for 133.3–144.6 s. On "intuitive" (140.53), give the windows one quiet action, such as the line's glow running into them.
5. **Motion budget.**
   - 134 frames are over 8 per frame (round 17: 96), from the district flights (81.37–82.13 s, 24 frames, peak 9.8) and the rise at "We will trace" (136.53–136.93 s, 13 frames).
   - The 84.10 s cut now has the largest frame difference in the film (16.4; brightness +6%, within the limit).
   - None is jarring at 1 fps, but his "soft" note sits here. The east flight could take 0.3 s longer (80.3 → 81.4).
6. **Unchanged from round 17.** The birth spray and number smear (4–8 s); "a tenth" sliding in from the top and the white wire slab (27.6–29 s); beat 5's late label; beat 7a's empty aerial; beat 17's static dashes and cream answers; the fast page drop at 102.0–102.4 s; the static stacks at 120.5–123.7 s; the page standing taller than the lamp; ChatGPT's dark halo.
7. **Smaller round 17 notes, still open.**
   - The date ticker skips Aug 2025 although its `why` says "quarter by quarter", and the in-between swarm sizes are not in `plan/facts.md`.
   - `plan/facts.md` keeps the v4 row "Much of it is the same text".
   - "Think about it" still has no silence effect, and `plan/SOFT.md` still says the line is gone.
   - At phone width, "2017", "today" and the other 50 px secondary labels are about 6 px (`phone/phone_r18_changed.png`).
8. **The 0.4 s empty pan at 134.1–134.6 s**, where only the line is in frame. It is short and motivated ("became"), and the jobs arrive on "agentic".

---

## 5. Measured checks

| Check | Measured | Limit | Result |
|---|---|---|---|
| Integrated loudness | −14.7 LUFS (`data/ebur_r18.txt`); builder −14.64 (`render/r18/mix.report.json`) | −14 ±1 | PASS |
| True peak | −1.2 dBTP; builder −1.24 | ≤ −1 | PASS |
| Loudness range | 3.7 LU | — | info |
| Voice − music, per line | builder report: 24.7–31.8 dB, median 29.8, lowest "tee" | ≥ 20 | PASS (builder's stems; the MP4 has no stems) |
| Effects; noise bed | none; none | — | PASS |
| Audio vs round 17 | bit-identical (decoded md5 `1dfe9120…`; mix.wav md5 identical) | — | info |
| Text size, title-safe, overlap (builder QA for the changed spans 61–84.75, 123.5–125.4, 131–144.75 s) | 0 failures in 62 + 44 + 117 samples (`data/text_qa-*.md`). "an illustration · a thicker line" is 48.2–49.8 px while readable; 47.4 px only at 25% opacity, fading (`r17/text-fix2.json`, 0 failures). The film's frames there are identical to round 17's | 63 must / 48 secondary, 90% safe | PASS |
| Contrast (new captions; approximate, 97th text percentile against the 40th local percentile) | physical 9.0, cognitive 9.5, agentic 9.0, 2017 8.2, today 7.2–7.4, "how to use it" 11.1, ChatGPT 8.6 (its "T" 5.9) :1 (`tools/contrast.py`) | 4.5:1 | PASS |
| Lines or particles crossing text | faint amber threads behind the electron caption, 63.0–64.7 s (note 1). The ChatGPT entrance is clean. Nothing crosses the close's captions | none | MINOR FAIL (note 1) |
| Cuts | 45.37 s: +8%, frame difference 14.3. 84.10 s: +6%, 16.4. 131.77 s: +2%, 6.5. **144.63 s: +3.6%, 6.4** (round 17: −11%, 8.5), matched on the river head and mote at about x = 1440 px | ≤ 10%, shared element | PASS |
| Frozen stretches | none unintended; intended holds 0–3.1 s and 147–157 s | — | PASS |
| Single-frame pops | none. Jobs fade-out over 4 frames at 144.47–144.60 s (note 3) | — | PASS (note) |
| Black gaps | none | ≤ 0.5 s | PASS |

**Human listen: pending.** I can't listen. The take is unchanged since round 16.

---

## 6. Per-shot smell table

| Shot | Time (s) | Smells |
|---|---|---|
| Birth | 0–8.6 | spray; number smear (unchanged) |
| Tiles | 8.6–13 | clean |
| Google body, growth | 13–19.5 | late label |
| People's writing | 19.5–27 | 1.8 s empty aerial |
| Tenth and ten times | 27–42 | slide-in from the top; white wire slab |
| Streams into windows | 42–52 | clean |
| Millions and billions | 52–58 | repeated icons on a flat wall |
| **Electron and token streams** | 62–68 | clean apart from the faint threads behind the caption (note 1) |
| Crane, "Think about it" | 68–75 | clean (21a weak) |
| **Physical power** | 75.9–80.3 | point-cloud wireframe district; current not connected (note 2) |
| **Cognitive power** | 80.3–84.1 | clean; fast east flight |
| Street to 2017, study, pages | 84–118 | page scale; fast page drop at 102 s |
| Transformer | 118–124 | blank half frame; static stacks |
| **ChatGPT** | 124–128 | clean (N3 fixed); dark halo |
| **River close: jobs** | 131.8–137 | clean; the windows now read as windows. Stray tilted slab at the right edge |
| **River close: trace, use, live** | 137–144.6 | mostly empty roof grid; floating slabs at the edge; 37a static; jobs blink out (notes 3, 4) |
| Question, end card | 144.6–157 | clean cut in (N5 fixed); chapter label (N6) |

---

## 7. Reconciliation with the person's notes

| # | Note | Status | Evidence |
|---|---|---|---|
| 0a | Dec 20: transcript degrading; his wording dropped | **resolved (listen pending)** | Audio identical to rounds 16 and 17. `plan/script-v6.txt` keeps all of his 345 words in order (+19.4%). "the electron stream", "the token stream", "industrial revolution … physical power … cognitive power", "holy grail", "Let me say that again", "Millions … Billions", "from twenty seventeen to today" and "live through it" are all in `cues.json`. No addition weakens a line. |
| 0b | Dec 20: "the cognitive revolution" | **resolved** | Both halves now have their picture on their word. The old district lights cold as the camera flies to it on "industrial" (76.1–78.0), with "physical power" on 78.39. The new district lights amber on "multiplies" (81.0), with "cognitive power" on 82.54 (`full/g_N2a.png`, `full/g_N2b.png`). Look note 2 |
| 0c | Dec 20: "human written text … random" | **resolved** | 22.2–26.7 s, real lines of people's writing (`sheet/s01.png`) |
| 0d | Dec 20: more than 50% random | **resolved** | 0% RANDOM, 16% WEAK. The weak beats are vague or late, not unrelated |
| 0e | Dec 20: aesthetics not above average | **open** | Wire slab, point-cloud old district, empty roof grid and floating slabs at the close, sign-sized page |
| 1a | Dec 19: figure and ground, the city a quiet stage | **mostly resolved** | The aerials now carry meaning (districts on cue), and the street and study are calm. The 68–75 s window speckle is unchanged |
| 1b | Dec 19: swarm motion, density, dot count | **partly resolved** | Birth spray and smear unchanged (4–8 s) |
| 1c | Dec 19: end question must not reveal the answer with numbers | **resolved** | 147–157 s |
| 1d | Dec 19: attention to detail | **open** | N6; notes 1, 3 and 7 |
| 2a | Soft, not sharp | **partly resolved** | Fast flights at 81.4–82.1 and 136.5–136.9 s (note 5); wire slab; 102 s page drop |
| 2b | At most 1% randomness; swarm or stream per shot; directions follow meaning | **resolved apart from small exceptions** | West is the past and east the present in the district flight, the river and the year counter. Exceptions: cream answers (beat 17) and the spray (beat 2) |
| 3 | Nothing objectively incorrect | **open** | N6 end card; ticker skips a quarter (note 7) |
| Nov 28 P6 | "Think about it" silence effect | **open / undecided** | note 7 |
| Nov 28 P17 | industrial and cognitive symbols | **resolved** | 76–84 s |

### Round 17 blockers in round 18

| Blocker | Status | Evidence |
|---|---|---|
| **N1** electron stream not on screen while named; streams across its caption | **Fixed.** The current lights along the sill on "electron" (beaded at 62.5, solid by 63.2), and the amber dims. What remains is a faint thread behind the caption (note 1). | `full/g_N1.png`, `full/crop_N1_caption.png`, `strips/b19_electron.png` |
| **N2** physical power a small horizon silhouette | **Fixed in framing and timing.** The district fills about 70% of the width, lights on "industrial", and its caption sits above it. Partly open in look: point-cloud windows, and no current feeding it (note 2). | `full/g_N2a.png`, `strips/b23_physical.png` |
| **N3** ChatGPT over Transformer | **Fixed.** The label has gone by 124.5; the "T" bridges alone. | `full/crop_N3_gpt.png` |
| **N4** series close: empty frame, glitter jobs | **Mostly fixed.** The jobs frame is full and reads as windows (135–137 s), with the caption under them on cue, and 2017 dated again. Still open: the empty roof grid after the rise (137–144.5 s), floating slabs at the edges, and no action on "intuitive understanding" (note 4). | `full/n4086.png`, `full/g_N4a.png`, `full/g_N4b.png` |
| **N5** −11% brightness step at the last cut | **Fixed**: +3.6%, frame difference 6.4. New, small: the jobs blink out in 4 frames before it (note 3). | `trans/g_cut144.png`, `trans/cut144_frames.png`, `data/fd18.npy` |

---

## 8. Craft scores, side by side

| Category | Weight | r4 | r15 (recal.) | r16 | r17 | **r18** | Weakest shot in r18 |
|---|---|---|---|---|---|---|---|
| Direction | 0.25 | 1 | 2 | 3 | 3.25 | **3.5** | 137–144.5 s: "intuitive understanding" over an empty grid |
| Motion craft | 0.20 | 1 | 2.5 | 2 | 2.5 | **2.5** | birth spray and smear (4–8 s); fast flights; jobs blink-out |
| Visual assets and depth | 0.20 | 2 | 2 | 2 | 2 | **2.5** | wire slab (28–41 s); point-cloud old district; empty roof grid and slabs at the close |
| Transitions | 0.15 | 1 | 2 | 2 | 2.5 | **3** | 102 s page drop; 144.5 s blink before the cut |
| Legibility | 0.10 | 2 | 3 | 3 | 3 | **3** | phone-size 50 px labels; faint threads behind the electron caption |
| Audio and narration | 0.10 | 1 | 2 | 3.5 | 3.5 | **3.5** | listen pending; no "Think about it" effect |
| Weighted mean | | 1.30 | 2.20 | 2.50 | 2.74 | **2.98** | |
| Score, 100 × (m/5)^1.5 | | **13** | **29** (his 30) | **35** | **41** | **46** | |

- **Estimate: about 44 (39 to 49).** I put it slightly under the rubric's 46 for two reasons. First, the visual-assets 2.5 is borderline: two shots improved, and the wire slab, the page scale and the painted aerial are unchanged. Second, he already said the aesthetics are below average.
- No category is at 2 or below, so the gate's craft rule no longer blocks. N6 does.
- **What would move the score most:**
  - N6, plus notes 2 and 4, which are both look problems in the rendered city: draw the old district's windows like the jobs, and tighten the last 7 seconds onto the windows and the line.
  - Then the round 15-era items he will still see: the birth smear and the wire slab.
  - Together these would lift assets to 3 and direction to about 3.75, which puts the rubric near 52.

---

## 9. Fact check (against plan/facts.md)

All narration and on-screen facts are correct and unchanged since round 16:
- 3.2 quadrillion a month (Google, its own count)
- more than 300× in two years
- ≈ 300 trillion tokens (an estimate); about a tenth, and more than 10×
- OpenAI's hamburger split
- 384,400 km on average; the Spanish line
- the 2017 paper's title and authors
- two stacks of six layers
- GPT = Generative Pre-trained Transformer

The round 18 relabelling of the close is consistent with the facts. "2017" sits at the river's source, and "agentic systems doing jobs" sits at the head, at today: agents became common in 2025 and are at work today.

Open items:
- the end card's chapter label (N6)
- the ticker's unsourced in-between sizes and the missing Aug 2025 (note 7)
- the stale v4 row in facts.md (note 7)

---

## 10. Evidence (all under /home/claude/q4/r18-review/)

| Path | What it holds |
|---|---|
| `sheet/s00..s09.png` | 1 fps contact sheets, 480×270, 16 frames each, labelled in seconds |
| `strips/b19_electron, b20_token, b22_think, b23_physical, b24_cognitive, cut84, b34_tee, b35bc_jobs, b36_trace, b37_live, cut144.png` | 10 fps strips of every changed beat (labels ±1 frame) |
| `full/nNNNN.png` | exact full-size frames by frame number N (time = N/30) |
| `full/g_N1.png`, `crop_N1_caption.png` | N1 and note 1 |
| `full/g_N2a.png`, `g_N2b.png` | N2, beats 22–24, the 84.10 s cut |
| `full/crop_N3_gpt.png` | N3 |
| `full/g_N4a.png`, `g_N4b.png`, `n4086.png`, `n4002.png` | N4, note 4 |
| `trans/g_cut144.png`, `trans/cut144_frames.png`, `full/crop_4338.png` | N5, note 3 |
| `phone/phone_r18_changed.png` | phone-width (390 px) view of the new text frames |
| `data/diff17_18.txt`, `diff17_18.npy` | frame-by-frame r17 vs r18 difference (what changed) |
| `data/fd18.npy` | per-frame brightness and frame difference |
| `data/ebur_r18.txt`, `data/silence.txt` | loudness, speech gaps |
| `data/text_qa-mid.md`, `text_qa-gpt.md`, `text_qa-close.md` | builder text QA re-checked (0 failures) |
| `data/beats_tally.py`, `data/beats_tally.txt` | the beat tally |
| `tools/` | the scripts used (strip, sheet, grid, frame difference, r17 comparison, contrast) |
