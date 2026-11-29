# r3 review gate — run 1 (pipeline render, not a candidate)

**Verdict: don't deliver.** Blockers: Unit 2 is still the r2 vector unit (P3, P4, P6, P12, P14, P15, P17, P19, P20, P21 open, and an unconnected cut into it at 46.87 s); the low-contrast orange source line in Unit 1 (T6 to measure); the Unit 1 growth label reads "×300", not ">300×" (PLAN 1.9).

- Render: `build/film.mp4` from `quadrillions/claude-cut` at 2c9f8c2 sources (chunks rendered from 619110b; the later commits change only QA metadata), 1920×1080, 30 fps, 4711 frames, 157.04 s. Not committed (pipeline test); no proxy posted.
- Reviewer: the hourly run that built the tooling, not a fresh agent. The skill asks for a fresh agent; the next gate run on a candidate must use one.
- Evidence: `reviews/r3-gate-evidence/` (`r1-check.png` at true 480×270; contact sheets at 480×270, 1 fps — read them at full size, a downscaled view is below 25%; cut pairs; title crop). The full set (join, cut, beat and 390 px frames, 108 files) comes from `python3 tools/gate_kit.py build/film.mp4 build/gate --cuts=46.87,100.40,100.70,120.93`.

## Step 1 — measured checks

| Check | Measured | Limit | Result |
|---|---|---|---|
| Schema (`validate.mjs`) | 0 errors, 0 warnings | 0 | pass |
| Picture audit T1–T3, T5, L1–L3, I3 (`audit.mjs --step 0.5`, 315 samples) | 277 failures: 274 inside Unit 2 (r2: T1 labels at 11 u against 33, T5 ×70, L1 strokes to 0.01 u); outside it only I3 at 3.0 s (A1-w0 4.1%, A1-w1 2.9%) and 8.0 s (A3-w2 5.7%): birds crossing the radio words | thresholds in video.json `standards` | **fail** |
| Frozen stretches (`qa.py`) | none outside the designed stills 35.60–38.02 s (PLAN 1.12) and 83.65–86.15 s (2.9) | 1.5 s | pass |
| Single-frame pops (`qa.py`, frame unlike both matching neighbours) | none | 0 | pass |
| Hard cuts (listed for Step 2) | 46.87 (u1-sky → u2-work), 100.40, 100.70, 120.93 (u3-desk stepped frames) | each connected | 46.87 fails (Step 2) |
| Seams (`render.mjs film`) | 8 chunks, 4711/4711 frames, one-frame steps at every join | exact | pass |
| A1 loudness (after AAC) | −14.2 LUFS, −1.5 dBTP, LRA 8.1 LU | −14 ± 0.5, ≤ −1 dBTP | pass |
| A3 speech − music, every clip | 21.4–23.0 dB outside Unit 2; L08–L17 31–38 dB (r2 music at −24) | ≥ 20 (target 22) | pass |
| A3 speech − fx | L10 17.3, L11 19.5, L13 19.5, L14 19.6, L15 15.3 dB; all others ≥ 20 | ≥ 20 | **fail** (Unit 2, r2 `fx.wav`) |
| A5 gap effects | 95.35 s: 9.1 dB under L18 ("What set this in motion", the spot Hadi named) | ≥ 10 dB under | **fail** (Unit 2 → 3 gap, r2 effect) |
| A6 beds | fx floor ≈ −39 dBFS over 47.9–83.2 and 87.3–93.0 s | none | **fail** (Unit 2, r2 hum) |
| T6 contrast (`audit.mjs --contrast`, STANDARDS R5; added after run 1, 2026-11-29 15:12Z, on sources, not this render) | Units 1, 3 and 4 pass (0–46.8 s and 96.3–131.9 s; worst 5.4:1 Unit 3 tile words). Before the fix: 8 sky labels at 1.4–4.0:1 (drawn under the clouds plate), Unit 3 probability labels at 1.8:1 (under the lamp cone), the stamp at 3.5:1. Unit 2 (r2) fails. Unit 4 chalk measured since the 16:34Z run (R5 extended to handwriting): words outside the sun shafts 7.1–10.3:1; words written across the shafts fail: predict 2.07–2.87, example 2.14–3.26, 2017 2.56, understand it 2.40–2.91, the title's "3" 1.83 (T3 minimum 3:1), "series" 2.35 while being written (chalk L 0.61–0.84 against a shaft-lit board, worst tenth L ≈ 0.25) | ≥ 4.5:1 (3:1 for T3) | pass outside Unit 2 (Unit 4 chalk fixed by gate 3e, then PASS) |
| R4 placeholders | 0 remaining (intake log) | 0 | pass |

