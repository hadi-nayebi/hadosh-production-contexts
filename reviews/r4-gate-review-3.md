# Gate review 3: render/r3-review.mp4

**Verdict: DO NOT DELIVER.** There are 5 blockers. All measured hard checks pass except the text check, which failed before the render (36 failures in reviews/r4-text.md, all off-frame or already fixed). Most of review 2's blockers are fixed. But the job sequence at 49.8–66.5 s still plays as fading slides. The ten-copies picture at 40.5–42.2 s draws the copies too big. And b11/b12 at 75–92 s still lean on captions. That leaves feedback points a, b, d and f open.

- Render under review: /home/claude/q4/render/r3-review.mp4 (1920x1080, 30 fps, 176.97 s). It corresponds to tree 8ec4be3c.
- Commit 37f2f735 came after the render, and nothing it fixed is visible here. Items listed as "already fixed in 37f2f735" were seen but are not counted as blockers.
- Reviewer: independent, read-only. I wrote only this file and reviews/r4-evidence/review3/.

## Blockers

1. **49.8–66.5 s (S7, S8; b08, b09): the job objects still behave as slides.**
   - **Problem.** Review 2 blocker 1 is only half fixed. The UI cards became Blender sprites, but they are face-on, flat-front renders. The sprite sheet is review3/u2_sprites.png. The objects float unattached in the sky, and every one of them fades in and out.
     - The laptop is a ghost over the river at 50.0 and again at 58.3 (full/t050.00, t058.30).
     - Its answer appears at 53.5. Grey placeholder lines appear under it at 54.5. At 55.5 the screen is wiped back to an empty search bar while the narration continues.
     - The "printed sheet" (paper.webp) is a uniform grey gradient rectangle, with no texture, thickness, curl or shadow. It is blank from 58.3 to 60.0, then shows grey placeholder bars (60.5).
     - "Lease: 12 months …" is cross-dissolved over the bars at 61.2. It is double-exposed, not a page becoming a summary.
     - The tablet and the sheet stand side by side as two flat rectangles: a slide layout.
     - The board leaves as a blank dark slab covering about 45% of the frame (66.0).
   - **Fix.**
     - In units/u2/unit.json, replace `in.preset:"fade"` and `out.preset:"fade"` on p-search, p-voice, p-doc and p-translate with moves that use the river or the camera: ride in along the river path, or a camera pan that finds each object. Keep opacity at 1.
     - Hold p-search-a, the answer, on screen until the pull-back to the wall of screens. Delete the pd-doc placeholder-line steps at 54.5.
     - Re-render assets/u2/paper.webp in tools/blender/u2_objects.py as a real sheet: paper texture, slight curl, cast shadow and a 3/4 angle. Re-render laptop and tablet with an open hinge and a visible side, at 3/4.
     - Replace the pd-doc texture lines with a rendered lease page asset. Animate the summary by folding or condensing that page, not by an opacity dissolve.
     - End p-translate on its last readable state, the Spanish line, as it exits, not on a blank board.

2. **40.5–42.2 s (S5; b06/b07): the ten-copies picture overstates the copies (a correctness issue).**
   - **Problem.** Each of the ten cream copies is drawn about 170 px tall against the month cube's about 260 px, an on-screen ratio of about 0.65. The true public-text/month side ratio is 0.454 (plan/facts.md). This is the same perspective cheat review 2 fixed at 31–37 s (now 0.455, correct). Here it is back, on the "more than ten times" line.
   - The "flatten into slabs and stack" step is not visible: the copies just stream into the cube by 42.2.
   - At 42.0 the loop words fade in, ghosted, over the passing copies. "is" overlaps the small 2024 cube, and "and"/"is" overlap the cube edges.
   - Evidence: grid/x_tencopies.jpg, full/t041.00, t041.50, t042.00.
   - **Fix.** Put the copies at the month cube's depth, the same placement used for the 31–37 s fix. Check with tools/qa/cube_ratio.py that the on-screen side ratio is 0.45 ± 0.03. Animate the flatten-and-stack in the u1 cue for N10. Delay the first loop-word key in unit.json until the last copy has landed (about 42.4 s), so no word appears over a moving cube.

