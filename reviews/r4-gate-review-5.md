# Gate review 5, round 4: quadrillion-claude-scale

**VERDICT: DO NOT DELIVER**

- Render: /home/claude/q4/render/r5-review.mp4. 1920x1080, 30 fps, 176.969 s. md5 98cad1fa2252c6ab391dd8cf7d62a7bc, identical to renders/quadrillion-claude-scale.mp4.
- Reviewer: independent. I did not build this video. Standards used: video-review-gate, motion-graphics-explainer, explainer-audio-mix.
- Evidence: reviews/r4-evidence/review5/:
  - grid/s05-01..12.jpg: my own contact sheets, 2 fps at 480x270, with timecodes;
  - grid/x_*.jpg: labelled full-frame comparison grids;
  - grid/x_frames_1797.jpg and x_frames_1879.jpg: exact frame sequences;
  - full/: full-size PNGs;
  - crops/;
  - ebur128.txt, freeze_silence.txt, motion_runs.txt (frame-difference holds and fast moves), black_bands.txt.

The film is much better than the review-4 render. Five of the six review-4 blockers are fixed in the picture. But three new or previously missed defects are visible, and 3 of 23 shots fail the smell audit. The standing rule (nothing objectively wrong reaches him) is not met.

## Blockers

1. **101.6–106.2 s and 131.95–138.9 s: a black void fills the bottom of the frame in both translator shots (S14, S18).**
   - Measured: frame rows from about y = 900 to 1080 (17% of the frame) have luma 1/255 (black_bands.txt; the bottom 19/108 rows at 101.5–106.25 and 17/108 at 131.75–139.0).
   - It reads as the edge of the set: the camera sees past the front of the desk into nothing (grid/x_transl.jpg).
   - Cause: the plate itself. assets/u3/cards.webp (desk_cards) has 245 black rows at its bottom.
   - Fix: re-render desk_cards (tools/blender/u3_desk.py) with the desk's front edge and apron, or the floor, filling the bottom of the frame, and update its manifest sha256. A stopgap is to enlarge or shift the `box` of `cards-plate` and `cards-plate-30` in units/u3/unit.json so that the 245 black rows fall below the frame, then re-check the card text positions.
2. **23.40–26.20 s: the word "All" hangs alone at the top of the frame for 2.8 s, and it is never spoken.**
   - The narration (L04) says "to understand the scale, consider this: the usable public text…". "usable" is at 26.20 s.
   - On screen, the heading reads "All usable public text written by people". "All" types on at 23.4 s, as "to understand" begins, and then waits (grid/x_pub.jpg, contact-00).
   - The video.json hold [25.2, 26.3] gives the reason "'All usable public text' types on". That is not what the frame shows: only "All" is on screen.
   - Fix, units/u1/unit.json `l04-what`: make the text match the speech ("Usable public text written by people"), or give it `"in": {"at": "@L04.usable"}`. Then correct the reason on that video.json hold.
3. **37.6–40.3 s (S5): a mostly empty frame while N10 is spoken.**
   - Narration: "Every month, Google alone processes more than ten times that whole estimate."
   - On screen: the camera pulls wide over the city, and the three cubes shrink to about 527x274 px: 27% of the frame's width and 25% of its height (full/t0038.50.png, grid/x_pub.jpg). That is below the 50%-width / 60%-height rule for the subject.
   - For about 3 s the frame is sky and city floor, with nothing changing but the drift; the hold at 39.0–40.0 is under 0.25/255. This is exactly the "sparse" the person complained about.
   - Fix (u1 camera keys, 37.4–40.3): keep the cubes at 50% or more of the width until the ten copies enter, and pull wide only as they arrive. Or start the copies' fly-in on "Every" (@N10.Every, 37.40) so the wide frame has its subject moving in it.

