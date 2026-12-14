# Round 4 · independent gate review of `renders/quadrillion-claude-scale.mp4`

**Verdict: DO NOT DELIVER**

Reviewed by an agent that did not build the film, on Dec 14, from the final render (1920×1080, 30 fps, 176.97 s,
h264 + aac). Frames were extracted with ffmpeg and viewed one by one. I could not listen to the audio, so audio is
judged from the measured numbers only and the human listen is still pending.

## Blockers

1. **31.5–44.4 s, a misleading claim on screen.** The cube label `l04-tag` reads "all public text" and the caption
   `n10-ten` reads "more than 10 × all public text, every month". The Epoch AI figure (≈300 T) is an *estimate of
   the usable (effective) stock* of public human text, not all public text. The header at 27–31 s gets this right
   and the label and caption then drop it. Fix in `units/u1/unit.json`: set `l04-tag` to "usable public text
   (estimate)" and `n10-ten` to "more than 10 × the usable-text estimate, every month".
2. **114.25–116.25 s, the caption is outside title-safe (a measured fail in `reviews/r4-text.md`).** The top of
   `l21-cap` "a new architecture, built around attention" sits at y = 52 px, and title-safe starts at 54. You can
   see it at the top edge in `full/t0114.5.jpg`. Fix: move the y of `l21-cap.at` in `units/u3/unit.json` to 64 or
   lower.
3. **42.8–44.8 s, the readable words are too small and covered.** The `word-loop` words ("the", "of", "to", "in"
   and the rest) are the picture of "the same words, passing through again and again". Their `wordMin` is 40 px.
   On screen the far ones measure about 15–25 px, and the cream `ten-copies` swarm covers them
   (`crops/c044_words.png`). The text QA never sees them, because swarm word labels are not logged. Fix: set
   `word-loop.wordMin` to 63 or more, use fewer and larger tiles, and keep them in front of `ten-copies` or lower
   its opacity during the loop. Then add swarm word labels to the `--qa` text log so that `text_check.py` measures
   them.
4. **74.8–95.3 s (b11–b12), about 20 s that read as a slide.** The month cube becomes a matte, flat brown box: a
   flat fill posing as a surface. It reads as a cardboard carton and breaks the "only warm, luminous material" rule
   for the token. It hangs over an abstract line grid, and the "industrial district" is a few grey bars on a black
   slab. The composition hardly changes for 20 s, and the ideas come only from captions that repeat the narration.
   Evidence: `full/t0078.0.jpg`, `t0085.0`, `t0090.5`. Fix:
   - Draw the cube in this unit with the resin `token`/`token_hero` material (an asset) or as the tile swarm used
     in U1.
   - Replace the grey bars with a real Blender industrial asset (stacks, machines).
   - Give the camera a real move in the u2 camera track.
5. **Transitions are crossfades and 2D card scales, not connected moves.**
   - **74.4–74.8 s:** the river dissolves into a different shot, the cube over the grid (`strips/cut74.jpg`). The
     b10 link "the camera tilts down to the city" is not on screen.
   - **101.3, 106.0, 111.4, 115.7, 131.7 and 138.4 s:** each desk setup dissolves into the next with double-exposed
     text (`full/t0101.3.jpg`, `t0131.7.jpg`).
   - **95.4–96.8 s and 152.2–153.8 s:** the window "push-in" and "pull-out" are a flat window card scaling up and
     down on a flat black wall (`strips/window_in.jpg`, `strips/window_out.jpg`).

   Fix:
   - Replace the u2 74.5 s dissolve with a continuous camera tilt.
   - In u3, move one camera across the one desk plate (dolly between setups), or match-cut on a tile, instead of
     dissolving between scenes.
   - For the window beats, add a 3D facade asset so the camera can truly pass through the window.
