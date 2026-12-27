# Unit 6 · Ravi v1: independent review (R6)

Reviewer R6, Dec 23, 2026, 07:53–08:12 EST (about 19 min against a 25 min estimate). Read-only. No unit file was changed and nothing was published.

**Verdict: 2 FAIL / 6 flag / rest pass. Do not deliver until FAIL 1 is fixed.** It needs a re-assembly only, no render.

- **FAIL 1 (U6-37 "house" grow is missing from the delivered movie).** Delivered `Unit-06-Ravi-v1.mp4` frames for Cut 16 F1910–1943 (out 1916–1949) are Cut 16 pixels. The max difference is 5 levels and no frame differs by more than 20 levels. In those frames "house" still fades in exactly as in Cut 16. The builder's own `QA-video.json` shows the same thing (`changed_ranges_maxdiff "1910-1943": 3`). The deliver strip `U6-37-house-label-grow.png` also shows the v1 row identical to Cut 16 (faded word at F1917).
  - **Cause:** `logs/assemble.json` lists 10 segments and omits `work/seg/v1_1910_1943.mp4`. `logs/segments.json` lists all 11.
  - The rendered segment itself is correct. It has 34 frames, rendered 12:41:45 from the merged `Direction-06-Ravi-v1.blend`. "house" region pixel counts are 21 / 21 / 109 / 342 / 969 / 1498 / 1723 at F1912 / 1913 / 1914 / 1915 / 1917 / 1919 / 1921, so it grows from the dot to full on "house." F1921.
  - **Smallest fix:**
    1. Re-run `scripts/assemble_u6v1.py` with that segment in the list. No render is needed.
    2. Re-mux the Option A file.
    3. Seam-check out 1915/1916 and 1949/1950 against Cut 16 F1909/F1944.
    4. Regenerate the U6-37 strip from the movie.
  - About 3–5 min. All the audio checks below stay valid, because audio doesn't change.
- **FAIL 2 (HADI-QUESTIONS Q4b chime times are wrong for the file Hadi will hear).** The chimes in `Unit-06-Ravi-v1-musicA-compare.mp4` play at **0:22.8, 0:24.7, 0:26.0, 0:55.3, 0:57.9, 1:02.0 and 1:13.2**. The questions file says 0:25.4, 0:27.3, 0:28.6, 0:57.6, 1:00.2, 1:04.3 and 1:15.5.
  - I located these by residual against the clean recording (§5).
  - The inventory's chime frames (F746, F803 …) are positions in the `u6-score.wav` file. That file starts 62 frames (2.07 s) before the unit, so they are not Cut 16 unit frames.
  - The labels "as each drum locks price / capacity / time aboard" may therefore also be misattributed. The first chime at 0:22.8 falls inside the 2.5 s pause after "a different three.", before "Try price" (0:24.98).
  - **Fix:** text edit only. Re-check what is on screen at the true times and correct Q4b.

---

## 0. Frame map (proven first)

- v1 = **2,346 frames**, 78.2 s. Cut 16 Unit 6 = 2,340 frames, so the net is +6. Video and audio durations are both 78.200 s.
- Cut 16 Unit 6 local F = Cut 16 film decoded frame index 13,232 + F − 1. Decoding from 441.0 s, index 0 = local F−1.
- **Proven map:** out = F for F ≤ 365; out = F + 17 for 366 ≤ F ≤ 1613 (F365 held 17×); F1614–1624 are dropped; out = F + 6 for F ≥ 1625.
- **Pixel proof** at 11 spots (F30, 200, 350, 500, 900, 1300, 1600, 1700, 2000, 2200, 2340): the right frame beats ±1 and ±10 at every spot where the picture moves. For example, F1700 scores 0.113 against 4.82 at ±1, and F2200 scores 0.07 against 2.37. The brightness shift is ≤0.01 level everywhere. See `scratch/fm.py`.
- **Items reconciled:** the changes log covers all 13 apply-on-upgrade items. The 4 Hadi's-call items (U6-14, U6-27, U6-35, U6-44 chimes and music) are not applied:
  - The pause after "a different three." is still 2.57 s, the same in v1 and Cut 16.
  - Untouched frames match Cut 16 (§7). Nothing outside the 11 edit ranges differs.

## 1. Timing (measured from pixels in the delivered MP4, Cut 16 frame numbers)

The level is the mean of the changed-pixel region, normalised 0 (rest) to 1 (peak).

