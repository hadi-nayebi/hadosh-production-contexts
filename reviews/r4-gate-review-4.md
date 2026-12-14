# Gate review 4, round 4: quadrillion-claude-scale

**VERDICT: DO NOT DELIVER**

- Render: /home/claude/q4/render/r4-review.mp4. 1920x1080, 30 fps, 176.969 s. Its md5 matches renders/quadrillion-claude-scale.mp4, and the mix report is byte-identical to the builder's.
- Reviewer: independent. I did not build this video.
- Evidence: reviews/r4-evidence/review4/. That folder holds full/ (full-size frames), grid/ (2 s sheets sheet2s-00..10 and comparison strips x_*.jpg), crops/, s2/ and ebur128.txt.
- File name: the brief's report heading says "r4-gate-review-3.md". That file is review 3, and the brief's own list of files to write names r4-gate-review-4.md, so this report is written to r4-gate-review-4.md.

## Blockers

1. **61.03–61.30 s: the lease summary lines overlap each other and the page.** As "12-month lease", "Rent due the 1st" and "60 days' notice" fly from the page into the summary, they cross at readable size (about 74 px):
   - at 61.17, "Rent due the 1st" lies on top of "12-month lease";
   - at 61.27, it lies on "60 days' notice";
   - both sit over the body text of the page.

   Evidence: crops/x_summary_fly.jpg.

   The gate missed it because pd-fly1..3 are flagged `"texture": true`, and text_check never samples texture text. qa/text.json has no pd item at 61.0 or 61.25.

   Fix, in units/u2/unit.json pd-fly1/2/3:
   - stagger the `at` values by at least 0.15 s;
   - give each line a path to its own summary row that never crosses another line's path or box;
   - or cut directly to pd-sum1..3 at 60.78.

   Also set `"texture": false` on pd-fly1..3. In tools/qa/text_check.py, do not exempt texture items whose size is at least the source minimum (48 px).

2. **13.67–13.93 s: the definition tiles still ghost-fade out (review-3 blocker 4 is not resolved).** The tiles and their labels fade in place: at 13.80 and 13.87 they are translucent, with about 4 px of drop. They do not drop into the flood. The gather starts at about 14.0, so the empty field now lasts only about 0.1 s, but the exit is still an opacity fade.

   Evidence: grid/x_tiles_out.jpg, full/t013.67–t014.07.jpg.

   Fix, units/u1/unit.json n02-card `out`: replace `{"opacity":0,"y":140,"blur":6}` (0.5 s, ease in) with a real fall into the flood. That means y of at least +600 px with depth, plus a hand-off of each tile to flood particles, with opacity held at 1 until the tile is under the particles. The alternative is a dissolve-to-swarm whose particles join the 14.0 gather.

3. **75–92 s: the city chapter (b11–b12) is still not directed (review-3 blocker 3 is only partly resolved).**
   - (a) 75.67–75.93 s: a crossfade between two different city renders, the low block city and the overhead beige grid plate. 91.6–92.0 s: a second plate crossfade. Both are unconnected dissolves; neither is a camera move.
   - (b) From 79.5 to 91 s the city reads as a flat grid or circuit plate, not as streets with massing. I saw no low moon.
   - (c) "Cognitive power" (89.17 s): brightness rises from 56.9 to 64.4 across the whole frame (+13%) and by +23% in the lower right, over 89.1–89.6 s. The warm-pixel fraction goes from 0.146 to 0.212. This is visible side by side (grid/x_cognitive.jpg) but is nowhere near the "whole network lights" the beat promises, or the +60% review 3 asked for.
   - (d) The blue "physical power" fan reads as a dome or umbrella of pale tubes over the district, not as a stream that grows and drains (phone-01, 86.5–91.5).
   - (e) "physical power" and "cognitive power" sit over busy grid lines.

   Fixes:
   - one city asset, re-rendered with readable building massing at this camera's angle (the city_net3 plate);
   - a continuous crane in the u2/u3 camera track instead of the 75.7 and 91.6–92.0 dissolves;
   - the gain on the network layer at "cognitive" raised to at least +60%, so the whole city lights rather than only the lower right;
   - the fan geometry changed to directed ribbons that start at the source and end at the destination, not a radial dome;
   - a darkened backing panel or a quiet zone in the plate behind both labels.

