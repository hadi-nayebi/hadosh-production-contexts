DO NOT DELIVER

# Round 4 · second independent gate review of `renders/quadrillion-claude-scale.mp4`

Reviewed on Dec 14 by an agent that did not build the film. I used the current render (1920×1080, 30 fps,
176.97 s, written 05:10 UTC), extracted frames with ffmpeg, viewed them, and measured. I did not use the
builder's claims as evidence. I could not listen to the audio, so audio is judged from the numbers and the human
listen is still pending. Evidence is under `reviews/r4-evidence/review2/` (listed at the end).

## Blockers

1. **6.5–13.7 s, 52.0–55.5 s and 58.3–65.5 s: three shots are still flat UI cards (slideshow smell).** The
   `n02-card` (u1), `p-search`, `p-voice-doc` and `p-translate` (u2) are translucent navy rounded panels that float
   over the city.
   - Each card fades in and out as a crossfade. At 58.3 the "billions of searches" caption is double-exposed through
     the voice card.
   - The cards are mostly empty at 7.0–9.0 (three tiles in a 750×320 card), at 52.0–52.4 (an empty search bar) and at
     58.3–59.5 (the right half is empty).
   - The "long document" is drawn as grey placeholder lines (60.0–61.2).

   Evidence: `grid/g01.jpg` (7.5), `strips/cuts_a.jpg` (52.0–52.7), `strips/cuts_b.jpg` (58.3–58.7),
   `grid/g09.jpg` (61.5).

   Fix:
   - Drop the `n02-card` panel and set the sentence tiles directly in the 3D space in front of the flood, in the
     same tile material as the word loop.
   - Replace the three u2 panels with rendered surface assets (for example a phone or screen, and a paper page), added
     to `assets/manifest.json`, which the river delivers to with a camera move rather than a fade.
   - Draw the document as a page asset that folds into the summary.
2. **42.8–45.5 s: the word loop is still covered and hard to read.** The `word-loop` labels are now big enough: 63–80 px
   in `qa/text.json`, which logs them now. But the cream motion-smeared trail runs across the words:
   - "as" at 44.0
   - "with" and "on" at 44.5
   - "with", "on" and "that" at 45.0

   Most loop tiles are blank, labelled words are ghosted by blur, and each word passes only once, so "again and again"
   is not shown. Evidence: `crops/wordloop_stack.jpg` (43.5, 44.0, 44.5 and 45.0).

   Fix in `units/u1/unit.json`:
   - Put a word on every loop tile.
   - Draw the trail behind the labelled tiles, or keep its opacity at 0.3 or less over 42–45.5 s.
   - Turn off the streak on labelled tiles.
   - Slow the loop so that each word passes the camera at least twice.
   - Extend `tools/qa/text_check.py` so that it fails when a swarm crosses a swarm label.
3. **93.5–97.0 s and 152.1–154.5 s: the window is still a flat card and both passes end in dissolves.** `win-facade` is a
   flat dark panel with three dark rectangles (no scene).
   - The push-in scales the window up and then dissolves (96.7–97.0) into a desk that does not match the room seen
     through the glass. The window shows the lamp at lower left beside a white box. The desk shows the lamp at upper
     right and the paper in the centre.
   - The pull-out starts with a dissolve (152.1–152.3), with "ChatGPT / Generative Pre-trained Transformer"
     double-exposed over the window.

   Evidence: `strips/window_in.jpg`, `strips/window_out.jpg`.

   Fix in u2/u3:
   - Replace `win-room` with a render of the same Blender desk plate, seen from the camera path.
   - Let the camera key pass through the glass into that plate with no dissolve. Start the pull-out from that same
     plate.
   - Replace `win-facade` with a facade asset that has depth: sills, a few other lit windows and an edge against the
     sky.