Not blocking, but fix in the same pass:
- **Unblurred fast moves at 58.17–58.33, 59.97–60.20 and 62.73–62.90 s.** The camera moves 200–400 px per frame with no motion blur, so the move strobes (grid/x_frames_1797.jpg, x_frames_1879.jpg; motion_runs.txt). Cause: u2-world `pos` keys 57.6→58.6, 59.75→60.4 and 62.55→63.15 use inoutquint easing and have no `mblur`. Add `tracks.mblur` keys over those moves, as the whips have, or soften the easing.
- **85.5–91.5 s: the six blue "physical power" ribbons fan up from one chimney.** Some end in mid-air near the cube (crops/phys_fan_087.50.jpg). They read as a fountain, not as power delivered to districts. The amber ribbons do land. Fix: the endpoints of phys-1..6, onto districts on the ground.
- **90.5 s: the grid lines still show through the letters of "cognitive power"** under its feathered backing (crops/cog_label_zoom_090.50.png). It is legible. A stronger `backing` on c-cog would fix it.
- **56.4–56.8 s: the "billions of searches," caption sits on the top rows of the search wall** (crops/billions_cap_056.60.png).
- **The reason given for the video.json hold [145.6, 148.4] ("text tiles pour into the stack") is wrong after 145.5 s.** The pour has ended by then; only the glow changes.
- **0–1.6 s: no voice, and the token barely moves** (mean frame difference 0.10/255). A slow first impression.
- **U4 timeline stroke: about 5 px.** The primary-stroke rule asks for about 6 px.

## Review-4 blockers and notes: status in this render

| # | Review-4 item | Status | My evidence in r5 |
|---|---|---|---|
| 1 | 61.03–61.30 summary lines overlap | **Resolved** | 60.80, 61.00, 61.25, 61.50 (grid/x_lease.jpg): "60 days' notice" lands, then "Rent due the 1st", then "12-month lease". No line crosses another. pd-fly is now logged and overlap-checked (r4-text.md lists it as texture at 48 px or more). |
| 2 | 13.67–13.93 tiles fade in place | **Resolved** | 13.65–14.10 (grid/x_tiles.jpg): the tiles drop out of the bottom at full opacity with vertical blur. qa/text.json shows alpha 1.0 at 13.75 and 0.94 at 14.00, with the tiles at y 1069–1391 (off frame) by 14.00. The 40 px smear exemption at 14.00 is honest: smear is 52 px at the frame's bottom edge. |
| 3a | Plate crossfades at 75.7 and 91.6 | **Resolved** | 75.30→75.70→76.20 and 91.70→91.95→92.30 (grid/x_cityA.jpg, x_cityC.jpg): heavy motion-blur whips; the plate changes at the blur peak (single-frame diff 26.7 at 91.87, inside the blur). Note: the two cities differ (a low skyline, then an overhead grid). That is acceptable inside a whip. |
| 3b | City reads as a grid plate | **Mostly resolved** | Full size at 81.0 (crops/city_plate_081.00.png): block massing with lit windows reads as a city from above. At 25% scale it still reads as a grid. |
| 3c | "cognitive" only +13% | **Resolved** | Whole frame 34.9 → 54.4 mean luma (+56%), lower half +85% (89.0 → 89.6). |
| 3d | Blue fan reads as a dome | **Partly resolved** | The amber ribbons are directed. The blue ones are a fountain, and some end in mid-air (see the notes above). |
| 3e | Labels over busy lines | **Mostly resolved** | "physical power" sits on clear sky. Grid lines still show faintly through "cognitive power". |
| 4a | River of flat card icons | **Resolved** | 51.8–53.3: rendered laptop, tablet, clipboard and board sprites ride the river. |
| 4b | Billions wall of one repeated card | **Resolved** | 56.6–57.3 (crops/billions_wall_057.30.png): varied result layouts (images, maps, bars) in several accent colours. |
| 4c | Grey bars on the 2017 paper | **Resolved** | 100.5: the real opening of the 1706.03762 abstract, set as print. |
| 5 | Answer before query ends | **Resolved** | 52.90 "…is the", 53.10 "…the moon?", 53.30 query complete, no answer yet (grid/x_search.jpg). |
| 6 | Points a, b, d, f open; 7/23 shots fail | **Partly resolved** | 3/23 shots fail now (S5, S14, S18). |
| note | ×330 leader orphaned | **Resolved** | 23.15: the arc is shortening with the label at full opacity; at 23.40 both are gone (grid/x_cube.jpg). |
| note | Freeze tool too lax | **Resolved** | frozen.txt uses 0.25/255, and my own scan agrees run for run (motion_runs.txt). Each hold is listed in video.json. Two of the reasons are wrong (25.2–26.3 and 145.6–148.4; see above). |
| note | No sound effects at 46–92 s or in U4 | **Resolved by the numbers** | The mix report has type_l09 52.17, flap_pt 63.10, whip 75.45, cascade_m2 77.02, surge_phys 84.89, cascade_cog 89.17, whip 91.60 and cascade_u4 155.90. Whether each is identifiable needs the listen, which is pending. |
| note | text_check hid texture text | **Resolved** | Texture text is logged, and from 48 px it is overlap-checked (r4-text.md). |