6. **Empty frames.**
   - **106.2–106.7 s and 116.0–116.5 s:** a bright, empty desk after a dissolve (`full/t0106.6.jpg`,
     `t0116.1.jpg`).
   - **153.8–154.3 s:** an empty sky (`full/t0154.1.jpg`).

   Fix: set the `in.at` of the next shot's tiles at the start of the dissolve rather than after it, and start the
   U4 path draw at 153.6 s.
7. **92–97 s, the chapter 2→3 bridge (b13) is not what the plan says.** The plan says the stream runs back along a
   timeline from 2026 to 2017 to a page. On screen, only a year counter rolls over the static cube, and "2017" is
   at full brightness for under 0.5 s (95.0–95.4) before it dissolves out (a measured 1.4:1 at 95.5 s). Fix: build
   b13 as planned, with an amber `line3d` thread from the cube back to the window, in u2/u3. Hold the year for at
   least 1 s.
8. **154–172 s, b20 does not show "one ability grew into another".** The abilities along the path are identical,
   unnamed tile clusters (repeated icons standing in for variety). Only the two ends are named, so the growth
   reads as "more tiles". Fix: name each stage in `units/u4/unit.json`, or give each stage its own asset.
9. **Audio design is thin (audio scored 2; the listen is pending).** Loudness and separation pass. But the 177 s
   film has exactly one sound effect, the 0.94 s "rewind" at 34.41 s. Tile landings, the counter, the split-flaps,
   the typing, the cube builds, the stack build and the attention arcs have no sound. The last 3.0 s
   (173.99–176.98) are digital silence under the end card. Fix: add effects to `video.json` `audio` for those
   events, each at least 20 dB under the voice and at least 0.3 s from speech, and extend the score's tail under
   the end card.
10. **Feedback points a, b, d and f are still open** (see the reconciliation table).
    - Low-motion stretches: S10 holds about 20 s. The desk camera is static for about 15 s (116–131.7 s), and
      freezedetect at −60 dB finds near-freezes at 122.4–123.1, 125.6–127.9 and 129.5–131.1 s.
    - Meaning in b11–b13 and b20 is carried by captions, not pictures.

    Blockers 4–8 are the fixes for these.

## Measured checks

| Check | Measured | Limit | Result |
|---|---|---|---|
| Integrated loudness (my `ebur128` run) | −14.2 LUFS (LRA 4.3 LU) | about −14 LUFS | pass |
| True peak (my `ebur128` run) | −1.2 dBFS | ≤ −1 dBTP | pass |
| Voice − music, per line (mix report) | lowest mean 22.0 dB (L08); p10 as low as 15.3 dB | ≥ 20 dB | pass on means |
| Voice − effects | one effect, 0.32 s after the nearest word, 12 dB under the voice | ≥ 20 dB within 0.3 s of speech | pass (just outside the window) |
| Noise bed | none; silence 0–0.74, 79.41–80.60 and 81.58–82.57 (designed), 173.99–176.98 (dead tail) | none | pass; tail is a craft issue |
| Text size (declared nodes, `qa/text.json`) | `tile`/`must` ≥ 63 px; `source` tier 48.7–53 px | the style's own tiers (source ≥ 48) | pass |
| Text size (swarm word labels, not logged) | `word-loop` `wordMin` 40 px, about 15–25 px on screen | ≥ 48 px | **fail** (blocker 3) |
| Title-safe | `l21-cap` y = 52 at 114.25–116.25 | ≥ 54 | **fail** (blocker 2) |
| Contrast (`reviews/r4-contrast.md`) | 149 elements, 0 failures | 4.5:1 (3:1 for numbers) | pass. My spot checks: "An explainer series" at 176.0 s ≈ 10:1; "2017" at 95.5 s ≈ 1.4:1 during its dissolve (blocker 7) |
| Overlap: text crossed by particles | `word-loop` words covered by the `ten-copies` swarm, 43–45 s | none | **fail** (blocker 3) |
| Strokes | attention arcs at least 5 px, timeline line about 4 px, grew-arc 6 px | ≥ 2 px | pass |
| Frozen frames | builder: one, 149.87–150.43. Mine (freezedetect −60 dB, full res): 39.13–39.77, 97.4–98.43, 122.4–123.13, 125.57–127.9, 128.63–129.13, 129.53–131.07, 147.63–148.2, 149.7–150.47 | intended holds only | the builder's list is incomplete. Most of these are near-freezes where only tiny pulses move; see blocker 10 |
| Seams | `seams.jpg` and my strips: no jumps in picture content | none | pass |