3. **75–92 s (S10, S11; b11, b12): story still carried by captions.**
   - **Problem.** The new plate exists, and the industrial district is there. But:
     - The plate reads as a dark grid or circuit board, not a city: no building massing or height variation at this camera height.
     - b11 ("token network lights every street") is told mostly by U1's cube plus the repeated caption "3.2 quadrillion tokens, one month".
     - On "cognitive" (89.17 s) the plan's "amber network brightens across the city" is not perceptible. Measured luminance: right region 25.8 → 29.8, top band 53 → 60.7, about +15%, mixed with the camera push.
     - The blue fan (from 84.5, slightly before "physical" at 84.89) reads as a fountain spray. The amber fan from the cube (about 88) reads as streams dripping down. Both need the labels to be understood.
     - The plate shift and hanging amber streams at 91.6–93.8 are already fixed in 37f2f735.
   - **Fix.**
     - Re-render assets/u2/city_base.webp with visible block massing and roofs: a lower camera angle, or shadows that show height.
     - Make city_net3 a clearly brighter stage: at least +60% street luminance, with warm bloom on the far districts. Key its step to `@L17.cognitive` with a 0.6 s ramp.
     - Drop the repeated cube caption for b11. Let the lit streets carry "every street".
     - Shape the two fans as directed flows: cold blue lines from the district's power plant, amber lines out from the data centres. No free spray.

4. **13.5–15.5 s (S2 → S3; b02 → b03): the token definition ends in a fade and an empty field.**
   - **Problem.** At 13.5 all definition tiles and labels fade out as translucent ghosts. From 14.0 to 15.5 the frame is a formless particle field with no subject until the swarm gathers into the cube. This is static-after-fade, purposeless particles and an unconnected transition, about 2 s long, at the opening.
   - **Fix.** In units/u1/unit.json, replace the tiles' out `preset:"fade"` with a move into the flood: the tiles become particles that stream toward the gather point. Start the cube gather about 1 s earlier, at `@N03.start-0.5`, so the field always has a forming subject.

5. **Feedback points a, b, d and f are open.** See the reconciliation table. 6 of 23 shots fail the smell audit (S2, S5, S7, S8, S11, S12). Points a, b, d and f close when blockers 1–4 are fixed and the smell audit passes. The two smaller items below should be fixed in the same round:
   - **94.5 s (S12):** the Blender facade fades in, semi-transparent, over the passing cube. Fix: let the camera find the facade (it is already in the plate) instead of an opacity ramp on the facade layer in units/u3/unit.json.
   - **152.15 s (S21):** the whip cut lands on a window that shows the titled paper on the desk, not the stack/ChatGPT state we just left. Fix: render or composite the window-out interior with the ChatGPT stack state, or end U3 on the desk state the window shows.

## Review 2 blockers: status

| # | Review 2 blocker | Status | My evidence |
|---|---|---|---|
| 1 | Flat UI cards, 6.5–13.7, 52–55.5, 58.3–65.5 s | **Open (partly fixed).** The tile card is gone; the tiles float in the flood (full/t008–t013). The job objects are Blender sprites, but face-on, flat, floating, faded in and out; placeholder-line content; flat grey paper. | full/t050.00–t066.00; review3/u2_sprites.png; unit.json presets |
| 2 | Word loop trail crosses words, 42.8–45.5 s | **Resolved.** The ring passes behind the opaque tiles; all six words are legible at 44.0, 45.0 and 45.5. Remaining note: the ring is a soft smear, not tiles. | crops/loop_stack.jpg, loop_044.00–046.00 |
| 3 | Window flat panel plus dissolves, 93.5–97 and 152.1–154.5 s | **Resolved.** There is a 3D facade with recessed lit windows. The push-in at 96.1–96.45 is continuous, and the 96.6/96.7 cut is between matching frames. There is no dissolve on the way out. Two minor items remain: the facade fades in at 94.5, and the interior state changes at 152.15. | grid/x_winin.jpg, full/t094.35–t096.45, t152.00–t154.50 |
| 4 | U4 stage names too small, 163.5–172.5 s | **Resolved.** All stage labels are 68 px (qa/text.json at 167). Ink measured: "agentic systems" 60 px ascender to descender. Contrast 6.2–10.4:1. Readable on the phone sheet. | full/t166–t169; phone-02.jpg |
| 5 | b11/b12 carried by captions, no industrial district | **Partly fixed.** The district exists (from 84.5). The cube is now about 18–20% of the width. But b11 repeats U1's cube and caption, and the "cognitive" brightening is only about +15%. | full/t075.50–t092.00 (blocker 3) |
| 6 | Public-text cube larger than a tenth | **Resolved at 31–37 s:** height ratio 0.455 (cream 284 px / amber front 624 px) against 0.454 true. **Comes back at 40.5–41.8 s** (blocker 2). | full/t031.50, t033.00; grid/x_tencopies.jpg |
| 7 | Feedback a, b, d, f open; 7/23 shots failed | **Open.** 6/23 shots fail. | Smell table |