4. **51.5–74 s and 100–101 s: flat stand-in assets.**
   - The job river is made of flat vector icon cards (card_search, card_voice, card_doc, card_translate) with roughly 12 px "EN/ES" text.
   - The "billions of searches" wall (56–59 s) is a grid of identical card_search icons. Those are the repeated-icon and vector-outline smells.
   - The 2017 paper at 99.5–101.2 shows grey bars where its body text should be, a flat fill posing as a surface. This is the same smell the lease page had before it was fixed.

   Evidence: crops/chips_054.jpg, crops/billions_057.00.jpg, crops/billions_058.00.jpg, phone-01 at 99.5–100.5.

   Fixes:
   - replace the four card assets with rendered objects at angles (the same treatment the laptop, tablet and clipboard got), or with varied real query and answer thumbnails;
   - build search-field from at least 30 distinct query thumbnails with varied rotation and depth;
   - give the paper asset real set body text (an abstract-style page made like tools/assets/lease_page.py).

5. **53.25 s: the search answer starts before the query has finished.** The answer reads "The Mo" while the query still reads "…is the m". This is a logic error the person will see, and the standing rule says nothing objectively incorrect may reach him.

   Fix: in units/u2/unit.json, move the p-search-a `at` to the end of the p-search-q type-on plus 0.2 s.

6. **The person's Dec 13 points a, b, d and f are still open, and 7 of 23 shots fail the smell audit (S2, S6, S7, S8, S10, S11, S13; review 3 failed 6 of 23).** Round 4 fixed real things: the job objects, the scale of the ten copies, the facade and the window. But the film is not "orders of magnitude better". The weakest stretches (the river at 46–74 s and the city at 75–92 s) are the middle third of the film.

   Fix: blockers 1 to 5 above. Then repeat the smell audit until it reaches 0 failed shots.

Non-blocking but must be fixed in the same pass:
- **23.4–23.9 s:** the ×330 leader line hangs on the screen without its label (grid/x_leader.jpg). Fix: end the leader's `out` together with the label's.
- **frozen.txt under-reports holds.** Its threshold, 0.05 on a 0–255 scale (about −74 dB), is stricter than −60 dB. It misses the 150.07–150.57 hold that ffmpeg's freezedetect at −60 dB finds. Fix: use freezedetect at −60 dB, or a threshold of 0.25/255.
- **No sound effects:** none in the jobs (46–74; there is no flap on the departure board, where the visual begs for one), none at the district, the fans or "cognitive" (82–92), and none in U4 before score_tail. That is an audio gap for points a and b.
- **text_check reports "0 failures" while it skips 778 off-frame, 54 whip-smeared and 122 past-readUntil samples, and every texture item.** See "Exemptions" below.

## Review-3 blockers: status in this render

| # | Review-3 blocker | Status | Timecode and evidence I checked |
|---|---|---|---|
| 1 | 49.8–66.5 s job objects behave like slides | Mostly resolved, with a new defect | I found no opacity fades in 49.8–66.5. The camera finds each object, and the laptop, tablet and clipboard are at 3/4 angles (full/t050–t066). The lease page is real and the three terms are highlighted (61.5–62.5). The answer stays through "billions" (54.5–58.5). The board ends on Spanish (64.5–66.0) and exits at 66.5. New: overlapping fly text at 61.03–61.30 (blocker 1) and the query/answer slip at 53.25 (blocker 5). The river and the wall are still flat icon cards (blocker 4). |
| 2 | 40.5–42.2 s ten copies drawn at 0.65; no slab step; ghost words | Resolved for scale; slab step not visible | At 41.0–41.5, the central face-on copies are 111 px wide and 128–130 px tall, against a month cube of 263 x 261 px. That is a width ratio of 0.42 and a height ratio of 0.49 (the height includes the top face), an average of about 0.456, against the true 0.454 (crops/tencopies_041.27.jpg). The copies swarm in and fill the cube bottom up between 41.8 and 42.37; separate flat slabs are not readable. The loop words arrive after the last copy (42.5). At 42.75, "the", "of" and "to" overlap the cube edges, but they stay legible. |
| 3 | 75–92 s city reads as a grid; "cognitive" only +15%; fans read as spray; caption repeated | Partly resolved; still open | The repeated caption is gone. Some block massing shows at 75–76. The rest is still open: the "cognitive" step is +13% across the frame and +23% in the lower right (grid/x_cognitive.jpg); the blue fan reads as a dome (phone-01, 86.5–91.5); and there are plate crossfades at 75.67–75.93 and 91.6–92.0 (blocker 3). |
| 4 | 13.5–15.5 s tiles ghost-fade into an empty field | Open | Opacity fade in place at 13.67–13.93, with about 4 px of drop. The gap before the gather is now only about 0.1 s (grid/x_tiles_out.jpg). |
| 5 | Points a, b, d, f open; 6/23 shots fail; facade fade at 94.5; window at 152.15 | Sub-items resolved; main item open | 94.5: the building stays at full opacity throughout 92–95, and the camera passes the cube (grid/x_win_in.jpg). 152.15: the window shows the lit layer stack at 152.5–154 (grid/x_win_out.jpg, seams.jpg). Points a, b, d and f are still open, and 7/23 shots now fail. |