| Item | Word | v1 reaches ≥0.93 | v1 = 1.00 | Cut 16 | Verdict |
|---|---|---|---|---|---|
| U6-04 "houseboat" | F62 | first pixel F55 (dot 54), ~full F62 | F63 | fade, late | pass |
| U6-04 "cutter" | F81 | first F73, ~full F80–81 | F81 | fade, late | pass |
| U6-07 "a home" | F233 | first F226, full F232–233 | F233 | fade | pass |
| U6-07 "patrol" | F278 | first F271, full F277–278 | F278 | fade, +4 | pass |
| U6-11 drums | F461 | 0.93 at F461 | F464 (plateau 463–468) | no accent | pass |
| U6-20 arrowheads | F988 | 0.96 at F988 | F991 | none | pass |
| U6-21 "transport" | F1070 | 0.98 at F1067–1071 | F1072 | 14 early | pass |
| U6-22 "sport" | F1132 | 0.98 at F1130–1132 | F1135 | 8 early | pass |
| U6-25 "both" | F1247 | 0.97 at F1247 | F1250 | none | pass |
| U6-32 step flare | F1545 | 0.93 at F1545 | F1546 | none | pass |
| U6-37 "house" | F1921 | **not in movie (FAIL 1)** | — | fade, +19 | FAIL |
| U6-38 "live on." | F2023 | 1.00 at F2023 | F2023 | none | pass |
| U6-41 average glint | F2286 | 0.98 from F2279 | F2284 | +10 late | pass, flag |

Untouched neighbours are unchanged, so no pull leaked: every frame outside the 11 ranges matches Cut 16 (§7).

U6-41 flag: the glint is a slow 1.4 s rise that starts at F2242, dips once at F2252–2255, and holds at full to the end. It reads as "brightening into average", not a peak on the word. It's acceptable, but a listen-and-look item.

## 2. Visibility and pop-ons

- **Contrast**, as luminance ratio of the object against a ring of background around it, rest → peak:
  - Step flare U6-32: **2.34 → 3.21** (passes ≥3:1 only at peak, barely).
  - House glow U6-38: 6.16 → 7.93.
  - The builder's numbers for drums, arrowheads and "both" use another method; I confirmed only that each region rises and returns to rest (§1 curves).
  - Phone-size sheet (640 px, rest left, peak right): `review/evidence/phone-size-accents.png`.
  - **Flag (c):** the step flare and the "live" glow are visible at phone size but are the weakest accents in the unit. This is a taste call, not a fault.
- **No pop-ons, and the label_grow dot bug (f).** I evaluated scene visibility (alpha > 0.002 and scale > 1e-6) for every object, every frame, in Cut 16, v1 and v1-RETIMED (`evidence/vis_*.json`):
  - Exactly 36 objects changed their first-visible frame, and all of them are intended:
    - ID labels and leaders first appear at the dot frames 54/73.
    - Role labels at 225/270.
    - "House" and "Long label" at 1913.
    - Arcs and "Use" for transport at 1050 (+14) and sport at 1113 (+8).
    - The glint at 2250 (−10).
  - **No object became visible from F1**, and none earlier than intended. The RETIMED scene's runs equal v1's runs through the pause map, with 0 mismatches.
  - Leader lines grow with the tag. The largest one-frame jump in the "houseboat" tag+leader region is 78 of 360 px, so there is no snap-on.
- **(d) "house" leader tilt at the first bounce:** it isn't in the delivered movie (FAIL 1). In the rendered segment (`evidence/s37_sheet.png`) the short leader visibly swings while staying attached during the hop. Flag it for Hadi's eye after the re-assembly; it's the same kind of motion as the ID-tag leaders.

## 3. Pauses and voice

- **Voice gaps from the waveform** (10 ms RMS, −45 dB threshold):
  - "axes?": 1.08 s → **1.64 s**.
  - "come from?": 1.97 s → **1.61 s**.
  - Every other gap is identical (0.98 / 1.47 / 2.57 / 0.76 / 0.80 / 1.14 / 1.38 / 0.95 / 1.15 / 1.18 / 3.28 / 1.22 / 1.24 / 0.96 / 1.62 / 0.98 / 1.73 / 1.37 s).
  - The 2.57 s after "a different three." is unchanged.
