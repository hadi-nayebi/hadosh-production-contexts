# Gate review 6, round 4: quadrillion-claude-scale

**VERDICT: DELIVER** (no blockers; the human listen is still pending, see Audio)

- Render: /home/claude/q4/render/r6-review.mp4. 1920x1080, 30 fps, 176.969 s, md5 604e83e656a55897d6789b15f41bc23e, identical to renders/quadrillion-claude-scale.mp4. Mix report: /home/claude/q4/render/r6-review.mix.report.json (byte-identical to renders/quadrillion-claude-scale.mix.report.json).
- Reviewer: independent; I did not build this video. Standards: video-review-gate, motion-graphics-explainer, explainer-audio-mix.
- Evidence: reviews/r4-evidence/review6/
  - grid/s06-01..12.jpg: my contact sheets, 2 fps at 480x270, timecoded (the fps filter picks the nearest frame, so labels are within ±0.25 s; every timecode quoted below was checked on an exact full frame);
  - grid/x_*.jpg: labelled full-frame comparison grids (x_open, x_open2, x_usable, x_cubes, x_desk, x_pans, x_board, x_power, x_trans1, x_misc, x_u4, x_seq_172);
  - full/tNNN.NN.png: exact full-size frames; crops/;
  - ebur128.txt, freeze_silence.txt, motion_runs.txt (frame-difference holds and pops, 0.25/255), black_bands.txt, contrast_spot.txt.
- I viewed every builder contact sheet (contact-00..04), phone sheet (phone-00..03) and seams.jpg; they match this render.

All three review-5 blockers are fixed and visible in the picture. I found no new defect that is objectively wrong or fails a hard rule. 0 of 23 shots fail the smell audit (review 5: 3; review 4: 7). The notes below are worth a pass but do not block.

## Blockers

None.

## Notes (not blocking; fix in the next pass if there is one)

1. **66.25–68.2 s: the Spanish board leaves the frame slowly, and a cropped "ación?" hangs at the left edge for about 2 s** (crops/board_edge_seq_066.6-068.7.png). The flaps are logged at 27–42 px with x < 96 (outside title-safe). The builder's text QA exempts it as "after the read window", which is not a rule in the skills. I am not counting it as a blocker: it is a world object the camera passes, its information was already delivered (63.5–66.0), and the eye goes to the new blue stream. But it is the one place where a word fragment sits on the frame edge. Fix, units/u2/unit.json: either clear the flaps as the camera leaves (an `out` on `pt-flap` and `pt-es` at about `@L13.end+0.3`), or end `p-translate` `time` at about 66.4 with a quick exit, or steepen the u2-world camera key so the board clears in 0.5 s or less.
2. **0–2.13 s: the opening token barely moves** (mean frame difference 0.12/255; no voice until "did" at 1.60). It is a listed hold and the counter starts on time, but it is still the slowest first impression in the film. Fix: give `token_hero` in u1 a slow drift or rotation from 0 s.
3. **85–91.5 s: the blue "physical power" ribbons now land on the ground, but right around the plant, so they read as a tent over it rather than power going out to districts** (full/t087.50.png). Fix: put the endpoints of `phys-1..6` further out into the districts.
4. **90.5 s: grid lines still show faintly under "power" in "cognitive power"** (crops/cog_label_090.50.png). **56.6 s: "billions of searches," still sits over the top rows of the wall**, now with a quiet zone behind it (crops/billions_cap_056.60.png). Both are legible: contrast 9.5:1 and 10.3:1 measured.
5. **78.3–84.5 s (S10/S11): the darkest, least-moving stretch outside the listed holds** (mean frame difference 0.40/255). This is the designed silence at "think about it". The cube alone is about 16% of the width, but the plant and cube together span about 50% of the width while "industrialization … physical power" is spoken, so the subject rule passes on the pair.
6. **40.0 s:** the `n10-ten` caption's box is at y 1015–1083 at alpha 0.20 during its rise, so it is outside title-safe for about 0.15 s of the entrance. Negligible.
7. **56.25–58.0 s:** the search answer's text shrinks to 30–41 px as the laptop recedes into the wall (exempted as after the read window). Accepted: it becomes one of the wall's screens, which is the point of the beat.

## Review-5 blockers and notes: status in this render