**The 149.87–150.43 s hold is acceptable.** It is 0.57 s on "ChatGPT" while the narrator says "ChatGPT"
(149.72–150.56). The amber T and the expansion "Generative Pre-trained Transformer" follow within 1.1 s.

## Story check (each beat, with the narration muted)

| Beat | Idea | Visible without narration? | Checked at |
|---|---|---|---|
| b01 | The number is enormous | yes: the token multiplies into a flood, and the counter runs to 3.2 quadrillion | 0.0, 2.5, 3.5, 5.0 |
| b02 | What a token is | yes: tiles per word; "cat" is 1 token, "tokenization" is 2 | 9.0, 12.5 |
| b03 | One company's count | yes, through the caption: the flood becomes a cube titled "Google: 3.2 quadrillion tokens a month" | 17.5 |
| b04 | ×330 in two years | yes: the two cubes, the dates and the ×330 counter | 21.0 |
| b05 | Public writing is smaller | yes: the cream cube builds, with its estimate and source | 30.5 |
| b06 | About a tenth | partly: the caption says it, but perspective makes the cream cube look about 0.54 of the side (it should be 0.45) | 33.5 |
| b07 | Ten times, again and again | partly: the ten slabs read well (41.5). The "again and again" word loop is illegible (blocker 3) | 41.5, 44.0 |
| b08 | Every token does a job | yes: the river, the typed and answered search, the field of searches | 49.0, 53.5, 56.5 |
| b09 | Many kinds of job | partly: voice → text and EN → ES read; the "long document" is grey placeholder lines | 60.0, 61.5, 64.5 |
| b10 | Like electricity, for intelligence | through the captions only: two streams with labels | 72.0 |
| b11 | Humanity at this scale | **no**: a brown box over a grid, with a caption that repeats the narration | 78.0, 81.0 |
| b12 | Physical, then cognitive power | **no** without the labels: grey bars, then amber grid lines; nothing is multiplied | 85.0, 90.5 |
| b13 | It started with one paper | partly: a year counter, then the paper; the trail is not shown (blocker 7) | 93.0, 95.1, 99.5 |
| b14 | Translation was the holy grail | yes: the output keeps scrambling | 104.0 |
| b15 | Predict the next word | yes ("Once upon a ___" with bars). The plan says the film's own sentence is used here; it is not | 109.5 |
| b16 | Attention weighs earlier words | partly: the stack is unexplained without its caption; the arcs from the blank read well | 114.5, 117.5, 124.0 |
| b17 | Change one word, change the answer | yes: boat → dock, horse → post. The arcs do not re-weight as the plan says (same pattern) | 127.3, 128.5, 131.0 |
| b18 | It worked: records | yes: the same sentence settles into German and French with the BLEU scores | 137.0, 138.2 |
| b19 | Transformer, still in today's AI | yes: the stack lights, text pours in, ChatGPT's T expands | 143.5, 147.5, 151.5 |
| b20 | The series: growth, then three promises | partly: the path grows, but the abilities are unnamed; the promises are words only | 157.0, 165.0, 170.0, 172.5 |

## Slideshow smells, per shot (any smell fails the shot)