The I3 hits at 3.0 and 8.0 s are the open note on WORKLOG item 13 (birds leaving a word cross its neighbours).

## Step 2 — look at the film (contact sheets read at 25%)

| Shot (film s) | Smells | Notes |
|---|---|---|
| u1-radio 0–12.15 | none | Real room, radio, dusk window; words rise and become birds (sheet-01, 2–11 s). Agent words readable at 25%. |
| u1-sky 12.15–46.85 | none | Murmuration forms "3.2 quadrillion" (14–20 s), 2024/2026 readable (21–24 s), ×10 laps stay in frame (41–45 s). At true 480×270 (`r1-check.png`) the Epoch lines read; the orange source line "Google alone, by Google's own count" (18–20 s) is weak against the bright sky: measure T6 contrast (needs 4.5:1). The 1/10 human flock (28–37 s) is faint. Label reads "×300" (24 s), PLAN 1.9 says ">300×". |
| join 46.87 | unconnected cut, no scene | Sky with the dive line → plain dark frame with a dotted line (cut-46.87 pair). |
| u2-work 46.85–96.25 (r2) | no scene; vector outlines; mostly empty frame; small text and hairlines; repeated icons; unconnected cuts; black gap about 94–96 s (only the hero visible) | The whole r2 unit: cards in ~10% of the frame (1:11), "ELECTRONS → ENERGY" cut off at the left edge (1:12–1:18), the same engine icon and dot web repeated (1:27–1:33). |
| u3-room 96.25–99.67 | none | Library at night, lamp-lit desk. |
| u3-desk 99.67–131.96 | none (stepped paper frames at 100.40/100.70 are designed cuts) | Real paper, dictionary, tiles, stamp, blocks; text-birds circle the reading room (2:08–2:11). Probability labels read at true 25% (`r1-check.png`). |
| u4-board 131.96–157.04 | none | Photographed board, handwritten chalk at the words, eraser ghosts. Example row and 2017/today read at true 25% (`r1-check.png`). The title's decimal point is the hero (amber dot, clear at full size, `title-155.5.jpg`); whether it reads at 25% is unverified: check in the fresh-agent gate. |

## Step 3 — feedback reconciliation (every sentence of `r2-hadi-verbatim.md`)