| # | Review-5 item | Status | My evidence in r6 |
|---|---|---|---|
| B1 | 101.6–106.2 and 131.95–138.9: black void under the translator desk | **Resolved** | grid/x_desk.jpg (101.70, 104.00, 132.00, 138.50): the bottom of the frame is the desk's front panel and two drawers, lit from the same lamp. black_bands.txt: 0 black rows of 108 in both windows, except a single row (the drawer gap) at 105.50 and 132.75–133.25. The bottom 10% has mean luma 20.5–21.0 (it was 1 in r5). |
| B2 | 23.4–26.2: "All" alone for 2.8 s, never spoken | **Resolved** | grid/x_usable.jpg: nothing at 25.80, 26.00 or 26.20; "Usable" at 26.40. "usable" is spoken at 26.20 (cue chain resolved from cues.json). The heading reads "Usable public text written by people" and builds word by word to 28.0. The video.json hold [25.2, 26.3] reason now describes what is on screen. |
| B3 | 37.6–40.3: mostly empty wide frame | **Resolved** | grid/x_cubes.jpg: at 37.50, 38.50 and 39.25 the cube pair spans about 63% of the width. The pull-wide starts at 39.6, under "ten" (39.97). At 40.40 the copies are already streaming out, and at 40.5–41.5 the row of ten spans about 60% of the width (s06-03). |
| n1 | Unblurred job pans 58.17–58.33, 59.97–60.20, 62.73–62.90 | **Resolved** | grid/x_pans.jpg (58.10, 58.30, 60.10, 62.80): a heavy horizontal smear on every pan; no strobe in the frame sequence. |
| n2 | Blue ribbons end in mid-air | **Resolved, with note 3** | full/t087.50.png: all six touch the ground; they cluster around the plant. |
| n3 | Grid lines through "cognitive power"; caption on the wall | **Mostly resolved** | Note 4; both legible. |
| n4 | Wrong reason on hold [145.6, 148.4] | **Resolved** | The reason now says "'Transformer' stays on the lit stack while 'That design is still…' is spoken"; the frames match (s06-10, s06-11). |
| n5 | 0–1.6 s slow first impression | **Open (note 2)** | Mean frame difference 0.12/255 over 1.0–2.2 s. |
| n6 | U4 timeline stroke about 5 px | **Resolved** | crops/u4_path_164.80.png (3x nearest-neighbour): the line is 18–20 px at 3x, so 6–7 px. |

## Story check (b01–b20 from video.json beats, judged with the sound off)

| Beat | Idea | Visible without narration? | Checked at |
|---|---|---|---|
| b01 | The number is enormous | Yes: one token, the flood, the counter 1 → 3.2 quadrillion "tokens processed every month" | 0.0, 3.0, 5.0, 6.0 |
| b02 | What a token is | Yes: the sentence builds tile by tile; "cat" = 1 token; "tokenization" splits, marked illustrative | 7.0, 10.0, 12.5 |
| b03 | One company's count | Yes: the flood gathers into the cube; "Google: 3.2 quadrillion tokens a month" with its source | 14.2–17.5 |
| b04 | ×330 in two years | Yes: the May 2024 cube beside the May 2026 cube; the counter runs to ×330 | 18.5–22.5 |
| b05 | Public human writing is smaller | Yes: the white swarm forms a smaller cube; "Usable public text written by people ≈ 300 trillion tokens" with "Epoch AI estimate" | 26.4–30.5 |
| b06 | About a tenth | Yes: the held pair; "about a tenth of Google's month" | 33.0 |
| b07 | Ten times, again and again | Yes: ten copies stream out and fill the month cube; words orbit it on a ring | 40.4, 41.5, 43.5, 44.5 |
| b08 | Every token does a job | Yes: the cube becomes the river → laptop → query typed → answer → wall of searches | 47.0, 52.5, 54.5, 56.6 |
| b09 | Many kinds of job | Yes: waveform → "See you at noon."; the lease → three highlighted terms; the English → Spanish board | 58.5, 59.5, 61.5, 64.5 |
| b10 | Like electricity, for intelligence | Yes: a blue stream above an amber stream, each labelled | 69–74.5 |
| b11 | Language at this scale | Yes: the stream builds the cube on the city seen from above; the silence lands | 76.5–82.0 |
| b12 | Physical, then cognitive | Yes: the plant lights blue at 85.0; the city lights amber at 89.3 | 87.5, 90.5 |
| b13 | It started with one paper | Yes: 2026 → 2023 → 2017; the token stream enters the lit window; the title types on the page | 93.5–100.5 |
| b14 | Translation was a holy grail | Yes: "I tied my boat at the dock." beside a translation that keeps scrambling and never settles | 102.5–106.0 |
| b15 | Predict the next word | Yes: "Once upon a ?" with "time" on the longest bar, marked illustrative | 108.0–111.0 |
| b16 | Attention weighs earlier words | Yes: the stack builds, then arcs from "?" back to the earlier words, with thickness as weight | 113.0–123.0 |
| b17 | One word changes the answer | Yes: dock at 128.0; boat flips to horse at 129.5; post at 131.0 | 128.0, 131.0 |
| b18 | Records in translation | Yes: German 28.4 BLEU "a new record", French 41.8 BLEU "best single model", WMT 2014 source | 136.0, 138.5 |
| b19 | Transformer, still in today's AI | Yes: "Transformer" on the lit stack as text pours in; ChatGP**T** → "Generative Pre-trained Transformer" | 141.0, 144.0, 151.5 |
| b20 | The series; ring close | Yes: one path from 2017 to today with growing clusters; understand / use / live through; everything converges to one token; the opening number returns | 164.8, 171.5, 172.7, 175.0 |