4. **163.5–172.5 s: the U4 stage names carry the beat but are set in the smallest tier and loosely placed.**
   - `ab1-name` "writing", `ab2-name` "conversation" and `ab3-name` "using tools" are the `source` tier, 50 px
     (`qa/text.json`). That is about 10 px at phone width: you have to squint in `phone-02.jpg` and `contact-04.jpg`.
   - The two end stages, `l24-first-wide` and `l24-last`, are 68 px amber, so the five stages use two different
     styles.
   - `l24-last` "agentic systems doing jobs" sits at the top of the frame (box y ≈ 140–208), about 250 px above the
     cluster it names.
   - `l24-first-wide` "predicting the next word" (x 220–992, y 716–787) runs under "writing" (x 529–689, y 636–686), so
     it is unclear which stage each label names.

   Evidence: `grid/g26.jpg`, `grid/g27.jpg` (165, 167, 169, 170, 171).

   Fix in `units/u4/unit.json`:
   - Set all five stage labels to one tier and style of at least 63 px (the `ab*-name` labels to 68 px, the same as
     `l24-*`).
   - Give them one style and the same offset under their own cluster.
   - Anchor "predicting the next word" to the 2017 cluster and "agentic systems doing jobs" to the today cluster.
5. **75–92 s (b11, b12): the ideas still come from captions.**
   - b11 ("humanity now processes language at this scale") re-forms U1's month cube with the caption "3.2 quadrillion
     tokens, one month". Nothing on screen shows "humanity" or "the city lit by tokens", as the plan has it.
   - b12: "physical power" is a thin pale-blue particle fan in the lower-left corner. There is no industrial
     district.
   - The cube is about 6% of the frame width at 84–92.
   - Without the labels, the two eras do not read.

   Evidence: `grid/g12.jpg`, `grid/g13.jpg`. Fix in u2:
   - Add the industrial-district asset (Blender: chimneys, works and rail) and light it cold blue on "physical power",
     with its fan at the same scale as the amber fan.
   - Frame both fans in one move with the camera keys.
   - For b11, show the token network lighting the streets from above, as `beats.b11.visual` says, rather than the cube
     again.
6. **30–37 s (b05, b06), correctness of the scale picture: the public-text cube looks bigger than a tenth.** In
   `units/u1/unit.json`:
   - The `public-text` box (size 6.69) is centred at z = 3.
   - The month cube (`flood`, side 14.74) is centred at z = 0.

   The cream cube is therefore nearer the camera, and perspective enlarges it. On screen at 31.5 s its side measures
   0.48 (height) to 0.54 (width) of the month cube's, against a true 0.454. That pictures roughly a ninth to a sixth of
   the volume while the caption says "about a tenth". Evidence: `full/t031.5.jpg`, `grid/g04.jpg`.

   Fix: centre the `public-text` box at z = 0, the depth of the month cube, or use a camera key square to both. Then
   measure the on-screen side ratio again (target 0.45 ± 0.02).
7. **The Dec 13 feedback points a, b, d and f are still open** (reconciliation table below). Blockers 1–6 are the fixes.
   The gate also fails on its hard rule: 7 of 23 shots carry a slideshow smell.

## Earlier blockers (reviews/r4-gate-review.md), checked in this render