## Story check, beat by beat (timecodes checked against the cues)

| Beat | Lines (cue s) | What the frame shows | Verdict |
|---|---|---|---|
| b01 | L01 1.60–6.30 | A resin token. The counter runs up to 3.2 quadrillion by 4 s, then "tokens processed every month". | Pass |
| b02 | N02 6.90–12.87 | Word splits into tiles in the flood with no card. Ends 13.5 in a ghost fade. | Fail at the out (blocker 4) |
| b03 | N03 14.07–17.40 | Subjectless field to 15.5, then the swarm gathers into a cube; source line readable (10.6:1). | Weak start (blocker 4) |
| b04 | L03 18.00–22.14 | 2024 cube vs 2026 cube, ×330. Drawn ratio about 0.15, which is correct (true cube root of 1/330 is 0.145). | Pass |
| b05 | L04 23.34–30.28 | Counter steps ×246 → ×327 → ×330. | Pass |
| b06 | L05 31.48–34.09 | Public-text cube 0.455 of the month cube, labelled "≈300 trillion, Epoch AI estimate". | Pass |
| b07 | L06, N10 35.69–44.37 | The ten copies are drawn too big (0.65); no slab step; loop words ghost in over the copies. The loop at 42.5–46 is legible. | Fail (blocker 2) |
| b08 | L08, L09, L12 46.97–57.75 | Laptop search: fades in; answer at 53.5, wiped at 55.5; wall of screens on "billions". | Fail (blocker 1) |
| b09 | L10, L13 58.35–64.95 | Tablet voice reads ("See you at noon."). Flat grey sheet with placeholder bars dissolves to the summary. Board EN → ES reads well. | Fail (blocker 1) |
| b10 | L14 66.65–73.57 | Electricity vs tokens comparison; labels 6.4 and 7.9:1. | Pass |
| b11 | L15, L16 75.07–81.59 | Plate from above, streets light 76.5–77.5. But the cube and its caption repeat U1; it reads as a grid or board. | Fail (blocker 3) |
| b12 | L17 82.79–90.07 | District lights blue at 84.5 (before "physical" at 84.89). The "cognitive" brightening at 89.17 is about +15% and not perceptible; fans read as spray and drips. | Fail (blocker 3) |
| b13 | L18 92.27–99.02 | Years run back to 2017, crane down, facade (fades in at 94.5), continuous push through the window on "attention" at 96.75. | Pass with note |
| b14 | L19 99.62–106.03 | Paper title on the desk, whip cuts with the scramble. | Pass |
| b15 | L20 106.63–111.21 | Next-word bars "(illustrative)". Uses "Once upon a ?", not the plan's boat line: a plan deviation, not a factual error. | Pass |
| b16 | L21, L22 111.81–122.25 | Stack builds; transformer layers. | Pass |
| b17 | N29 122.85–131.18 | Arcs re-weight on "dock" (128.5) and "post" (131.4); readable (7.4:1). | Pass |
| b18 | N30 132.38–137.89 | German result plus 28.4 BLEU held only about 0.85 s (136.0–136.85). Mixed FR/DE board under the "French" label for about 0.2 s at 136.9–137.1. French holds 137.5–138.9. | Pass with note |
| b19 | L23, N32 139.09–151.68 | GPT expansion, ChatGPT hold 149.7–150.5 (intended). | Pass |
| b20 | L24, L25 153.68–171.97 | Window out, then the clusters line 2017 → today with stages at 68 px; promises over the city 169–172. | Pass (continuity note at 152.15) |