20 of 20 beats read with the sound off.

## Slideshow-smell audit (review 4's 23 shots, redone from scratch)

Every shot plays in a built place: the night city, the city from above, or the 2017 desk room. Every shot has an ambient layer (city lights, the flood, drifting tiles, the lamp light, the river), and every chapter change goes through a shared element (cube → river, whip, window push-in or pull-out, convergence to the token).

| Shot | Time (s) | Smells | Result |
|---|---|---|---|
| S1 | 0–6.5 | none; the first 2.1 s are nearly still (note 2) | PASS (note) |
| S2 | 6.5–13.7 | none | PASS |
| S3 | 13.7–23 | none; the tiles fall out with blur; the leader exits with its label | PASS |
| S4 | 23–37 | none; the heading is on the spoken word; the "rewind" scatter at 34.4–35.5 is motivated ("let me say that again") | PASS |
| S5 | 37–46.5 | none; the subject holds at about 63% of the width until "ten" | PASS |
| S6 | 46.5–52 | none | PASS |
| S7 | 52–58 | none; the caption sits over the wall's top rows with a quiet zone | PASS (note 4) |
| S8 | 58.3–66.5 | none; the pans are now blurred; the board leaves slowly (note 1) | PASS (note) |
| S9 | 65.5–74.5 | none | PASS |
| S10 | 74.5–83 | none; dark and slow during the designed silence (note 5) | PASS (note) |
| S11 | 83–93 | none; the ribbons land, but as a tent (note 3) | PASS (note) |
| S12 | 93–97 | none | PASS |
| S13 | 97–101.2 | none; the real abstract | PASS |
| S14 | 101.2–106.2 | none; the desk front fills the bottom | PASS |
| S15 | 106.2–111.4 | none; "Once" alone for about 0.3 s, then it fills | PASS |
| S16 | 111.4–115.7 | none | PASS |
| S17 | 115.7–131.5 | none | PASS |
| S18 | 131.5–138.9 | none; the desk front fills the bottom | PASS |
| S19 | 138.9–149.5 | none; a long, slow push on the stack, with the text pour at 142.5–145.5 | PASS |
| S20 | 149.5–152.1 | none (the stack is dimmed behind the type on purpose) | PASS |
| S21 | 152.1–154.5 | none; the pull-out through the window | PASS |
| S22 | 154.5–172.5 | none; the sky is sparse at 154.5–156 and 169.5–172, but the clusters keep growing | PASS |
| S23 | 172.5–177 | none; the cubes rush past the camera and the token emerges (grid/x_seq_172.jpg) | PASS |

**0 of 23 shots fail.**

## Correctness