## Holds (brief item 7)

The rule: a hold passes only if text is being read or written and some ambient motion continues. I compared frames across each hold (mean abs difference over the run):
- 0.1 → 2.1 s: 4.6, with 4.7% of pixels changed;
- 139.7 → 142.5 s: 9.3;
- 96.7 → 98.6 s: 4.3.

These are slow pushes, not freezes.

| Hold (video.json) | Verdict |
|---|---|
| 0–2.3 | Weak but accepted. There is no text; the token drifts slowly under "did you know" (from 1.60). |
| 19.0–20.0, 21.7–22.8, 29.3–31.5, 31.5–34.6 | OK. Labels are being read, and the push continues. |
| 25.2–26.3 | **Reason is false.** Only "All" is on screen (blocker 2). |
| 39.2–40.0 | Not a reading hold: tiny cubes in a wide frame (blocker 3). |
| 96.5–98.9, 100.1–101.3, 101.6–103.1, 106.9–107.9, 108.8–111.5, 111.8–113.1, 125.9–126.9, 132.4–134.0, 137.6–139.0 | OK. Text is being typed or read. |
| 139.5–142.7 | Long for one word ("Transformer"), but the slow push and the glow continue. Accepted. |
| 145.6–148.4 | Reason wrong after 145.5 (the pour has ended); the glow rises. Accepted, with the reason to be corrected. |
| 149.1–152.1, 174.8–177.0 | OK. |
| 78.3–82.7 (under 0.5, not listed) | The designed silence at "think about it" (music out 79.41–80.60, 81.58–82.57). Accepted. |

## Story check (b01–b20, judged with the sound off)

| Beat | Idea | Visible without narration? | Checked at |
|---|---|---|---|
| b01 | The number is enormous | Yes: one token, the flood, the counter 1 → 3.2 quadrillion | 0.5–6.0 |
| b02 | What a token is | Yes: tiles; "cat" = 1; "tokenization" splits (illustrative) | 7.5–13.5 |
| b03 | One company's count | Yes: the flood gathers into a cube; "Google: 3.2 quadrillion tokens a month" with its source | 14.1–17.6 |
| b04 | ×330 in two years | Yes: two cubes at edge ratio 7.1 (true 6.9); counter to ×330 | 18.4–22.9 |
| b05 | Public writing is smaller | Yes, except the "All" defect (blocker 2) | 26.2–29.5 |
| b06 | About a tenth | Yes: held two-shot, "about a tenth of Google's month" | 33.0 |
| b07 | Ten times, again and again | Partly: 37.6–40.3 is an empty wide frame (blocker 3); the copies fill the cube and the words loop (40.5–45.5) | 38.5, 41.5, 44.0 |
| b08 | Every token does a job | Yes: river → laptop → query → answer → wall | 47.5–57.3 |
| b09 | Many kinds of job | Yes: waveform → text, lease → summary, English → Spanish board | 58.5–65.0 |
| b10 | Electricity analogy | Yes: blue stream and amber stream, each labelled | 69–74.5 |
| b11 | Language at this scale | Yes (weaker at small size): the stream builds the cube on the city; the silence lands | 76.2–82.7 |
| b12 | Physical, then cognitive | Yes: the plant lights blue at 84.9; the city lights amber at 89.4 (+56%) | 85.5, 89.0, 89.6 |
| b13 | It started with one paper | Yes: 2026 → 2017, the window, the title types | 93–100.5 |
| b14 | Translation was a holy grail | Yes: the scramble never settles (but black void below; blocker 1) | 102.5–106 |
| b15 | Predict the next word | Yes: "Once upon a ?" with bars (illustrative). The plan said "I tied my boat"; this deviation is not an error. | 107–111 |
| b16 | Attention weighs earlier words | Yes: the stack builds; arcs from "?" | 113–126.5 |
| b17 | One word changes the answer | Yes: dock at 128.0; horse at 129.5; post at 131.0 | 128.2, 131.2 |
| b18 | Records in translation | Yes: German 28.4 BLEU, "a new record"; French 41.8 BLEU, "best single model"; WMT 2014 source | 135.6–138.6 |
| b19 | Transformer, still inside today's AI | Yes: "Transformer"; ChatGPT with the T expanding | 141–151.5 |
| b20 | Series promise; ring close | Yes: stages 2017 → today; understand / use / live through; one token; end card | 158.5–176.8 |