| # | Earlier blocker | Status | What I checked here |
|---|---|---|---|
| 1 | "all public text" wording | **resolved** | The label reads "usable public text (estimate)" (28.5–36 s). The caption reads "more than 10 × that estimate, every month" (40–42 s). `grid/g04.jpg`, `g05.jpg` |
| 2 | `l21-cap` outside title-safe | **resolved** | Its top is at y = 67 at 115.75 (title-safe starts at 54). In `qa/text.json`, every on-screen element stays inside title-safe, apart from two that are mid-transition: `pt-flap` at 62.75 and `l22-tiles` during the whip at 131.5 |
| 3 | word loop too small and covered | **open** (size fixed) | 63–80 px, and now logged. The trail still crosses the words at 44.0–45.0 (blocker 2) |
| 4 | 74.8–95.3 reads as a slide | **partly resolved** | The stream peels off and builds the cube with a moving camera (74.5–79), and there are two fans and a counter. There is no matte box any more and no 20 s static hold. The physical-power side and the b11 idea are still weak (blocker 5) |
| 5 | crossfades and 2D card scales | **partly resolved** | The six desk changes are now cuts hidden in motion-blurred whips (101.15, 106.2, 111.35, 115.65, 131.5, 138.9; `seams.jpg`, `grid/g17–g19`). River to cube is continuous (74.5–76). The window in and out still end in dissolves (blocker 3). Crossfades remain at 13.5–14.0, 52.0, 58.3 and 65.5–66.0 |
| 6 | empty frames | **resolved** | At 106.8 "Once" lands as the whip ends. At 116.3 the sentence is building ("I", "tied"), about 0.4 s of a sparse desk. At 153.8–154.3 the facade and city are in frame, not an empty sky. `grid/g18.jpg`, `g20.jpg`, `g25.jpg` |
| 7 | b13 bridge not built | **resolved** | An amber thread runs from the cube to the window (94.2–96.6). "2017" holds 95.0–96.8 (1.8 s) at more than 10:1. `grid/g15.jpg`, `strips/window_in.jpg` |
| 8 | b20 stages unnamed | **resolved in substance** | Five stages are named on screen from 163.5 s. Their tier and placement are a new blocker (4) |
| 9 | thin audio, dead tail | **resolved for gating (listen pending)** | `video.json` `audio.effects` has 20 entries: the earlier rewind, 18 new events and the `score_tail` chord. The builder's "20 added plus a chord" overcounts by two. silencedetect finds no silence at the end (the chord runs 173.6–176.97). Still no effects on the U1 cube builds (14–40), the word loop, the search typing, the card jobs or anything in U4 (154–172) |
| 10 | feedback a, b, d and f open | **open** | see below |

## Measured checks

| Check | Measured | Limit | Result |
|---|---|---|---|
| Integrated loudness (my `ebur128` run on the MP4) | −14.2 LUFS, LRA 4.3 LU | about −14 | pass |
| True peak (my run) | −1.2 dBFS | ≤ −1 dBTP | pass |
| Voice − music per line (mix report) | lowest mean 22.0 dB (L08). Single-frame lows go down to 0.4 dB (L19), 0.7 (L10) and 0.8 (L08) | mean ≥ 20 dB | pass on means. The frame lows should be checked in the listen |
| Voice − effects | 16 effects placed exactly at the 20 dB limit while overlapping speech; 4 in gaps | ≥ 20 dB | pass. At exactly −20 dB under speech, several may be inaudible (listen pending) |
| Noise bed / dead air | no bed. Silences at 0–0.56 (opening), 79.47–80.55 and 81.67–82.43 (the designed "think about it") | none | pass |
| Text size (`qa/text.json`, 2684 samples) | lowest 48.3 px (`pv-label`). The `source` tier is 48–53 px; `must` and `tile` are at least 63 | the style's tiers | pass by the style's numbers. But story-bearing labels sit in the `source` tier, about 10 px at phone width (blocker 4) |
| Title-safe | `l21-cap` top 67. `end-series` bottom margin 9.6 px. All inside while settled | ≥ 0 | pass |
| Contrast (`r4-contrast.md`: 144 elements, 0 failures) | My spot checks: "physical power" (86 s) 9.2:1; "3.2 quadrillion tokens, one month" (82) 13.4:1; "writing" (167.5) 10.3:1; "An explainer series" (176) 10.2:1; "understand" (171) 13.8:1 | 4.5:1 | pass |
| Text crossed by particles | the word-loop trail crosses the words at 44.0–45.0 | none | **fail** (blocker 2) |
| Double-exposed text | "billions of searches…" through the voice card at 58.3. German → French score labels at 136.93–137.07 (5 frames). "ChatGPT" over the window at 152.2 | none | **fail** (blockers 1 and 3; the 137 s swap is minor) |
| Strokes | arcs ≥ 5 px; trail and timeline about 4 px | ≥ 2 px | pass |
| Frozen frames (freezedetect −60 dB, 0.5 s, 480 px) | 39.13–39.77, 97.40–98.43, 147.63–148.17 and 149.70–150.47 (the ChatGPT hold, intended). The builder's `frozen.txt` lists only 149.87–150.47 | intended holds only | minor: short near-holds. The desk freezes of the first review (122–131 s) are gone |
| Seams | the cut points in `seams.jpg` and my strips show no jump in content | none | pass |