## Story check (b01–b20, judged without the narration)

| Beat | Idea | Visible? | Timecode | Note |
|---|---|---|---|---|
| b01 | The number is enormous | Yes | 0–6.5 | One token, the pull-back, the flood, the counter 1 → 3.2 quadrillion. |
| b02 | What a token is | Yes | 7–13.5 | Tiles per word; "cat" = 1; "tokenization" splits into 2 (illustrative). The exit is a fade (blocker 2). |
| b03 | One company's count | Yes | 14–18 | The flood condenses into the cube, with a source line. |
| b04 | ×330 in two years | Yes | 18.5–23.3 | Two cubes and the counter ×1 → ×330. The leader line hangs at 23.6. |
| b05 | All public writing is smaller | Yes | 23.5–31 | The cream cube builds, with its estimate and source. |
| b06 | About a tenth | Yes | 31–34 | The held two-shot reads. |
| b07 | Ten times, again and again | Partly | 40.5–46 | Ten copies at true scale fill the cube and the loop circulates. "Flatten into slabs" is not readable. |
| b08 | Every token does a job | Partly | 47–59 | The search types and answers, then pulls back to the field. The river and the field are flat repeated icons. The answer starts before the query ends (53.25). |
| b09 | Many kinds of job | Yes | 59–66.5 | Voice to text, the lease to a summary (overlap at 61.03–61.30), English to Spanish. |
| b10 | Electricity analogy | Yes | 67–75 | A cold electron stream and a warm token stream, each labelled. |
| b11 | Humanity processes language at this scale | Weak | 75–82.6 | The network reads as a lit grid plate, not as a city. The silence at 79.41–82.57 lands. |
| b12 | Physical, then cognitive | Weak | 84.9–91.5 | The blue district reads as a dome. The "cognitive" lift is too small to read without the narration. |
| b13 | It started with one paper | Yes | 92–99.5 | Back along a timeline 2026 → 2017 → the office window → the desk; the title types on. The paper body is placeholder bars. |
| b14 | Translation was a holy grail | Yes | 101.5–106 | The scramble never settles. |
| b15 | Predict the next word | Yes | 106.6–111.3 | "Once upon a ?" with probabilities (labelled illustrative). Plan deviation: the plan says "I tied my boat". It is not wrong, but the frame is mostly empty for 1 s at 106.6–107.6. |
| b16 | Attention weighs earlier words | Yes | 111.5–126 | The stack builds; the weighted arcs read. |
| b17 | One word changes the answer | Yes | 127.7–131.5 | dock at 128 → horse → post at 131.3; the arcs re-weight. |
| b18 | Records in translation | Yes | 132.4–138.9 | German 28.4 and French 41.8 BLEU, with the WMT 2014 label. |
| b19 | Transformer, still inside today's AI | Yes | 139–152 | The lit stack, then "ChatGPT", with the T expanding (151.2). |
| b20 | Series promise; ring close | Yes | 154.5–177 | Timeline stages, the three promises, the gather into one token, the end card. 169.5–172: the stage labels are gone and the frame is sparse. |

## Slideshow-smell audit (review 3's shot list)