| Shot | Time (s) | Smells | Result |
|---|---|---|---|
| S1 hero token, flood, counter | 0–6.5 | none hard; the camera is still for 0–2.5 s (a designed solo) | pass |
| S2 token-definition card | 6.5–13.7 | flat navy card posing as a surface; the card is mostly empty at 7–10 s | fail |
| S3 month cube, 2024 cube, ×330 | 13.7–23 | none | pass |
| S4 public-text cube, tenth, rewind | 23–37 | none | pass |
| S5 ten copies, slabs, word loop | 37–46.5 | small text, and particles cross the text | fail |
| S6 river | 46.5–52 | none (small jump in the sweep at 46.6–46.9) | pass |
| S7 search card, billions field | 52–58 | flat UI card over the city | fail |
| S8 voice/doc/translation cards | 58–65.5 | flat cards; vector lines where the document image belongs | fail |
| S9 electricity vs token streams | 65.5–74.4 | none | pass |
| S10 cube over grid, think about it, power | 74.8–95.3 | unconnected crossfade in; flat fill (matte box); vector-like district; nearly static for about 20 s | fail |
| S11 year roll, window, paper | 95.3–101 | crossfade; no scene (flat black wall); 2D card scaled as a push | fail |
| S12 failed translation | 101–106 | crossfade with double-exposed text | fail |
| S13 next-word bars | 106–111.3 | empty frame after the dissolve (106.2–106.7) | fail |
| S14 stack builds | 111.3–115.8 | title-safe fail on its caption | fail |
| S15 attention, boat/horse | 115.8–131.7 | empty frame at entry; static camera for about 15 s with only small pulses | fail |
| S16 translation success, BLEU | 131.7–138.4 | crossfade with double-exposed text | fail |
| S17 Transformer, text pours in | 138.4–149 | crossfade in; nearly static camera | fail |
| S18 ChatGPT | 149–152.2 | none (the hold is acceptable) | pass |
| S19 window pull-out to the sky | 152.2–154.4 | 2D card scaled as a pull; empty sky for about 0.5 s | fail |
| S20 path 2017 → today | 154.4–172.5 | repeated identical clusters standing in for different abilities | fail |
| S21 return to the token, end card | 172.5–177 | none | pass |

7 of 21 shots pass.

## Correctness

| Item | Finding |
|---|---|
| 3.2 quadrillion/month, Google I/O May 2026 | matches `plan/facts.md`. I could not check it independently here (no network allowed) |
| 9.7 T in May 2024; ×330 | 3.2e15 / 9.7e12 = 330. The volume ratio in JSON is right (sides 2.13 vs 14.74) |
| ≈300 T usable public text, Epoch AI (Villalobos et al.) | the header is correct; the label and caption say "all public text" (**blocker 1**) |
| "about a tenth" / "more than 10×" | 0.094 and 10.7: correct. The cream cube looks too large through perspective (z = 3 vs 0), not a data error |
| Moon 384,400 km on average | correct |
| ¿Dónde está la estación?; Ich band mein Boot am Steg fest.; J'ai attaché mon bateau au quai. | correct |
| Attention Is All You Need, Vaswani et al., Google, 2017 | correct |
| German 28.4 BLEU "a new record"; French 41.8 "best single model"; WMT 2014 | correct. The scores sit beside the motif sentence, which the film does not say the paper translated; the illustrative status of that sentence is not marked (note, not a blocker) |
| Next-word bars; arc thickness | marked "(illustrative)" on screen: correct |
| ChatGPT = Generative Pre-trained Transformer | correct |
| End card "3.2 quadrillion tokens processed every month" | true but it no longer says "by Google". A stand-alone end card reads as a global total. Suggest "…every month, at Google alone" (note) |
| Transcript growth | actual 410 − 345 = +65 words (18.8%); `cues.json` claims +67 (19.4%), and its change table adds up to +68. All are under 20%, but the bookkeeping is wrong (fix the numbers) |
| `plan/DIRECTOR.md` "readable text is never under 63 px" | false: the `source` tier renders at 48.7–53 px in about 25 places. It is within `style.type` (≥ 48), so fix the claim, not the film |

## Reconciliation with Hadi's Dec 13 review