## Story check (narration muted)

| Beat | Idea | On screen without narration? | Checked at (s) |
|---|---|---|---|
| b01 | The number is enormous | yes: one token, then a flood, and a counter to 3.2 quadrillion | 0.5, 2.5, 3.5, 6.5 |
| b02 | What a token is | yes: a tile per word; "cat" is 1 token, "tokenization" is 2. It sits on a flat card | 9.0, 12.0 |
| b03 | One company's count | yes, through the caption "Google: 3.2 quadrillion tokens a month" over the cube | 16.5, 17.5 |
| b04 | ×330 in two years | yes: two cubes, their dates and the ×330 counter | 20.0, 22.0 |
| b05 | Public writing is smaller | yes: the cream cube builds, with "usable public text (estimate)" and its source | 28.0, 31.5 |
| b06 | About a tenth | partly: the caption says it, but perspective makes the cream cube look larger (side ratio 0.48–0.54, not 0.454; blocker 6) | 31.5, 33.0 |
| b07 | Ten times, again and again | partly: the ten slabs read (41.5); the loop is covered and does not repeat (blocker 2) | 41.5, 44.0, 44.5 |
| b08 | Every token does a job | yes: the river, the typed and answered search, the field of searches | 47.5, 54.0, 57.0 |
| b09 | Many kinds of job | partly: voice → text and EN → ES read. The document is placeholder lines first. All three are flat cards | 60.0, 61.5, 65.0 |
| b10 | Like electricity, for intelligence | through the labels: two streams | 73.0, 74.0 |
| b11 | Humanity at this scale | **no**: U1's cube again, with a caption | 78.0, 80.0, 82.0 |
| b12 | Physical, then cognitive power | **weak**: the amber fan reads; the physical side is a small corner fan with no district | 86.0, 90.0, 91.0 |
| b13 | It started with one paper | yes: the year rolls 2026 → 2017 and a thread runs from the cube into a lit window | 93.5, 94.5, 95.5, 96.5 |
| b14 | Translation was a holy grail | yes: the output keeps scrambling | 104.0, 106.1 |
| b15 | Predict the next word | yes: "Once upon a ?", with bars marked illustrative | 108.5, 111.2 |
| b16 | Attention weighs earlier words | partly: the stack needs its caption. The arcs from "?" read | 114.5, 120.0 |
| b17 | Change one word, change the answer | yes: boat → dock, horse → post, with the arcs re-weighted (128 vs 131.4) | 124.0, 128.0, 131.4 |
| b18 | It worked: records | yes: the same sentence settles into German and French, with the scores | 136.0, 137.5 |
| b19 | Transformer, still in today's AI | yes: the stack lights, text pours in, and the T of ChatGPT expands | 139.5, 145.0, 152.0 |
| b20 | One ability grew into another; three promises | partly: the clusters grow along a line and the stages are named, but the labels are small and loose (blocker 4). The promises are words | 165.0, 171.0, 172.0, 175.0 |

## Slideshow smells, per shot (any smell fails the shot)