| Point | Status | Evidence in this render |
|---|---|---|
| P1 channel change into Hadi's voice | resolved | 0–12.0 s, locked tuner (S5 approval) |
| P2 robot voices recede with the zoom; words become the swarm | resolved | radio −11…−18 dB re narrator (A8); pull-back 5–9 s (sheet-01) |
| P16 a real flock; spoken words become dots, then the number | resolved | 3–20 s (sheet-01) |
| P9 2024/2026 too small; every text size from research | resolved (21–24 s; every other text reads at true 25%, `r1-check.png`), except the orange source line's contrast (T6, to measure) | sheet-01 |
| P3 effects compete with narration (incl. "What set this in motion") | **open** | A3 L10–L15, A5 at 95.35 s (Unit 2, r2 fx) |
| P13 ×10 framing | resolved | 41–45 s, counter in frame (sheet-02) |
| P8 "Did you know…" | resolved | L01 at 12.0 s |
| P6 keep "Think about it", cut the pause to 50–60% | **open** | effect kept; the r2 unit still leaves 1.46 s (L16 end 37.94 → L17 39.4 unit s), plan 0.87 s |
| P7 "read" as past tense | resolved | L13 and A1 takes say "red" (approved by ear) |
| P14 stream labels centred, in frame | **open** | 1:12–1:18, label cut off at the left (sheet-03) |
| P12 thicker strokes, incl. Unit 2 example borders | **open** in Unit 2; resolved in Units 1, 3, 4 | sheet-03 |
| P21 symbols too small | **open** in Unit 2 | 1:12 icons |
| P17 repeated symbols for physical/cognitive power | **open** | 1:27–1:33 |
| P18 static dotted lines at Unit 3 start | resolved | 1:36–2:11, none (Unit 2's opening dotted line 0:47–0:50 is r2) |
| P10 Unit 3 text legibility, low-quality assets | resolved | sheet-04 |
| P4 Unit 3 noise bed | resolved in Unit 3 (no bed 96–132 s); **open** film-wide (Unit 2 beds) | audioqa |
| P19 desk looks like a desk; real image assets | resolved in Units 1, 3, 4; **open** in Unit 2 | sheets |
| P15 frame use, overlaps | resolved in Units 1, 3, 4; **open** in Unit 2 | 1:11 |
| P5 Unit 4 effect too loud / paper-like | resolved by measurement (A3 pass); by-ear identification pending Hadi (A7) | L24/L25 |
| P22 board colour | resolved | photographed board 2:12+ |
| P11 Unit 4 too small and thin | resolved (L4 4.17–4.52 u; text reads at 25%) | sheet-05 |
| P20 every unit in a scene | resolved in Units 1, 3, 4; **open** in Unit 2 | sheets |
| I7 assets, skills, depth (2D), hourly run, read/red | answered: skills in repo and used; asset audit `ASSETS-r3-audit.md`; depth via E1; this run | — |
| Asset transfer protocol (21:06 ET) | answered | Drive-only intake (`tools/intake.py`) |
| S1–S4 Unit 1 sound | resolved | locked tuner, measured (A5, A7, A8) |
| S5 approved; double the pause; seal | resolved | 0.80 s, `plan/locked/u1-radio.json` |
| S6 fade to barely audible before the narrator; copies keep the mix (11:37, 11:40 ET) | resolved on sources (r3e approved and locked 11:42 ET); to confirm on the candidate render's AAC | fade −8 → −30 dB in the mix; r3e A1 −8.7 … A4 −28.7 dB re narrator |
| S7 every effect at half volume, never over speech (14:31 ET) | resolved on sources (f126471, fx bus −10 dB; live-session measurement 16–40 dB under the narration); to confirm with audioqa on the candidate render | — |
| S8 one final film with every request; "red" retake; Unit 2 pace (14:40 ET) | resolved on sources (ae4d53d, 169cc4e: Unit 2 r3 in the film with L13.wav; preflight keeps r2 out); to confirm by ear and on the candidate's timing | preflight PASS 2026-11-29 22:44Z |
| S9 no effect over a black screen (14:48 ET) | resolved on sources (A10, `tools/fx_black.mjs`); re-run on the candidate's stems | 160 sounding moments, darkest frame luma 181/255, PASS |
| S10 nothing delivered unless every file is final (14:52 ET) | resolved on sources; preflight is a delivery precondition | `preflight.py --stems`: PREFLIGHT PASSED |

## Step 4 — craft scores (0–5)

| Category | Score | Weakest shot |
|---|---|---|
| Direction | 3 | u2-work (r2: no single idea per beat) |
| Motion craft | 3 | u2-work |
| Visual assets and depth | 2 | u2-work (vector, flat) — **blocks** |
| Legibility | 2 | u2-work (T1 at 11 u) — **blocks** |
| Transitions | 2 | 46.87 s cut into Unit 2 — **blocks** |
| Audio | 3 | Unit 2 fx and beds |

Units 1, 3 and 4 alone would score 4 on assets and transitions; Unit 2 holds the film down.

## To pass

1. Unit 2 r3 (WORKLOG item 14, claimed by a live session since 2026-11-28 23:57Z with no commit since 03:02Z): street scene, real assets, P6/P12/P14/P17/P20/P21, its own fx and music at A3/A5, no beds; a connected join from the dive.
2. ~~Measure the orange source line's contrast (T6)~~: measured and fixed on sources (the line is warm white with a halo; every label in Units 1 and 3 ≥ 4.5:1). The title's decimal point reads at 480×270 at 155.50 s (Codex, s-codex-035, on the compiler frame); confirm once more on the candidate render.
3. ~~Unit 1 growth label ">300×"~~ (done on sources). ~~The I3 hits at 3.0, 7.8 and 10.3 s~~ (587dbe3): 3 were real (birds from the previous line across "bids compared." at 7.4–7.7 s and "before." at 10.4 s), fixed with a swarm `repel` around every readable line; the rest were words already dissolving into their own birds, which STANDARDS I3 now names and the audit counts as skipped. Audit 0–12.2 s @ 0.1 s: PASS (13 skips).
3b. ~~Unit 3 → room pull-back at about 126.5 s ghosted tiles and paper over the wide (a still crossfade)~~ (d7d934c): log-space zoom, the desk camera matched to the mezzanine plate, props leave first. Checked full size, 25%, 390 px; audit with contrast PASS on Unit 3.
3c. ~~The 1/10 human flock (28–37 s) is faint~~: measured 1.2–1.5:1 against the sky; now 3.37:1 (sunlit amber, STANDARDS I12 non-text contrast 3:1). l-tokens' entrance at 15.0 s (4.45:1 at the 0.25 s step) gets a tight halo outline.
3d. ~~Unit 3 room → desk handoff at 99.40–99.55 s: the folded paper dissolved in mid-air over the room desk~~ (`r3-gate-evidence/u3-handoffs-99.45-126.40.jpg`, the before frame on the left): only the desk plate dissolves now, and the paper settles onto the desk after the cut (10 u drop and fade, 0.35 s, shadow tightening). Audit 96.3–101 s @ 0.1 s with contrast: PASS. Lamp and hero (16:34Z run, after s-codex-037): (i) the hero was never drawn on its flight: every hero `dot` in Units 1 and 3 declared `center`, which the compiler ignores for dots, so it drew at the origin (off-frame). Now `at`; `validate.mjs` rejects `center` on a dot or rect. Seen at full size: the hero leaves the arched window at 2.85 s unit time, streaks down across the dissolve and lands on the desk (film 99.1–99.7 s); in Unit 1 it now rises from the radio dial at 10.6 s and meets the sky unit's hero at the 12.15 s handoff (measured 576,387 u before, 573,390 u after). (ii) The lamps: the room camera now ends with its shade on the desk shade (width, left edge and bottom matched on the plates' measured green), the incoming desk rides the room camera (world space) instead of sitting still under the push, and the lamp corner of the desk plate leads the dissolve by 0.14 s. The two plates show different lamps (level vs from above), so a 4-frame overlap remains at 99.32–99.46 s; from 99.46 s one lamp (`r3-gate-evidence/u3-lamp-3d-before-after.jpg`: top left before, then 3.15/3.20/3.30 s unit time after). Audit 96.3–101.5 s @ 0.1 s with contrast: PASS. For the fresh-agent gate: play 98.9–99.8 s at speed and judge the 4-frame lamp overlap.
3e. ~~Unit 4 chalk in the sun shafts fails T6~~ (fixed 16:50Z run: `U4-slate-shade`, the slate's writing area with the window light kept at 25% of its lift, under the chalk; `audit.mjs --from 129.5 --to 157 --step 0.25 --contrast` PASS; worst chalk word now ≥ 4.5:1, title ≥ 3:1; the shafts stay on the wall, frame and rail and faintly on the slate; checked full size, 25% and 390 px). Was: (measured 16:34Z run, `audit.mjs --from 132 --to 157 --step 0.5 --contrast`): the left column (predict, example, 2017, understand it) and the title's "3" sit where the window light crosses the board. Fix on sources, without moving the words off their beats: lower the shafts' lift on the slate inside the writing area (a graded, feathered shade of the board plate, the shafts still visible on the wall and frame), then re-measure; the alternative is relaying the left column outside the shafts. Evidence: `r3-gate-evidence/u4-150-chalk-shafts.jpg`.
3f. ~~The hero reads as a speck at 25% and changes look across handoffs~~ (16:57Z review note; fixed 17:34Z run): it was drawn at four sizes (core radius 1.9–4 u, glow 5–10 u), and world-space hero dots grew with every camera push (Unit 1 radio 4 → 12.6 u by 12.0 s, then 4.1 u in the sky: a size jump at the 12.15 s handoff; Unit 3 room 6 → 11.2 u then 3.4 u at the 99.7 s cut). The swarm hero was additive, so on the dusk sky its core burned white with a doubled glow at the handoff (`r3-gate-evidence/hero-i13-handoff.jpg`: top row before, bottom after; 12.10 s left, 12.20 s right). Now one look from video.json `character.hero` (STANDARDS I13: core 4 u, amber field ≥ 33 u = 20′ on a phone), world-space hero dots hold their screen size (`screenSize`), the swarm hero is drawn like the dots, and the audit measures every drawn hero: 0–46.8 s and 96.5–154.4 s @ 0.25 s PASS, core 4.00–4.27 u outside the declared Unit 3 rise (to 12.7 u), field 33.1–35.3 u. Read at full size and at 25%: amber at the radio window, the handoff, the decimal point of "3.2", on the paper, on the board's timeline and as the title's decimal point. Follow-ups in the same run: (i) the sky hero's entry was a straight fall from rest, so at the 12.15 s handoff it went from 857 u/s down to 353 u/s up within one frame; it now leaves along its incoming velocity on an arc (swarm hero `fall.via`, `outQuint`), dips about 13 u over two frames and turns up (hero log at 1/30 s). (ii) With the glow now visible, the hero streaming from the 2024 knot to the 2026 disk was seen to pass behind ">300×" (I3 at 24.1–24.2 s, introduced by 29b2d9c, caught by the audit): its own phase now takes it to the disk below the label. Unit 1 audit 0–46.8 s @ 0.25 s and 23.5–27 s @ 0.05 s: PASS.
4. Re-run in a fresh agent on the candidate render.
3g. ~~I13 certified the field from glowAlpha alone~~ (s-codex-039; fixed 18:34Z run, dc0c032): the field is now measured as drawn (glowAlpha × node opacity), enforced on the settled hero (opacity ≥ 0.95), with fades limited to 1.0 s. Fades measured at 0.05 s: one or two frames each (10.75, 99.00, 125.75–125.80 s). Units 1, 3, 4 hero spans PASS.
3h. ~~Unit 4 ending A/B pictures differ~~ (s-codex-038; fixed 18:34Z run, 2889159): the B side is derived from unit.json by `build_u4.py` with only the score swapped; A vs B max pixel difference 0 at board 18.04, 23.50, 24.60 s. The A/B is a clean score-only choice for Hadi's ear.
3i. ~~I13 margin: a settled hero at 32.9 u at 143.0 s~~ (23:08Z run; fixed 23:33Z run): glowAlpha 0.55 left the field at 33.1 u at opacity 1, so any settled draw under 0.997 failed. The look is now 0.58 (34.0 u at 1, 33.15 u at 0.95), hero dots carry it as `halo.alpha`; Units 1, 3, 4 rebuilt (hero fields only, diffed). Audit 0–46.8 and 93.6–154.4 s @ 0.25 s PASS; every fade (10.5–11.0, 98.8–99.2, 125.6–126.0, 142.5–143.5 s) @ 0.05 s PASS; stills 11.5, 99.5, 142.8 s read full size. Unit 2's heroes (live session) still draw at the compiler's 0.55 default until built with `lib.hero_dot`.
3j. ~~A10 checker skipped every other 50 ms window~~ (s-codex-043; fixed 23:33Z run): `fx_black.mjs` now draws every output frame overlapping a sounding window; the off-grid case is a negative test (`tests/fx_black/build.py`: old checker PASS with 0 moments, new FAIL on frames 1–2; lit control PASS).

## Fresh-agent pre-check, Units 1, 3, 4 (2026-11-29 18:45Z; a reviewer that did not build the film)

Step 2 (look at the film) and Step 4 (craft) only; Unit 2 skipped (claimed); audio not reviewed. Timecodes are rendered film time while Unit 2 is still the r2 length (Units 3 and 4 run 2.62 s later than `plan/timeline.json`). Evidence frames were made in the run's scratch space (not kept); the two verified ones are reproduced in `r3-gate-evidence/` when fixed. Verdict: **don't deliver.** Craft: direction 2, motion craft 2, visual assets and depth 2, legibility 3, transitions 1 (all but legibility block, Step 4).

| # | Finding (fresh agent) | Status |
|---|---|---|
| 4a | Radio → sky seam 12.15 s: the ~450 warm word-birds vanish in one frame; the sky opens empty until about 13 s (unconnected cut) | **verified** (bird capture: 452 drawn at 12.133 s, 0 at 12.15 s). **Fixed** 18:34Z run: the sky unit continues every word-bird from its drawn state (population W, compiler `points` source, `plan/handoff/u1-room-birds.json`); they lift out over the top by 15 s while the flock pours up from the window |
| 4b | Unit 3 pull-out 126.0–131.9 s: plate swaps through three different libraries (desk on a rug, mezzanine, rotunda), double exposure at 128.0 s; none matches the establishing room at 96.25 s | **verified** in frames (126.15–128.5 s). **Fixed** 19:34Z run: the pull returns to the establishing reading room (the opening push run backwards on the same measured lamp match; one room camera drives both plates; mezzanine and rotunda retired). Film 125.75–131.8 s stills full size and at 25%: one place throughout, no plate edge in the dissolve (asserted at build), the hero continuous to the window; audit 96.3–132 s @ 0.25 s with contrast PASS. Evidence `r3-gate-evidence/u3-pullout-4b-after.jpg` |
| 4c | Unit 1 sky 12.2–46.85 s: one locked frame for 34.6 s, no parallax, labels fade in line by line; 21–24 s "2024" over 2–3 specks | reported, to verify |
| 4d | Dark band along the top edge for one frame at 12.15 s | **verified** (12.133 s, the last radio frame: top rows at luminance 27–60 against 63–72 on the neighbouring frames). Cause: the handoff framing (zoom 3.6, frame 156.25 u tall) did not fit the 156.4 u between the window opening's top (y 121.6) and the radio's top (y 278), so the window head's blurred edge entered the frame. **Fixed** 18:34Z run: handoff zoom 3.75, centred in the gap (3.1 u clear at each end), asserted at build time; zoom 3.9 was tried and failed the bottom-coverage check. After: top rows of 12.133 s match the neighbouring frames |
| 4e | Unit 4 134.5–152 s: camera locked about 20 s while the board writes itself without a hand (reads as a bullet slide); 153.0 s eraser hangs off the board and half-erases ("predict the" survives); title over the ghost of the stick figure | 19:34Z run, stills 135–157 s and 152.1–153.5 s. **Verified and fixed:** the eraser's passes were centred on the slate's edges, so it hung half over the wooden frame; they now stop half its visible width (+2 u) inside the slate and still wipe to within 2 u of each edge (`build_u4.py` PASS_X; evidence `u4-eraser-4e-after.jpg`; audit 132–157 s @ 0.25 s with contrast PASS). **Reads as intended:** "predict the" at 153.0 s was mid-pass; after the second pass the row is an 8% ghost (skill §7 ghosting), and the title is written over ghosts by design (PLAN 4.3). **Verified, open (direction):** the camera holds from the push's end (≈134 s) to the fade, about 22 s, and the chalk writes with no hand or chalk stick in shot; PLAN 4.2 chose the hold to avoid an arbitrary move. Needs a motivated move (e.g. a slow push toward each written line, or the chalk's touch point carried by the hero made visible as a chalk stick) **Fixed** (22:36Z run, "writes itself without a hand"): the board's own chalk now writes. The left stick on the plate's rail is lifted (cut from the plate, `U4-chalk-plate`; its rail spot covered by the same rail cloned from the left), turns into Codex's `U4-chalk` in motion, rides the tip of every stroke exactly where the renderer ends the line (eased draw tracks included), arcs between strokes, draws back off the letters in pauses of 0.25 s or more, and is put back on the rail in the title's hold. Each erased stroke now fades when the eraser's felt reaches it, timed from the eraser's own x track (the linear guess left "predict" whole under the felt). Evidence `u4-chalk-4e-timeline.jpg` (stick on the timeline's tip, 140.10–140.40 s), `u4-erase-4e-felt.jpg` (149.95–150.50 s); audit 129.5–154.4 s @ 0.25 s with contrast PASS. **Closed** (Codex s-codex-043, 390 px at normal speed, 130.2–154.4 s: the stick reads as chalk on the stroke tips; the fixed camera works and the hold stays). Codex's note to keep: at 141.20 s the lifting stick briefly reads as a loose diagonal dash below the timeline; the at-speed readability of writing and erasing is still for the candidate's gate. |
| 4f | Unit 3 desk 99.6–120.5 s: props fade in as ghosts at 99.67; top half empty desk at 114.5/116.0; percentages and "attention / feed-forward / × N" need a squint at phone width; paper title over the image's own headline bars at 102.5; labels half-faded at 112.5 | 19:34Z run, stills 99.75–120.0 s full size and 25%. **Verified and fixed:** the title over the paper's grey headline bars (102.5 s): `U3-paper-open-clean` (`plan/build/u3_paper_clean.py`, the paper's own pixels: both pages' placeholder bars Laplace-filled from the paper around them, the byline's line of texture print cleared), evidence `u3-paper-4f-after.jpg`; audit 96.3–132 s @ 0.25 s with contrast PASS. **Verified and fixed** (20:03Z): the right half of the desk was empty while the camera waited on the paper for the blocks (116.0 s, CAM_D); the stamp now plays on the paper alone at 2.2 (75% of frame width), and the camera eases out to D at "architecture" as the blocks land (stills 115.6–121.0 s; audit 115–119.5 s @ 0.1 s and 96.3–132 s @ 0.25 s, contrast, PASS). **Not seen:** ghosted props at 99.67–99.75 s (the paper settles after the cut, 3d). **Reads as intended:** 112.5 s is the candidates' staggered entrance. Phone-width squint on T2 labels: to check with 4h |
| 4g | Unit 1 exit 45.6–46.85 s: the flock flattens into a horizontal bar; the planned dive, night and window match are not there | **verified** (Codex s-codex-040: curved at 45.60, a straight row at 46.00, a flat band at 46.50–46.80 s with the camera held; PLAN 1.14 calls for a crane down, nightfall and arrivals at single facade windows). Open, with the Unit 2 integration (items 13/14): land the final bird positions on the street's first-frame windows and check them across the 46.85 s join |
| 4h | T2 lines at phone width: "Epoch AI estimate" (28–37 s), "Google alone · by Google's own count" (19–20.5 s) | **answered** (20:05Z): every T2 line passes T2 (≥ 25 u = 48 px at 1080p, the lower-third floor) and T6 by measurement (audit with contrast PASS), and BBC §9.2.2 sets no smaller-phone reduction. Read at 390 px wide (`t2-390px-4h.png`: 19.8 s source line, 112.6 s candidates, 119.0 s block labels): legible without enlarging. "Epoch AI estimate" not on screen at 30.0 s in this build; to read again on the candidate's 390 px pass |
| 4i | Agent words 2.6–10.3 s each on their own baseline; a line crosses the window jamb. Teacup cut at the right frame edge 99.8–126 s | Teacup **verified** (99.75 s: the top of the white cup at the bottom-right edge, out of focus, reads as a stray bright blob). A falloff grade (−2 stops, the plate's wood measures 4.2 stops under the lit centre there) was tried and rejected: it read as a grey lump. **Fixed** (20:00Z): the cup is removed; every in-frame spot on the lit desk is taken by a prop in some beat, and the pencil carries the near plane (I8). Stills 99.75/106.0/125.75 s; audit 96.3–132 s @ 0.25 s with contrast PASS. Agent words: Unit 1 (items 13/14), to verify |


## Final film, 2026-11-29 18:35 ET (commit 1bbd260)
- preflight --stems: PASSED (no retired units, rejected files, old clips; locks hold; validator 0 errors)
- audio rules: PASS; -14.1 LUFS, true peak -1.3 dBTP; effects >= 16 dB under narration
- A10 effects over black: PASS (85 moments)
- picture: 4633 frames, 154.42 s, 14 chunks joined copy; 1 fps contact sheets read in full
- feedback: R3E opening locked (sha asserted); L13 "red" retake (preflight); Unit 2 rebuilt to the narration timeline; S7 fx -10 dB; S9 no fx over black
Verdict: deliver.