- **Voice versus Cut 16 voice** (offset 3,200 samples, proven exact): the max difference is **0.0** after inserting 27,200 zeros at 620,800 and removing 17,600 at 2,580,800. The insert is pure zero. The removed audio is −75.9 dB RMS, −62.9 dB peak room tone.
- **Mix B − voice − bed:** max 3e-8, so there is no effects track.
- **(a) Hold after "axes?":** it is a picture freeze, not a sync fault. **Pass with flag.**
  - The consecutive-frame difference over out 365–382 is ≤0.001 level, so it is truly frozen. Only the two boat drawings' slow turn stops (builder: about 0.15 px per frame, about 1.2° in total).
  - Against the ideal picture, the error grows from 0.09 to 0.60 levels mean (320 px gray) over out 366–388.
  - Nothing lands on "three axes?". The only timed change in that window is the role-label fade-out, which now starts at the end of "axes?" rather than on "three". That's an exit, so a 0.5 s later start is not a word-landing fault.
  - At normal viewing a 1.2° pause in a slow turn is not visible as a stall.
  - If Hadi wants zero frozen motion, the builder's fix is the correct smallest one: re-time the scene with the hold and stretch only the 8 boat-drawing rotation curves, then re-render about F366–457 (about 92 frames, about 30 s of Blender time at -t 1). Not needed now.
- **(b) "come from?" cut:** **pass.**
  - The consecutive mean difference across the cut (out 1613→1614) is 0.010. Normal frames around it in v1 measure 0.009–0.012, and Cut 16 measures 0.006–0.012.
  - The 0.57 px step is indistinguishable from ordinary frame-to-frame drift.

## 4. Music Option B

- **One run, volume only:** bed = recording[7,785,864 + n] × `u6-envelope.npy`[n], max error 1.19e-7 (≤1 LSB of 24-bit) on every sample. Correlation of the bed against recording × envelope is 1.000 in every second. There is no splice.
- **Envelope:**
  - −24.84 dB under voice and −18.84 dB in gaps, the Units 3–5 levels.
  - Max change 0.011 dB per sample (smooth), and never below −24.84 dB before the end fade.
  - My own 400-sample block-gain fit confirms min −24.84 and max −18.84 dB.
  - **(e) Ceiling cap:** the maximum is exactly the gap level −18.84 dB, so the cap only clips a fitting spike to the normal gap level. There is no audible step. Pass.
- **5→6 join:** Unit 5's bed ends at recording sample 2,849,864 + 4,936,000 = **7,785,864**, exactly where Unit 6 starts. The first-sample prediction error is 7e-8. The envelope is −24.84 dB on both sides, a 0.00 dB step. Levels per 0.5 s are −45 to −40 dB across ±4 s, with no dip and no crossfade. Pass.
- **Fade:**
  - Last 4 s per 0.5 s: −45.6, −44.0, −40.3, −48.5, −54.3, −59.3, −68.8, −80.0 dB.
  - The last sample is 0.0, smooth to the last frame.
  - The only blocks below −55 dB are in the last 1.5 s. The lowest voiced block is −56.7 dB at 76.5 s, where the tail of "average" (speech ends at 76.83 s) is about 0.3 s.
  - Under 1 s, so pass.
- **Chimes and shutter absent:** this follows from the sample-exact identity above. No tone can exist above 1 LSB.
  - The spectral check at the true chime positions (§5 list) gives residuals at −68 to −182 dBFS, against −43 to −50 dB in A.
  - Shutter cross-correlation peak is 0.027, which is noise.
  - Pass.
- **Loudness:**
  - B is −14.7 LUFS and A is −14.8 LUFS (ebur128).
  - MP4 audio against the built mix: lag 0, correlation 0.99989, 3,753,600 samples.
  - Largest sample step is 0.1666 in the mix and 0.1662 in the MP4, so the encode added no clicks.
  - I didn't re-measure true peak; the builder reports −1.9 dBTP.

## 5. Option A comparison file

- **Picture:** video stream MD5 is identical to B (`66afc87b…`). Voice is the same take. Only the music differs. Pass.
- **A is Cut 16 music:** the A music is the Cut 16 film bed for this unit, cut at the unit start with no pause mapping, then zero-padded.
  - Its fade-in dips the first 0.25 s to −58.4 dB, against −42.8 dB in B.
  - Its music ends at 75.92 s, so the last 2.28 s are silent.
  - It is 1.6 dB lower than B.