| Shot | Time (s) | Smells | Result |
|---|---|---|---|
| S1 hero token, flood, counter | 0–6.5 | none | pass |
| S2 token-definition card | 6.5–13.7 | flat fill as a surface; mostly empty 7–9; crossfade out | **fail** |
| S3 month cube, 2024 cube, ×330 | 13.7–23 | none (an orphan ×330 connector line stays without its label for about 1 s at 23.0–24.0; minor) | pass |
| S4 public-text cube, tenth, rewind | 23–37 | none | pass |
| S5 ten copies, slabs, word loop | 37–46.5 | particles cross text; blank tiles | **fail** |
| S6 river | 46.5–52 | none | pass |
| S7 search card, field | 52–58 | flat card; crossfade in; empty at 52.0–52.4 | **fail** |
| S8 voice / document / translate cards | 58.3–65.5 | flat cards; crossfade with double-exposed text; placeholder lines for the document | **fail** |
| S9 electricity and token streams | 65.5–74.5 | none | pass |
| S10 stream → cube, "think about it" | 74.5–83 | none (it repeats the U1 picture; a story issue, blocker 5) | pass |
| S11 physical and cognitive power | 83–93 | none strict. The subject is small (the cube is about 6% of the width) | pass (weak) |
| S12 year roll, trail, window push | 93–97 | flat facade panel; ends in a dissolve | **fail** |
| S13 paper on the desk | 97–101.2 | near-hold 97.4–98.4 | pass |
| S14 failed translation | 101.2–106.2 | none | pass |
| S15 next-word bars | 106.2–111.4 | none | pass |
| S16 stack builds | 111.4–115.7 | none | pass |
| S17 attention, boat and horse | 115.7–131.5 | none (the camera drifts and the arcs move) | pass |
| S18 translation success, BLEU | 131.5–138.9 | a 5-frame cross-dissolve of the score labels (minor) | pass |
| S19 Transformer, text pours in | 138.9–149.5 | near-hold 147.6–148.2 | pass |
| S20 ChatGPT | 149.5–152.1 | an intended hold | pass |
| S21 window pull-out | 152.1–154.5 | dissolve in with double-exposed text; flat facade | **fail** |
| S22 path, stages, promises | 154.5–172.5 | small text on the labels that carry the idea | **fail** |
| S23 return to the token, end card | 172.5–177 | none | pass |

16 of 23 shots pass. Seven fail.

## Correctness

| Item | Finding |
|---|---|
| 3.2 quadrillion a month, Google, I/O May 2026; 9.7 T in May 2024; ×330 | Matches `plan/facts.md`; 3.2e15 / 9.7e12 = 330. I could not check the keynote itself (no network) |
| ≈ 300 T usable public text, Epoch AI estimate | The label, header and caption now all say usable and estimate. Correct |
| About a tenth, more than 10× | The numbers are correct (0.094 and 10.7). The picture is not: the sides are 14.74 and 6.69 in the JSON (0.454), but the cream cube sits 3 units nearer the camera and reads 0.48–0.54 on screen (blocker 6) |
| Moon 384,400 km on average; ¿Dónde está la estación?; the German and French sentences | correct |
| Attention Is All You Need, Vaswani et al., Google, 2017; 28.4 BLEU "a new record"; 41.8 BLEU "best single model"; WMT 2014 | correct |
| Next-word bars, arc thickness, the token split | marked "(illustrative)" on screen. Correct |
| ChatGPT = Generative Pre-trained Transformer | correct |
| End card "3.2 quadrillion tokens processed every month by Google" | correct (fixes the first review's note) |
| Series stages (next word → writing → conversation → using tools → agentic systems) | an illustrative public sequence with no dates on screen. Acceptable |
| The motif sentence beside the WMT scores (131.5–138.9) | could read as if the paper translated that sentence. Not false; a small "(our example sentence)" under "English" would remove the doubt. Note, not a blocker |
| Transcript growth | 409 words now, against 343 published: +66 (19.2%). The change table sums to +66. Verified |
| Builder's sound claim | "20 effects added plus a held chord" is not right. There are 20 entries in total, including the old rewind and the chord, so 18 new events and the chord |

All numbers and words on screen are correct. The only correctness failure is the scale picture at 30–37 s (blocker 6).

## Reconciliation with the Dec 13 review

| Point | Status | Evidence |
|---|---|---|
| a) animation weak and sparse | **open, much improved** | Every chapter now moves: the swarm builds, the river, the fans, the whips, the arcs re-weighting and the path growing. The desk near-freezes are gone (freezedetect). The flat cards in S2, S7 and S8 are still static panels that only type (blocker 1) |
| b) visual storytelling weak | **open, improved** | b13, b17, b18 and b19 now tell the story in pictures. b11 and b12 depend on captions, and b20's stage labels are too small to carry it on a phone (blockers 4 and 5) |
| c) transcript not improved; at most +20%; up to 3 min | **resolved** | 5 new lines and 6 edits, each with a reason in `cues.json`. +66 / 343 = 19.2%. 176.97 s |
| d) story arc weak and badly executed | **open, improved** | The ring now executes: token → cube → river → cube → thread to 2017 → desk → ChatGPT → back out of the window → path → token. Weak links: b11 repeats U1, b12's physical side, and the window dissolves (blockers 3 and 5) |
| e) agnostic HTML compiler, JSON decision layer, assets | **resolved** | `engine/` holds no film-specific names; "quadrillion" appears only in the generic number formatter. The new facade, room, effects and stage names are all JSON fields or assets (`units/u2`, `units/u4`, `video.json` `audio.effects`) |
| f) orders of magnitude better, not incremental | **open** | 7 of 23 shots still fail the smell audit, and the hard measured checks fail on text crossed by particles and on double exposure. Better than the first gate, but not yet the leap that was asked for |