## Per-shot smell audit (done again from scratch)

| Shot | Time (s) | Smells found | Result |
|---|---|---|---|
| S1 | 0–6.5 | none | Pass |
| S2 | 6.5–13.7 | Static after fade (tile ghosts at 13.5), then an unconnected crossfade into an empty particle field (14.0–15.5) | **Fail** |
| S3 | 13.7–23 | Particles with no purpose for 14.0–15.5 (counted under S2); rest clean | Pass |
| S4 | 23–37 | none (39.1–39.8 hold is a deliberate wide) | Pass |
| S5 | 37–46.5 | Ten copies at the wrong scale; ghost words fade in over moving copies (42.0); smear ring has little purpose | **Fail** |
| S6 | 46.5–52 | Laptop fades in, ghosted (counted in S7) | Pass |
| S7 | 52–58 | Floating face-on sprite with no scene connection; fade in and out; answer wiped to an empty screen at 55.5; placeholder lines | **Fail** |
| S8 | 58.3–65.5 (to 66.5) | Flat grey fill posing as paper; side-by-side slide layout; placeholder bars; summary dissolve; fades; blank board slab at 66.0 | **Fail** |
| S9 | 65.5–74.5 | none | Pass |
| S10 | 74.5–83 | Board-like plate; repeated caption carries the beat. Marginal; judged with S11 | Pass (marginal) |
| S11 | 83–93 | Fans read as purposeless spray and drips; "cognitive" state change not visible; plate slip and hanging streams at 91.6–93.8 (already fixed in 37f2f735) | **Fail** |
| S12 | 93–97 | Facade fades in, semi-transparent (94.5) | **Fail** |
| S13 | 97–101.2 | none | Pass |
| S14 | 101.2–106.2 | none (whip cut 101.27 clean) | Pass |
| S15 | 106.2–111.4 | none | Pass |
| S16 | 111.4–115.7 | none | Pass |
| S17 | 115.7–131.5 | none | Pass |
| S18 | 131.5–138.9 | Short German hold; 0.2 s mixed-language cross-fade on the board (minor) | Pass with note |
| S19 | 138.9–149.5 | Hold 147.6–148.2 (lit stack); reads as a deliberate beat | Pass |
| S20 | 149.5–152.1 | Intended ChatGPT hold 149.7–150.5 | Pass |
| S21 | 152.1–154.5 | Window interior state differs from the state just left (continuity) | Pass with note |
| S22 | 154.5–172.5 | Clusters cut by the frame edge during the move at 158–160 (minor) | Pass |
| S23 | 172.5–177 | none | Pass |

That is 6 failures out of 23 (review 2 had 7 out of 23).

## Correctness (against plan/facts.md and the script)

- Correct as shown:
  - 3.2 quadrillion per month (Google). 9.7 trillion (May 2024). ×330.
  - About 300 trillion, "Epoch AI estimate (Villalobos et al.)"; "about a tenth of Google's month"; "more than 10 × that estimate, every month".
  - Moon answer (384,400 km).
  - "¿Dónde está la estación?"
  - Vaswani 2017; 28.4 BLEU EN-DE "new record"; 41.8 BLEU EN-FR "best single model".
  - GPT expansion.
  - End card.
- Cube geometry correct at 18–22 s (about 0.15) and 31–37 s (0.455).
- **Wrong picture:** the ten copies at 40.5–41.8 s are drawn at about 0.65 of the month cube's side against 0.454 true (blocker 2). That makes the public-text estimate look nearly 3 times larger by volume than it is.
- Minor framing: the BLEU scores appear right after our example sentence. The scores are for the WMT test sets, not that sentence. The label reads as the paper's result, so this is acceptable. Optional: add "(WMT 2014)".
- Plan deviation, not an error: b15 uses "Once upon a ?" instead of the boat sentence.

## Measured checks