Checked against plan/facts.md and the cue words, all correct:
- 3.2 quadrillion tokens a month (Google's own count, I/O May 2026);
- 9.7 trillion (May 2024); 3.2e15 / 9.7e12 = 329.9, so "×330" on screen and "more than three hundred times" in the narration;
- ≈ 300 trillion tokens, shown as the Epoch AI estimate (Villalobos et al.) of usable public text;
- "about a tenth" (0.094); "more than 10 ×" (10.7);
- cube sizes in proportion (2024 vs 2026 edge about 7 vs a true 6.9; public text vs month about 2.25 vs a true 2.2);
- the Moon: 384,400 km on average, ranging from 363,300 to 405,500 km;
- "¿Dónde está la estación?";
- "Ich band mein Boot am Steg fest."; "J'ai attaché mon bateau au quai.";
- German 28.4 and French 41.8 BLEU on WMT 2014;
- "Vaswani et al., Google, 2017";
- the abstract text;
- GPT = Generative Pre-trained Transformer;
- the U4 stage names match facts.md, with no dates on the middle stages.

Illustrative markers are present on the token split, the next-word bars and the arc thickness. On-screen words appear on or after their spoken word: "Usable" 26.25 vs "usable" 26.20; "about" 32.0 vs 31.80; "physical power" 85.0 vs 84.89; "cognitive power" 89.25 vs 89.17; "2017" 164.75 vs 164.47.

Simplifications, not errors (unchanged from r5):
- "Google, 2017" for a team that also included Google Research and Toronto, which matches "a team at Google";
- the ten copies visually make up the month cube while the caption says "more than 10 ×".

Nothing on screen is wrong or misleading.

## Measured checks

| Check | Limit | Measured (mine) | Result |
|---|---|---|---|
| Integrated loudness | −14 LUFS | −14.2 LUFS (ebur128.txt) | PASS |
| True peak | ≤ −1 dBTP | −1.1 dBTP (mix report −1.19) | PASS |
| LRA | info | 4.3 LU | — |
| Silences ≥ 0.5 s below −50 dB | designed only | 0–0.74 (open); 79.41–80.60 and 81.58–82.57 (the "think about it" pause) | PASS |
| freezedetect −60 dB, 0.5 s | intended only | 150.07–150.57, inside the listed hold 149.1–152.1 | PASS |
| Frame-difference holds < 0.25/255 for ≥ 0.5 s | each in video.json with a true reason | 21 runs (motion_runs.txt); each lies inside a listed hold: 0–2.3, 19–20, 21.7–22.8, 25.2–26.3, 29.3–34.6, 96.5–98.9, 100.1–101.3, 101.6–103.1, 106.9–107.9, 108.8–111.5, 111.8–113.1, 132.4–134.0, 139.5–142.7, 145.6–148.4, 149.1–152.1, 174.8–177.0. I checked each reason against its frames, and all are true. | PASS |
| Single-frame pops | none outside whips | 111.50, 115.80, 131.60, 152.17: each is inside a declared whip window (111.35–111.85, 115.65–116.15, 131.45–131.95, 151.95–152.53), with blur on both sides | PASS |
| Seams | no jump | seams.jpg and my scan: every scene change is a whip or a push | PASS |
| Black bands | none | 0 (black_bands.txt) | PASS |
| Text QA | 0 failures | builder: 3649 samples, 0 failures. My own scan of qa/text.json (alpha ≥ 0.5, on frame): misses only in declared whips, the receding laptop (56.25–58.0) and the board exit (66.25–68.25; note 1) | PASS with notes 1 and 7 |
| Text size spot-checks | 63 / 48 / 80 px | "physical power" logged 68 px, ink 63 px (ascender to descender); "writing" logged 68, ink 65; end-num 132; secondaries (sources, "illustrative", end-series) 50 px. At phone width the 50 px lines are about 10 px: at the floor, readable on phone-00..03 | PASS |
| Contrast | 4.5:1 (3:1 titles) | builder: 149 elements, 0 failures. Mine (contrast_spot.txt): c-phys 6.5, c-cog 9.5, l12-cap at 56.5 on the wall 10.3, n10-ten 12.5, l04-tag 9.6, end-series 6.1, "2017" (blue) 5.8, ab1 13.0 | PASS |
| Strokes | ≥ 2 px; primary about 6 px | ×330 leader 6–7 px (r5, unchanged); U4 path 6–7 px | PASS |
| Subject size | ≥ 50% W or 60% H | S5 now about 63% W; S10/S11 plant + cube about 50% W (note 5) | PASS |
| Voice − music (per line, mean) | ≥ 20 dB (≈ 22) | lowest 22.0 (L08). Lowest single 10 ms frames: 0.4 (L19), 0.7 (L10), 0.8 (L08) | PASS; listen pending |
| Voice − effects | ≥ 20 dB | lowest per line 43 dB (L21); lowest frame 20 | PASS |
| Gap effects | ≥ 0.3 s from speech, ≥ 10 dB under | rewind 34.41 (0.32 s, 12 dB); whip 131.50 (0.32 s, 12 dB); whoosh_pull 152.05 (0.33 s, 12 dB); whip 91.60 (0.17 s from speech, so it counts as background at 20 dB) | PASS |
| Noise bed | none | none in the mix report or the silences | PASS |

## Reconciliation of the person's Dec 13 points

| Point | Status | Evidence |
|---|---|---|
| a) animation weak and sparse | **Resolved** (residual notes 2 and 5) | No unexplained still stretch (every run under 0.25/255 is a listed, true hold). The S5 gap is filled (37.5–41.5). Fast pans now carry motion blur (58.1–62.8). Every shot has primary, secondary and ambient layers (smell table). The weakest moments are the still first 2 s and the dark silence at 78–84. |
| b) visual storytelling weak | **Resolved** | 20 of 20 beats read with the sound off (table above). |
| c) transcript (≤ +20% net, ≤ 3 min) | **Resolved** | cues.json transcript: net +66 on 343 published words (19.2%); 176.97 s. |
| d) story arc weak, badly executed | **Resolved** | Token → scale → work → thesis (plant blue, city amber, 85–90.5) → 2017 paper through the window → translation, prediction, attention → records → Transformer → ChatGPT → path to today → one token → the number returns. The motif sentence carries U3. |
| e) HTML compiler + JSON decision layer + assets | **Resolved** | Since review 5 (commit d69225a3), every fix is a JSON node (units/u1, u2, u4, video.json holds), an asset (assets/u3/cards.webp via tools/blender/u3_desk.py, manifest), or one generic compiler capability (`mblurAngle`, panel `mblur`) that is video-agnostic. Every note above names its JSON node. |
| f) orders of magnitude better | **Answered** | A gate cannot certify "orders of magnitude"; only the person can. What is measurable: shots failing the smell audit went from 7 (r4) to 3 (r5) to 0 (this render); every review-5 blocker is fixed in the picture; nothing objectively wrong remains on screen. |
| Standing rule: nothing objectively incorrect | **Met** | Correctness section; no blockers. |