| Shot | Time (s) | Smells found | Result |
|---|---|---|---|
| S1 | 0–6.5 | none | PASS |
| S2 | 6.5–13.7 | static after a fade / unconnected exit: the tiles ghost-fade at 13.67–13.93 | **FAIL** |
| S3 | 13.7–23 | none (note: the orphan leader line at 23.4–23.9) | PASS |
| S4 | 23–37 | none (the rewind disperse at 34.4–36.5 has a purpose) | PASS |
| S5 | 37–46.5 | none (the slab step is not readable, but this is not a smell) | PASS |
| S6 | 46.5–52 | vector outlines for objects and repeated icons: the river of flat card_* icons, with about 12 px EN/ES text | **FAIL** |
| S7 | 52–58 | repeated icons: the wall of identical card_search tiles (56–59) | **FAIL** |
| S8 | 58.3–66.5 | overlapping readable text at 61.03–61.30; flat icon river behind | **FAIL** |
| S9 | 65.5–74.5 | none | PASS |
| S10 | 74.5–83 | unconnected crossfade between two city renders at 75.67–75.93; flat grid plate posing as a city | **FAIL** |
| S11 | 83–93 | the blue fan is a dome; the "cognitive" lift is too weak to read; plate crossfade at 91.6–92.0; labels over busy lines | **FAIL** |
| S12 | 93–97 | none (the facade fade is fixed) | PASS |
| S13 | 97–101.2 | flat fill posing as a surface: grey placeholder bars as the paper's body text (99.5–101.2) | **FAIL** |
| S14 | 101.2–106.2 | none (declared whip at 101.15–101.65) | PASS |
| S15 | 106.2–111.4 | the frame is mostly empty for about 1 s at 106.6–107.6, then fills | PASS (note) |
| S16 | 111.4–115.7 | none | PASS |
| S17 | 115.7–131.5 | none; the thin arcs are about 5 px (pass) | PASS |
| S18 | 131.5–138.9 | none; a brief mixed FR/DE flap at about 137.0 has a purpose | PASS |
| S19 | 138.9–149.5 | none | PASS |
| S20 | 149.5–152.1 | none; the hold at 150.07–150.57 is intended | PASS |
| S21 | 152.1–154.5 | none (the window shows the stack) | PASS |
| S22 | 154.5–172.5 | sparse at 169.5–172 after the stage labels leave; no sound effects | PASS (note) |
| S23 | 172.5–177 | none | PASS |

**7 of 23 shots fail.**

## Correctness

Correct against plan/facts.md and the script:
- 3.2 quadrillion a month (Google, I/O, May 2026);
- 9.7 trillion (May 2024);
- ×330;
- ≈300 trillion tokens of public human text (Epoch AI estimate, Villalobos et al.);
- "about a tenth" and "more than 10×";
- the moon answer: 384,400 km on average, range 363,300–405,500 km;
- the Spanish line;
- Vaswani et al., Google, 2017;
- German 28.4 and French 41.8 BLEU, with the WMT 2014 label;
- GPT = Generative Pre-trained Transformer;
- the cube ratios: 2024 about 0.14; public text 0.455–0.47 against the true 0.454 ± 0.03; the ten copies at about 0.456.

Illustrative labels are present where facts.md requires them: the token split, the next-word bars and the arc thickness. The lease is written for the film.

Wrong or misleading:
- 53.25: the answer types before the query has finished (blocker 5).
- 61.03–61.30: the summary lines overlap and are unreadable (blocker 1). This is a visual error, not a factual one.

## Measured checks

| Check | Builder claim | My measurement | Result |
|---|---|---|---|
| Loudness | −14.2 LUFS, −1.2 dBTP | My own ebur128 run: I −14.2 LUFS, true peak −1.2 dBTP, LRA 4.3 LU (review4/ebur128.txt) | PASS |
| Silence | only the designed pause | Below −50 dB for 0.5 s or more: 0–0.74 (the opening), and 79.41–80.60 and 81.58–82.57 (the designed pause at "think about it") | PASS |
| Voice over music | lowest line mean 22 dB (L08) | Not re-measured. The brief-frame lows are L19 0.4, L10 0.7 and L08 0.8 dB. Listen pending. | Pending |
| Text sizes | 3,626 samples, 0 failures | The spot-checks at the logged timecodes look right. But texture items are never sampled, and pd-fly1..3 overlap at 61.03–61.30. | **FAIL (blocker 1)** |
| Contrast | 149 elements, 0 failures | The spot values agree (c-cog 7.1 at 90.5; n30-de2 5.6; end-series 9.2). Each element is measured at one time only, so a label moving over busy lines (84–91) is not covered. | PASS with a gap |
| Freezes | frozen.txt: only 175.47–176.37 | freezedetect at −60 dB also finds 150.07–150.57 (intended). At −50 dB, near-static stretches: 96.57–98.0, 132.0–133.1 and 149.33–152.0 (all purposeful holds) | Tool under-reports |