| Check | Measured | Limit | Result |
|---|---|---|---|
| Integrated loudness (my ffmpeg ebur128) | −14.2 LUFS | about −14 | Pass |
| True peak | −1.2 dBTP | ≤ −1.0 | Pass |
| Loudness range | 4.3 LU | — | OK |
| Voice − music (mix report) | lowest line mean 22.0 dB (L08); frame lows 0.4 (L19), 0.7 (L10), 0.8 (L08) under target | ≥ 20 dB | Pass by line mean. Frame lows are brief and were not heard (listen pending) |
| Voice − effects near speech | 16 effects at exactly −20 dB; 4 in gaps | ≥ 20 dB | Pass |
| Noise bed | none found | none | Pass |
| Silence (−50 dB, 0.5 s) | 0–0.74; 79.41–80.60; 81.58–82.57 (designed pause) | no dead air | Pass |
| Frozen frames (−60 dB, 0.5 s) | 39.13–39.77; 147.63–148.17; 149.70–150.47 | intended only | Pass. All read as designed holds. **frozen.txt lists only the last one, so it is incomplete.** |
| Text size and safe area (r4-text.md, before the exemption) | 2910 samples, 36 failures | 0 | **Failed before the render.** Breakdown: p-search-icon ⌕ 39 px is decorative (`texture:true`). pt-flap, pt-en (61.75–62.75), l19-en (106.5) and l22-tiles/n29-ill (131.75) are wholly off-frame. l24-last-wide 3 px past title-safe at 169.0 is already fixed in 37f2f735. Visible-text failures I found: none. AGENTS.md says the check must pass before a render. |
| Contrast (r4-contrast.md) | 147 elements, **4 failures**, not the 0 in the brief: p-search-a 3.6–4.5:1 at 53.25–54.0 | ≥ 4.5:1 | Already fixed in 37f2f735. The file's header names quadrillion-claude-scale.mp4, not r3-review.mp4. My spot checks all pass: end-series 9.5, 2017/today 6.2, "predicting" 10.4, n03-src 10.6, p-search-a at 54.5 4.8, "English" 6.2, n29-ill 7.4, l20-ill 7.8. |
| Cube ratio, public/month (31.5 and 33.0 s) | 0.455 | 0.454 ± 0.03 | Pass |
| Cube ratio, ten copies (40.5–41.8 s) | about 0.65 | 0.454 ± 0.03 | **Fail** (blocker 2) |
| Transcript | 410 words vs 343 published, +19.5%; 176.97 s | ≤ +20%, ≤ 3 min | Pass |
| Seams (seams.jpg and my frames) | Whip cuts at 101.27, 106.32, 111.47, 115.77, 131.57 and 139.02 are clean; 96.70 matches | no jump | Pass. 152.15 state change: blocker 5 note |
| Phone (390 px) | Stage and must-tier text readable. The source tier (about 50 px, e.g. "An explainer series") is about 10 px on the phone. | — | Pass, with a note on the source tier |

**Judgement on the text_check.py exemption (37f2f735).**
- Skipping samples whose box lies wholly outside the frame is sound. Such text cannot be seen, and every off-frame failure above is in that class.
- The `smear > 40` px skip is untested on this data: qa/text.json has no `smear` field, so the exemption never fired here.
- As written, it would also exempt any fast-moving readable text, not only text inside a whip. Limit it to declared whip windows: require the sample's time to fall inside a `whip` cue in the unit's transitions. Log the exempted samples in r4-text.md so the reviewer can see them.

## Feedback reconciliation (the person's review of Dec 13)

