# Unit 5 · Ravi v1: independent review (review worker, Dec 23, 2026, ~06:04–06:27 EST)

All measurements are my own, taken from the delivered `deliver/Unit-05-Ravi-v1.mp4`, the source WAVs, the clean recording and the blends (Blender `-t 1`, read-only). I changed no unit file. Evidence files are in this folder: `pic_timing.json`, `curves_v1.json` / `curves_c16.json` (evaluated object curves), `aud.json`, `aud2.json`, `loud.txt`, `join_pic.json`, `scan_u2v1.json`, `scan_v1.json`, `scan_c16.json`, `texts_v1.json`, `texts_c16.json`, plus crops (`crop_*.png`, `sheet_*.png`).

Frame numbers are Unit 5 local frames in Cut 16 numbering unless marked "out". Output = Cut 16 frame, +6 after F821, +4 more after F1439. I confirmed this map by pixel match at 7 spots: mean diff 0.15–0.98, and the neighbouring frames are worse at F2000.

Word frames come from the production word list (`work/cut16/unit-05/stems/u5.json` / `clock.json`). No speech recogniser is installed, so I couldn't do a fresh acoustic alignment. The voice is sample-identical to Cut 16 (§3), so the word positions are Cut 16's.

## Verdict: 1 FAIL (small, objective) and 4 minor flags; everything else passes

**The fail:** the SPEEDBOAT and HOUSEBOAT leader lines snap on at full length in one frame while their tags are still a 3 % dot.

## 1. Applied items: timing and visibility

**Timing, from the evaluated curves** (accent channel = alpha reaching 1.0):

| Item | Word (frame) | v1 lands | Cut 16 landed |
|---|---|---|---|
| U5-03 SIZE badge underline | "size" 137 | 137 (0) | 134 (−3) |
| U5-20 galleon underline | "history," 639 | 639 (0) | 642 (+3) |
| U5-21 cutter + speedboat underlines | "speed" 661 | 660 (−1) | 663 (+2) |
| U5-27 hearth + heart glow | "is." 1031 | 1031 (0), peak | (new) |
| U5-45 boatness lettering | "Boatness." 2447 | 2447 (0) | 2443 (−4) |
| U5-46 "ness" underline | "ness" 2500 | 2500 (0) | 2507 (+7) |
| U5-47 kind | "Kind" 2554 | 2554 (0) | 2565 |
| U5-47 kind suffix | "kindness." 2580 | 2579 (−1) | 2590 |
| U5-48 dark | "Dark" 2608 | 2607 (−1) | 2618 |
| U5-48 dark suffix | "darkness." 2629 | 2628 (−1) | 2639 |
| U5-49 boat underline | "boat" 2662 | 2661 (−1) | 2668 (+6) |
| U5-12 SPEEDBOAT tag full size | F417 | 417 | (no grow; faded in) |
| U5-14 HOUSEBOAT tag full size | "above" 467 | 466 (−1) | (no grow) |

**All timing: PASS (0 or −1 frame).** The two pauses are checked in §3.

**Visibility against the real background:**
- **The hearth + heart glow (U5-27) is on the dark workshop background, not cream.**
  - Glow pixels go from contrast 3.8:1 at rest to 5.1:1 at the peak. The bright core goes from 5.9:1 to 8.5:1.
  - So it stands out more, not less. **PASS.**
  - Flag (minor): the object is only about 30 px across, so the glow is subtle at phone size. Crop: `crop_1031_rest_peak.png`.
- **The underline accents (U5-03, 20, 21, 46, 49) only add a line under the label, so the label is never less visible than at rest.**
  - The 46 "ness" underline is teal on cream, 3.5:1.
  - The "speed" underlines on the dark map are clearly visible (`crop_661_x2.png`).
  - **Pre-existing, not new:** the SIZE underline is orange (~213,128,62) on cream paper, about 2.4:1. It is the same colour as in Cut 16; v1 only moved it 3 frames. Not a v1 defect, but it is under 3:1 if the film-wide contrast rule is applied to accent lines.