## Exemptions

- **Whip exemption: honest.** The 54 exempted samples lie inside declared whip windows (101.15–101.65, 106.20–106.70, 111.35–111.85, 115.65–116.15, 131.45–131.95, 138.90–139.40 and 151.95–152.53). The frames at 101.25, 139.0 and 152.1–152.3 are real smears (seams.jpg).
- **readUntil exemption: mostly honest.** At the listed times (p-search 55.75–58.00, pv-text 60.0, pd-sum 62.75, pt-flap 66.00–68.25) the objects shrink or leave the frame with the camera, and overlap is still checked for them.
- **Texture exemption: not honest.** It is undeclared in the builder's summary. The only items it covers are p-search-icon and pd-fly1..3, and pd-fly1..3 are readable 74 px text that collides at 61.03–61.30. The exemption hid a hard failure.

## Reconciliation of the person's Dec 13 points

| Point | Status | Evidence |
|---|---|---|
| a) animation weak and sparse | Open | Much better from 0 to 46 s and from 92 to 177 s. But the river and the wall (46–59) are flat icons, the city (75–92) is a crossfaded plate with a weak "cognitive" lift and a dome fan, and there are no sound effects at 46–92 s or in U4. |
| b) visual storytelling weak | Open | b11 and b12 do not read without the narration, b07's slab step and b08's river are only partial, and the query/answer order is wrong at 53.25. |
| c) transcript not improved (≤ +20%, ≤ 3 min) | Resolved | 410 words: +19.5% by review 3's measure (DIRECTOR says +19.2%). Length 176.97 s. The new lines (N02, N10, N29, N30, N32) add the token definition, the boat example and the records. |
| d) story arc very weak and badly executed | Open | The ring structure works (token → token), and so does the 2026 → 2017 → today trail (92–154). But the thesis chapter (b11–b12), the centre of the arc, is the weakest part of the execution. |
| e) HTML compiler + JSON decisions + assets | Resolved | engine/, video.json, units/*/unit.json, cues.json and the assets. Every fix above is named as a JSON field or an asset change. |
| f) orders of magnitude better | Open | 7/23 shots fail, against 6/23 in review 3. That is an incremental change, not a step change. |
| Standing rule: nothing objectively incorrect | Not met | 53.25 (the answer before the query ends) and 61.03–61.30 (overlapping text). |

## Craft scores (0–5)

| Area | Score | Weakest shot |
|---|---|---|
| Direction | 3 | S11 (83–93): the thesis does not land visually. |
| Motion craft | 3 | S2 exit (13.67–13.93): the opacity fade. |
| Visual assets and depth | 3 | S7 (52–58): the wall of identical card_search icons. |
| Legibility | 3 | S8 at 61.2: the overlapping summary lines. |
| Transitions | 3 | S10 at 75.67–75.93: the crossfade between two city renders. |
| Audio | 3 | Judged from the numbers only; the listen is pending. Loudness is to spec, the pause is designed, and the voice sits 22 dB or more above the music. No sound effects at 46–92 s or in U4. |

## What is good

- 0–6.5: the opening token → flood → counter has a body and a scale.
- 40.5–42.4: the ten copies are now at true scale and fill the month cube.
- 59–66.5: the voice wave, the lease page with highlights, and the departure board flipping to Spanish are real objects found by the camera.
- 92–99.5: the trail back from 2026 to 2017, through the office window onto the desk, is one continuous move with no facade fade.
- 115.7–131.5: the boat → horse, dock → post arc re-weighting is the clearest explanation in the film.
- 149.5–154: ChatGPT's T expands to "Generative Pre-trained Transformer", and the window shows the lit stack on the way out.