| Point | Status | Evidence |
|---|---|---|
| a) animation weak and sparse | **Open, improved.** The U3 desk and U4 are now dense and continuous. U2's jobs still fade in and out as static sprites, and 13.5–15.5 is empty. | Blockers 1 and 4; smell table |
| b) visual storytelling weak | **Open.** The b09 document is placeholder bars; b11/b12 depend on captions; the b07 scale picture is wrong. | Blockers 1, 2 and 3 |
| c) transcript not improved (≤ +20%, ≤ 3 min) | **Resolved.** 410 words (+19.5%), 176.97 s. The lines were restructured into the beat arc. | cues.json, tools/qa/cuetimes.py |
| d) story arc weak and badly executed | **Open, improved.** The window in and out now carry the bridge into 2017 and back without a dissolve. The middle act (75–92) still lands on captions, and the facade fades in. | Blockers 3 and 5 |
| e) HTML video-agnostic compiler + JSON + assets | **Resolved.** engine/ holds no film-specific logic ("quadrillion" appears only in the generic counter formatter and comments). Decisions live in video.json, units/*/unit.json and cues.json; assets are Blender webp. | engine/compiler.js, audio.js, index.html |
| f) next version orders of magnitude better | **Open.** It is clearly better than review 2's render, but 6/23 shots still show slideshow smells. | Smell table |
| Standing rule: nothing objectively incorrect | **Open.** The ten-copies scale (0.65 vs 0.454) is objectively wrong. | Blocker 2 |

## Craft scores (0–5)

| Category | Score | Weakest shot |
|---|---|---|
| Direction | 3 | S10/S11 (b11/b12 need captions to land) |
| Motion craft | 3 | S7/S8 (opacity fades in and out; no arcs or anticipation on the job objects) |
| Visual assets and depth | 3 | S8 (paper.webp flat grey; face-on sprites with no depth). The desk, facade and U1 cubes are strong |
| Legibility | 4 | S5 at 42.0 (ghost words over the cubes) |
| Transitions | 3 | 13.5 (tile ghost fade), 50.0 and 58.3 (object crossfades), 94.5 (facade fade) |
| Audio | 3, listen pending | U4 has no effects except score_tail at 173.6; the U2 jobs and the word loop have no effects; only cascade_m2 at 77.02 in 75–92 |

No category is at 2 or below. Delivery is blocked by the hard checks: the smell audit, open feedback points and a correctness error.

## Good, and where

- 0–6.5 s: the resin token and counter are an immediate, clean hook.
- 18–37 s: the cube comparisons are honest and readable (0.15 and 0.455).
- 42.5–46 s: the word loop no longer crosses its words.
- 62.8–65.5 s: the departure board flap EN → ES is the best of the job objects.
- 96.1–96.7 s: the continuous push through the window, with a matched cut.
- 97–151 s: the desk sequence. Paper titles, whip cuts with the scramble, the next-word bars, arcs re-weighting on "dock"/"post", and the GPT expansion are coherent film, not slides.
- 154.5–172 s: the U4 timeline, with large labels and a clean 2017 → today read.

## Already fixed in 37f2f735 (seen, not counted)

- 53.25–54.0 s: laptop answer contrast 3.6–4.5:1 (r4-contrast.md).
- 91.6–93.8 s: city plate out of register; amber streams hanging during the crane down.
- 61.75–62.75 s: board flap letters present while it rides in (off-frame; text check).
- 31–37 s: cube labels 45 px apart.
- 169.0 s: "agentic systems" 3 px past title-safe.

## Process notes

- reviews/r4-text.md failed (36 failures) and the render was made anyway. AGENTS.md says text_check must pass before a render.
- reviews/r4-contrast.md reports 4 failures and names a different file in its header. Regenerate it on the delivered render.
- reviews/r4-evidence/frozen.txt misses two holds (39.13–39.77 and 147.63–148.17). Regenerate it with the same freezedetect settings and list each hold as intended.

## Evidence (reviews/r4-evidence/review3/)

- `s2/f001–f088.jpg`: every 2 s at 960x540. Frame n is at (n−1)×2 s. `sheet2s-00…14.jpg` are labelled sheets of these.
- `full/tNNN.NN.jpg`: 142 full-size frames.
  - Coverage: 0–15, 30.5–46, 50–66.5, 74.5–97, 101–111.6, 115.5–139.1, 148–155 and 158–176.9 s.
  - Extra frames at 41.5, 41.8, 42.0, 42.2, 94.2–94.8 and 96.1–96.45.
- `grid/g00–g32.jpg`: the full frames, 4 per sheet, in time order.
- `grid/x_tencopies.jpg`: blocker 2.
- `grid/x_winin.jpg`: window in.
- `crops/loop_044.00, 045.00, 045.50, 046.00.jpg` and `crops/loop_stack.jpg`: the word loop.
- `u2_sprites.png`: the four job-object sprites (paper, laptop, tablet, board) as rendered in assets/u2.