- **A/B not swapped:** the residual against the clean recording shows tones in A at **22.75 s (590 Hz, −43 dB), 24.65 s (740 Hz), 26.00 s (880 Hz), 55.30 s (490 Hz), 57.90 s (735 Hz), 62.00 s (980 Hz) and 73.20 s (490 Hz)**, plus a faint 720 Hz tick at 20.2 s. B has none.
- **Flag:** because A isn't mapped through the pause edits, each of A's chimes is 17 frames (0.57 s) early against the picture moment it had in Cut 16, or 6 frames early after the second cut.
  - If Hadi judges "do the chimes ring on the drum locks", A misrepresents the timing by half a second.
  - Mapping it isn't allowed for real music (no cuts), so either say so in Q4b or accept it, since A is for comparison only.
- See FAIL 2 for the timestamps.

## 6. Joins

- **5→6 picture:** Unit 5 v1 last frame → Unit 6 v1 first frame measures mean 0.189, brightness shift +0.06, 970 px >30. The Cut 16 reference is 0.28 / 1,229, and the builder's measurement is 0.19.
- Unit 6 v1 F1 equals the Cut 16 unit frame (0.034). Pass.
- **Film end:** the last frame equals Cut 16's last frame (builder: max diff 1; my mapped pixel test at F2340 gives 0.051). The end hold is unchanged. Music fade per §4.
- **No black frames:** minimum mean luma is 23.4, the dark concept-space background, the same as Cut 16. Pass.

## 7. Scene, scans, spelling

- **Untouched frames:** 1,907 frames outside the 11 edit ranges match Cut 16. The worst mean is 0.17 level and the worst max is 12 levels at 320 px. Mean brightness shift is +0.004 level, so there is no YUV→RGB darkening. Pass.
- **Scans proven first:** `curve_scans.py` on Unit 2 v1 (F1080–1120) catches the known "B013 | Card canoe" blink.
  - On v1-RETIMED (F1–2346): 0 blinks, 0 effective blinks, 123 overshoot and 77 exit-drift hits. That's the same count as the builder's v1 scan, and Cut 16 has 0 / 120 / 77.
  - I didn't re-classify the 3 new overshoot entries one by one. The builder says they are leader length on the dot frames at alpha ≤0.03, which is consistent with my visibility map (leaders first visible on the dot frames).
- **Scene length:** the RETIMED scene is 1–2,346 and its per-object visibility equals v1 through the map (0 mismatches).
- **Spelling:** `texts_Cut16-orig.json` = `texts_Ravi-v1.json` = `texts_Ravi-v1-RETIMED.json`, 29 objects, identical. Pass.
- **Sign:** there is no workshop in Unit 6 and no new objects. Pass.

## 8. HADI-QUESTIONS.md

- The full-context structure is good: unit, words, screen, options, recommendation and cost. None of Q1–Q4 is applied in v1 (§0).
- **Q4b timestamps are wrong → FAIL 2.**
- **Flags, smaller timestamp drift:**
  - Q1 says "0:22.1 to 0:24.9". The measured silence is 22.41–24.98.
  - "Smaller things" item 1 says "0:12.1 to 0:13.5". The picture hold starts at 12.13 s, but the voice gap is 12.76–14.40, so the pause ends at 14.4 s.
  - Item 2 says "0:52.7 to 0:54.3". The measured gap is 53.0–54.61.
  - Q3 writes "0:60.2"; it should be 1:00.2.
  - Item 3 still names "patrol" among the group labels without explaining. Minor.
- **Add to Q4 or the smaller things list:** the A-file chimes are 0.57 s early against the picture (§5).

## Not checked and why

- **Curve landings per item:** I judged by pixels instead. The builder's curves say ±0 and the pixels agree.
- **Scene proof renders:** I relied on the builder's `retime_proof.json` (mean ≤0.54) plus my visibility-map equality, to save Blender time.
- **Not done:**
  - A leftover-key audit beyond visibility.
  - A voice-over-music closeness comparison against Cut 16 block by block. B is 1.6 dB hotter by design, the same as Units 3–5.
  - A true-peak re-measurement.
  - A safe-area pass on the changed labels.
- U6-37 timing, its leader-tilt look and its seams can be checked only after the re-assembly. **Re-review just that range (out 1910–1955) and the new strip before delivery.**

Evidence: `review/evidence/` (`vis_orig/v1/rt.json`, `scan_u2.json`, `scan_rt.json`, `audio_core.json`, `audio_chimes.json`, `audio_AB_chimes.json`, `timing_pixels.json`, `phone-size-accents.png`, `house_crop.png`, `u604_sheet.png`, `s37_sheet.png`). Scripts are in `review/scratch/`.