## Slideshow-smell audit (review 4's 23 shots)

| Shot | Time (s) | Smells | Result |
|---|---|---|---|
| S1 | 0–6.5 | none (slow, still-looking first 1.6 s) | PASS (note) |
| S2 | 6.5–13.7 | none; the tiles now fall out | PASS |
| S3 | 13.7–23 | none; the leader exits with its label | PASS |
| S4 | 23–37 | none in the smell list; the dangling "All" is blocker 2 | PASS (defect) |
| S5 | 37–46.5 | **mostly empty frame** at 37.6–40.3 (subject 27% of width) | **FAIL** |
| S6 | 46.5–52 | none; rendered objects on the river | PASS |
| S7 | 52–58 | none; varied wall; the caption touches the wall at 56.6 | PASS (note) |
| S8 | 58.3–66.5 | none in the list; unblurred fast pans at 60.0 and 62.8 | PASS (note) |
| S9 | 65.5–74.5 | none | PASS |
| S10 | 74.5–83 | none; whip in; designed silence | PASS |
| S11 | 83–93 | none in the list; blue ribbons end in mid-air | PASS (note) |
| S12 | 93–97 | none | PASS |
| S13 | 97–101.2 | none; real abstract | PASS |
| S14 | 101.2–106.2 | **black gap / set edge**: bottom 17% pure black | **FAIL** |
| S15 | 106.2–111.4 | about 1 s of an emptyish page at 106.7–107.9, then it fills | PASS (note) |
| S16 | 111.4–115.7 | none | PASS |
| S17 | 115.7–131.5 | none | PASS |
| S18 | 131.5–138.9 | **black gap / set edge**: bottom 16% pure black | **FAIL** |
| S19 | 138.9–149.5 | none; a long, near-still tower shot with a slow push | PASS (note) |
| S20 | 149.5–152.1 | none | PASS |
| S21 | 152.1–154.5 | none | PASS |
| S22 | 154.5–172.5 | sparse sky at 154.5–156 and 169.5–172 | PASS (note) |
| S23 | 172.5–177 | none | PASS |

**3 of 23 shots fail** (review 4: 7 of 23).

## Correctness