| Point | Status | Evidence |
|---|---|---|
| a) animation weak and sparse | **open** (improved) | More animation now: swarm formations, the rewind, split-flaps, arcs, the stack build. But there are long low-motion stretches: 74.8–95.3 (S10), 116–131.7 (static desk camera; near-freezes 122.4–131.1), 139–148 |
| b) visual storytelling weak | **open** (improved) | U1 and U3 b14–b19 tell the story in pictures. b11, b12, b13 and b20 depend on captions (story table) |
| c) transcript not improved | **resolved** | 5 new lines (N02 definition, N29 attention example, N30 proof, N32 ChatGPT link, N10 rewrite) and 3 edits, each with a reason in `cues.json`. +65 words (18.8%); 176.97 s ≤ 180 s |
| d) story arc weak and badly executed | **open** | The arc now exists as data (`beats` b01–b20) and closes as a ring (token in, token out; 2017 → ChatGPT → today). The executed bridges are weak: b13 is a counter plus a crossfade, and b20 is anonymous clusters |
| e) agnostic HTML compiler + JSON decisions + assets | **resolved** | `engine/` holds no film names; the "quadrillion" in `compiler.js` is a generic number formatter. Decisions with `why` are in `video.json`, `units/*/unit.json` and `cues.json`; `assets/manifest.json` exists. Gap: the QA text log misses swarm word labels |
| f) orders of magnitude better | **open** | 14 of 21 shots fail the smell audit, and three craft categories score 2 |

## Craft scores (0–5)

| Category | Score | Weakest shot | One-line reason |
|---|---|---|---|
| Direction | 3 | S10 (74.8–95.3) | One idea per beat in U1 and U3. The token character turns into a cardboard-looking box in S10 |
| Motion craft | 3 | S19 (152.2–154.4) | Good quint easing and staggered formation builds. Window moves are 2D card scales; long static desk holds |
| Visual assets and depth | **2** | S10 / S11 | The desk is a real lit Blender scene with depth of field (good, 97–152 s). The city is a noisy block plate; cards are flat navy panels; the cube and district are flat primitives; the window wall is flat black |
| Legibility | 3 | S5 (42.8–44.8) | Headline text is large and contrasty. It fails on the word loop, title-safe at 114 s and the 2017 flash. Source-tier lines are about 10 px at phone width (squint) |
| Transitions | **2** | 74.4–74.8 and 131.7 | Most chapter and shot changes are crossfades with double exposure, not shared-element moves |
| Audio (listen pending) | **2** | the whole film | Loudness, peak and separation pass. One effect in 177 s, no event identity, and a 3 s dead tail |

Good, with where:
- **97–152 s:** the 2017 desk is a real lit scene.
- **101–138 s:** boat → dock → horse → post and the scrambling-then-settling translation are clear visual storytelling.
- **18–31 s:** the U1 cube comparisons are true to scale.
- **172.5–177 s:** the ring close on the resin token works.

## Evidence (all under `reviews/r4-evidence/review/`)

- `s2/f001–f088.jpg`: one frame every 2 s at 960×540. `sheet2s-00…14.jpg`: those frames as 6-up sheets.
- `full/tNNNN.N.jpg`: 84 full-size frames: the opening 15 s, every chapter change, every transition (±0.2 s) and
  the closing 10 s. `grid/g00–g20.jpg`: those frames as labelled 2×2 sheets.
- `strips/window_in.jpg`, `window_out.jpg`, `cut74.jpg`, `cut47.jpg`, `cut106.jpg`, `cut116.jpg`: transitions
  at 5–10 fps.
- `crops/c044_words.png` (word loop), `c095_5_year.png`, `c176_series.png`, `c124_arcs.png`, `c165_line.png`.
- I also viewed the builder's `contact-00…04.jpg`, `phone-00…02.jpg` and `seams.jpg`. They match the render.

Note: `git status` showed 42 tracked files under `reviews/r4-evidence/review/` (for example `f_001.00.jpg`)
already deleted before this review started. This review did not delete them.