- **The kind and dark words (U5-47/48)** are cream on the dark background, 14:1 at the peak. **PASS.**
- **The boatness lettering (U5-45)** is dark on its porcelain card. **PASS.**
- **The SPEEDBOAT and HOUSEBOAT grows (U5-12/14): FAIL, the leader line pops on.**
  - From the curves: the leader's alpha goes from 0 to 0.78 in a single frame (SPEEDBOAT F408 → F409; HOUSEBOAT F457 → F458). It is full length from the first frame, while the porcelain and lettering start at a 3 % dot.
  - From the pixels: the leader region changes by a mean of **115 levels in that one frame**, then by about 8–13 levels per frame as the tag grows.
  - On screen: a roughly 200 px line flashes on from the boat to an empty point, then the tag grows at its end (`crop_speedboat_408_409_411_413_417.png`, frames 408, 409, 411, 413, 417).
  - In Cut 16 the leader faded in together with the tag.
  - This breaks the grow-from-a-dot entrance and reads as a blink-on.
  - **Fix:** draw the leader from the boat to the tag over the same 8 grow frames (or fade it 0 → 0.78 over them), so the line and the tag arrive together.
  - **Render cost:** ranges 408–417 and 457–466, about 20 frames, -t 1.
  - The bounces and settle after full size look right (curve and strip checks), and the tags settle before the lift (F437) and before the drop (F485).

## 2. "boat" underline crossing the fading "ness" at ~F2653: PASS
- At F2653 both underlines are pale at the same moment: the orange one under "boat" is growing while the teal one under "ness" fades (`crop_boat_underline_2640_2653_2662.png`).
- They sit under different letters and don't overlap, so it reads as the underline moving from "ness" back to "boat".
- It is not a clash, and the word stays readable throughout.

## 3. Sound

**Music: PASS.**
- **One continuous run, volume only.** After the 1 s join crossfade, bed − recording[2,849,864 + n] × envelope has a max error of 1.19e-7 (**1.0 LSB of 24-bit**).
- **No gain jumps.** The envelope's largest per-sample step is 7e-5. Range −24.84 to −18.70 dB.
- **No hidden jump.** Per-second correlation with the recording at that fixed offset is ≥0.967 everywhere.
- **My own block-gain fit** agrees with the envelope to 0.23 dB.

**4→5 join: PASS, seamless.**
- The first second is the outgoing Unit 4 run plus the incoming run: gains 0.0573 → 0.0005 out, 0.0004 → 0.0666 in.
- Unit 4's bed ends at recording sample 11,659,535. Its last 10 ms gain is 0.05730, and Unit 5's outgoing part starts at 0.05731. The first sample equals the predicted continuation to 6e-8.

**5→6 join: PASS by plan.**
- Unit 5 ends at recording sample 7,785,864, which is exactly Unit 6's planned start.
- The real check waits for Unit 6's clean bed. Its volume curve is not built yet; it is flagged in the plan.

**Level every 0.5 s: PASS.**
- Lowest voiced block −55.6 dB (3.5 s), plus one unvoiced block at 10.5 s.
- No stretch of 1 s or more is below −55 dB.
- Cut 16 had runs down to −74 dB at its 5→6 tail.

**Voice over music, compared with Cut 16 using the same voice** (voiced 0.5 s blocks):

| | v1 | Cut 16 |
|---|---|---|
| Median | 23.7 dB | 23.8 dB |
| 5th percentile | 7.8 dB | 8.4 dB |
| Worst | +1.8 dB | −3.1 dB |

So overall the voice-to-music balance is unchanged.

- **Flag (minor, one listen):**
  - Two blocks got closer than in Cut 16 by more than 3 dB: **42.5 s** (3.4 dB, was 8.5; the voice is a quiet word tail at −39 dB) and **84.5 s** (7.7 dB, was 13.0).
  - In two loud-voice blocks the voice sits only 10.6 dB (82.5 s) and 11.9 dB (86.5 s) above the music.
  - The music sits higher in about 24 s of blocks. This is expected: it is a different part of the recording, and the volume curve no longer dips below its under-voice floor.