## Craft scores (0–5)

| Category | Score | Weakest shot | Reason |
|---|---|---|---|
| Direction | 3 | S10/S11 (75–92) | One idea per beat in most of U1 and U3, and the character is consistent. b11 repeats U1, and b12's contrast is carried by labels |
| Motion craft | 3 | S5 (42.8–45.5) | Quint swarm formations, real whips with blur, arcs that re-weight. The word loop is a smear across its own words, and the window push is a scale plus a dissolve |
| Visual assets and depth | 3 | S7/S8 (52–65.5) | The 2017 desk is a real lit Blender scene with depth of field, and the resin token is good. The UI cards, the facade and the document placeholder are flat |
| Legibility | 3 | S22 (163–172) | Headlines are large at 9–16:1. The word loop is crossed; the stage labels are about 10 px on a phone |
| Transitions | 3 | 96.7 and 152.1 | Whips and continuous moves now connect most shots. Dissolves remain at the window, the cards and 13.5 s |
| Audio (listen pending) | 3 | U4 (154–172) | Loudness, peak and separation pass; there is a held end chord and 18 new foley events in U3. U1 builds, the U2 jobs and all of U4 are unscored by effects, and 16 effects sit exactly at −20 dB under speech |

No category is at 2 or below. The gate fails on the hard smell audit and on the measured text-crossing check.

Good, with where:
- 74.5–79 s: the river peels off and builds the month cube in one continuous move.
- 93.5–96.6 s: the amber thread from 2026 to the 2017 window works as the bridge.
- 101–139 s: the desk sequence (scramble, next word, boat/dock, horse/post, the records) is clear, and the whips
  connect it.
- 172.5–177 s: the ring close on the resin token, with the source named on the end card.

## Evidence (all under `reviews/r4-evidence/review2/`)

- `s2/f000–f087.jpg`: one frame every 2 s at 960×540. `sheet2s-00…14.jpg`: those frames as labelled 2×3 sheets.
- `full/tNNN.N.jpg`: 118 full-size frames: the opening 15 s, every chapter change, every transition (±0.2–0.5 s) and
  the closing 10 s. `grid/g00–g29.jpg`: those frames as labelled 2×2 sheets.
- `strips/window_in.jpg`, `window_out.jpg`, `cuts_a.jpg` (13.3, 45.3, 51.5), `cuts_b.jpg` (55.5, 57.8, 65.3),
  `s136.jpg`, `n4110.jpg` and `n4098_labels.jpg` (the score-label swap, frame-accurate).
- `crops/c43.5…c45.0_words.jpg` and `crops/wordloop_stack.jpg` (the word loop).
- I also viewed the builder's `contact-00…04.jpg`, `phone-00…02.jpg` and `seams.jpg`. They match the render.
  `frozen.txt` is incomplete (see the measured table).