Checked against plan/facts.md and the cue words, all correct:
- 3.2 quadrillion a month (Google I/O, May 2026, Google's own count);
- 9.7 trillion (May 2024) and ×330;
- ≈ 300 trillion tokens (Epoch AI, an estimate);
- "about a tenth" (0.094) and "more than 10×" (10.7);
- cube edges in true proportion: 2024 to 2026 measured 7.1 against the true 6.9; public text to month 0.45 against 0.454;
- the Moon answer, 384,400 km, with its range of 363,300–405,500 km;
- the Spanish line;
- the German and French translations;
- German 28.4 and French 41.8 BLEU on WMT 2014;
- the real abstract text;
- "Vaswani et al., Google, 2017";
- GPT = Generative Pre-trained Transformer.

Illustrative labels are present on the token split, the next-word bars and the arc thickness. The U4 stage names match facts.md, and no dates are put on the middle stages.

Wrong or misleading:
- 23.4–26.2: on-screen "All" is not in the narration and appears 2.8 s early (blocker 2).
- Paper credit: facts.md itself lists Google Brain, Google Research and the University of Toronto, while the screen says "Google, 2017". This is a simplification, in line with the narration's "a team at Google". It is not a blocker.

## Measured checks

| Check | Limit | Measured (mine) | Result |
|---|---|---|---|
| Integrated loudness | −14 LUFS | −14.2 LUFS (ebur128.txt) | PASS |
| True peak | ≤ −1 dBTP | −1.1 dBTP | PASS |
| LRA | info | 4.3 LU | — |
| Silences of 0.5 s or more below −50 dB | designed only | 0–0.74 (the open), 79.41–80.60 and 81.58–82.57 (the "think about it" pause) | PASS |
| freezedetect at −60 dB, 0.5 s | intended only | 150.07–150.57 (listed hold 149.1–152.1) | PASS |
| Single-frame pops | none | none outside the whips (motion_runs.txt) | PASS |
| Black gaps | none | 101.5–106.25 and 131.75–139.0, bottom 16–18% at luma 1 | **FAIL (blocker 1)** |
| Text size (spot-checks) | 63 / 48 / 80 px | "Google: 3.2 quadrillion…" logged 68 px, ink 77–141 (consistent); n03-src logged 50 px, cap height about 35 px (consistent); end-series 50; n30-src 51; l20-ill 50; n29-ill 54 | PASS. At phone width the 48–50 px secondary lines render at about 10 px. |
| Text QA | 0 failures | builder: 3681 samples, 0 failures; the exemptions I spot-checked are honest (13.75–14.0, 61.0–61.5) | PASS |
| Contrast | 4.5:1 | builder: 149 elements, 0 failures. Spot rows agree (c-phys 9.6, c-cog 11.8, end-series 9.2). Each element is still measured at a single time, so l12-cap is not measured at 56.6, where it sits on the wall. | PASS with a gap |
| Leader stroke | about 6 px | 6–7 px at 22.9 | PASS |
| U4 timeline stroke | about 6 px | about 5 px at 164.8 | marginal |
| Voice − music (mean per line) | ≥ 20 dB | builder: lowest 22.0 (L08). The lowest single 10 ms frames are 0.4 (L19), 0.7 (L10) and 0.8 (L08) dB, which is worth a listen. | PASS, listen pending |
| Voice − effects | ≥ 20 dB | lowest frame 20; gap effects 12 dB under, at least 0.32 s from speech | PASS, listen pending |

## Reconciliation of the person's Dec 13 points

| Point | Status | Evidence |
|---|---|---|
| a) animation weak and sparse | **Open** | Much denser than r4: the river objects, the varied wall, the tile fall, the city lift, and foley in 46–92 and U4. Still sparse: 37.6–40.3 (blocker 3), 154.5–156 and 169.5–172. The unblurred pans at 58.2, 60.0 and 62.8 strobe. |
| b) visual storytelling weak | **Resolved, apart from the blockers** | 19 of 20 beats read with the sound off (b07 only partly; table above). b11/b12 now read: the plant lights blue, the city lights amber (+56%). |
| c) transcript (≤ +20% net, ≤ 3 min) | **Resolved** | DIRECTOR and cues.json: net +66 on 343 words (19.2%); 176.97 s. |
| d) story arc weak, badly executed | **Resolved** | Token → scale → work → thesis → 2017 → today → token; the thesis chapter now lands (84.9–91.5). |
| e) HTML compiler + JSON decision layer + assets | **Resolved** | engine/, video.json (beats, holds, audio), units/*/unit.json, cues.json, the assets manifest. Every fix above names a JSON node or an asset. |
| f) orders of magnitude better | **Open** | 3/23 shots still fail, and the standing rule is not met (blocker 2). |
| Standing rule: nothing objectively incorrect | **Not met** | The black void at the set's edge in two shots (blocker 1); the dangling, unspoken "All" (blocker 2). |

## Craft scores (0–5)

| Area | Score | Weakest shot |
|---|---|---|
| Direction | 3 | S5 (37.6–40.3): the subject shrinks to 27% of the width while the key repeat is spoken. |
| Motion craft | 3 | S8 at 60.0 and 62.8: eased pans of 200–400 px per frame with no blur. |
| Visual assets and depth | 3 | S14/S18: the desk_cards plate's black bottom band. |
| Legibility | 4 | S4 at 23.4–26.2: the lone "All". Secondary lines are at the 48–50 px floor. |
| Transitions | 4 | S10 at 75.45: a whip between two differently built cities (acceptable, but the seam is visible as a change of world). |
| Audio | 3 | Judged from the numbers only; the listen is pending. Loudness and peak meet the spec, the pause is designed, and every effect is at its 20 dB or 10 dB limit. Effect identity (surge, cascade, flaps) is unverified. |

No category is at 2 or below.

## What is good

- 13.65–14.1: the definition tiles fall out under gravity with honest motion blur.
- 52.3–57.3: the query finishes, then the answer types, then the crane up to a varied wall of searches.
- 60.8–61.5: the three lease terms fly in turn, and land without collision.
- 84.9–89.6: the plant lights blue on "physical", and the whole city lights amber on "cognitive" (+56% luminance).
- 93–100.5: 2026 → 2017 through the window, onto the paper with its real abstract.
- 116–131: boat → dock, horse → post. The arcs re-weight in sync with the words.