## Craft scores (0–5)

| Area | Score | Weakest shot |
|---|---|---|
| Direction | 4 | S10, 78–84: a small cube in a dark city during the silence. |
| Motion craft | 4 | S1, 0–2.1: the token nearly still (0.12/255). Elsewhere eased, blurred and staggered. |
| Visual assets and depth | 3 | S11, 85–91.5: the city-from-above plate reads as a grid at 25% scale, and the blue ribbons read as a tent. |
| Legibility | 4 | S8, 66.25–68.2: the cropped "ación?" at the frame edge. Secondaries sit at the 50 px floor (about 10 px on a phone). |
| Transitions | 4 | S10, 75.45: a whip between two differently built cities (acceptable inside the whip). |
| Audio | 3 | Judged from the numbers only. **The listen is pending**: no human listener has heard this mix. Loudness, peak, separations and gap rules pass. Effect identity (surge, cascade, flaps, rewind) and the 0.4–0.8 dB single-frame dips in L19, L10 and L08 need ears. |

No category is at 2 or below.

## What is good

- 26.2–30.5: the heading builds on the spoken words while the white swarm condenses into its cube.
- 37.5–44.5: the camera holds the pair, then pulls wide exactly as ten copies stream out and fill the month cube.
- 52.0–57.5: the query types, the true answer follows, then the crane up to a varied wall of billions.
- 84.9–90.5: the plant lights blue on "physical"; the whole city lights amber on "cognitive".
- 101.7–138.5: the desk now has a real front, and the motif sentence carries translation, prediction and attention to the records.
- 172.3–174.0: the clusters rush past the camera and one token emerges to close the ring.

## After this review: one change, re-checked (builder's note)

- **Note 1 fixed.** units/u2/unit.json, u2-world camera key at 66.7 s: pos [262,32,96] → [272,32,96], target [305,24,-20] → [314,24,-20] (why_66 added). The camera now swings far enough that the departures board leaves the frame inside the 65.85–66.7 s move. The board is not faded, so it never goes blank on screen (review 3 rule kept). Frames 65.5–67.5 of the new render: the board is whole until 66.0, moving out at 66.3, gone from 66.5. No other field changed.
- **Re-measured on the new render** (renders/quadrillion-claude-scale.mp4, 176.97 s): mix -14.2 LUFS, -1.19 dBTP; gate_frames 0 unintended holds, 176 contact frames, 9 seams; contrast 148 elements, 0 failures; audio report 0 failing rows (human listen pending); text check 3649 samples, 0 failures; cube ratio 0.446 / 0.454 against 0.454; preflight pass.
- Notes 2–7 are left as they are; none breaks a rule.

**Final verdict: DELIVER.** Human listen still pending.