**Voice and pauses: PASS.**
- The v1 voice equals Cut 16 sample for sample over the first 27 s (max diff 0.0).
- The mix = voice + bed exactly (3e-8).
- The pauses insert silence only at "boats?" and "together." (the build's map: 9,600 and 6,400 samples).

**MP4 audio, loudness, clicks: PASS.**
- The MP4 decodes aligned to the mix (lag 0, AAC residual −35.8 dB).
- **−14.7 LUFS** integrated, LRA 3.2 LU, **true peak −1.8 dBTP**.
- The largest second-difference spike in the MP4 is at 2.436 s and is identical in the mix (a voice transient), so the encode added no clicks.

## 4. Stitch: PASS
- **Picture 4→5:**
  - v1's first frame matches Cut 16's Unit 5 first frame (mean 0.03, 0 px > 30).
  - The step from Cut 16's Unit 4 last frame is 1.50 mean / 288 px in v1, vs 1.50 / 290 in Cut 16. Unchanged.
  - Unit 4 v1's MP4 was still being written during my check (no moov atom), so I used Cut 16's Unit 4 tail. **Re-run this one-frame check once Unit 4 v1 is final.**
- **Picture 5→6:**
  - v1's last frame vs Cut 16's: mean 0.19.
  - The step into Cut 16's Unit 6 head is 0.30 / 1,224 px in v1, vs 0.28 / 1,229 in Cut 16. Unchanged.
- **Sound:** see §3.

## 5. Curve scans: PASS
- **Scanner proven:** on Unit 2 v1 it still catches the canoe blink (`B013 | Card canoe` F1101–1105) and the brass-reader exit drift (1.518 vs rest 1.349).
- **Blinks:** v1 has 0 blinks and 0 effective blinks (Cut 16: 0 / 0).
- **Exit drift:** 1,346 = Cut 16, unchanged.
- **Overshoot:** 2,049 vs 2,041. The **8 new hits are all the SPEEDBOAT/HOUSEBOAT tag grow and bounce** (porcelain, lettering, leader, F408–510). Intended. None disappeared.
- The scanner does not flag the leader pop in §1, because alpha only steps up once. It is not an on-off-on blink. So that defect was found by the pixel check, not the scan.

## 6. Spelling: PASS
- All 19 text objects are identical in v1 and Cut 16.
- Image references are identical too.

## 7. HADI-QUESTIONS.md against the full-context standard: PASS with small fixes
- **Q1–Q6 all give:** the unit, the timestamps (unit and film), the exact words, what's on screen now, each option, and a recommendation with its reason.
- I spot-checked the Q1 word times against the word list: "Or" 0:54.5, "origin." 0:55.8, "need it." 1:05.1. All correct.
- **Fix 1, timebase.**
  - The times are Cut 16 times. After 0:27.4, v1 runs 0.2 s later, and 0.33 s later after 0:48.0. For example, Q1's "Or" is at 0:54.7 in the v1 video Hadi will watch.
  - The film times will also move about 2.03 s earlier once Unit 3 v2 lands (Unit 4 is +20 frames).
  - Say plainly: "times below are in the v1 video", and give v1 times.
- **Fix 2, unexplained shorthand.**
  - Q3 says "the clean-recording music fix (C)", but "(C)" is not explained in this file. Write: "the music re-cut from the clean recording, which no longer runs short at the film end".
  - The Q6 heading's "B050→B051" is internal beat numbering. Drop it or explain it.
- **Fix 3, Q2 reference.**
  - Option A cites "the galleon arrow in Unit 3 v2" as the glow model. That exact glow just failed contrast on cream in the Unit 3 v2 review and is being recoloured.
  - Say so, or describe the glow on its own terms.
- **Suggestion:** add the SPEEDBOAT/HOUSEBOAT leader fix to the change list (it is objective, not a question), and the 42.5 s / 84.5 s listen note.

## Recommended next step
1. Fix the leader entrance on both tags: draw or fade the leader over the 8 grow frames. Re-render about 20 frames (408–417, 457–466) and splice. A seam test is needed first, because the build found that unchanged frames don't splice cleanly against Cut 16. Here the splice is v1-into-v1, from the same render pass, so it should be clean.
2. Apply the three small HADI-QUESTIONS.md text fixes.
3. Re-check the 4→5 picture step once Unit 4 v1 is final.
4. Everything else can stand.

Nothing was published.

Time: about 23 minutes against a 20-minute estimate, within 2×.
