# Unit 3 · Ravi v2 — independent review (review worker, Dec 23 2026, ~05:39–06:15 EST)

All measurements are my own and are taken from the delivered `deliver/Unit-03-Ravi-v2.mp4`, the source WAVs and the blends. I changed nothing in any unit file. Evidence files are in this folder: `pic2.json`, `pic3.json`, `aud.json`, `aud2.json`, `join.json`, `join2.json`, `lastframe.json`, `scan_*.json/.log`, `texts_*.json`.
Frame numbers are 1-based output frames of the 4,084-frame unit (confirmed: 4,084 decoded frames). Original-to-output mapping is recomputed from the v1 pause map (`map.py`).

**Verdict: 1 FAIL (accent contrast on cream, 3 of 4 accents) and 2 minor flags. Everything else passes.** Timing, sound, music, stitch, scans and spelling all pass.

## 1. Approved picture changes: timing and visibility

| Change | Word (Words.csv → out frame) | Measured in video (v2 − v1 pixel diff) | Timing | Visibility vs background |
|---|---|---|---|---|
| Galleon arrow glow | "direction." orig 1518 → **1508** | rises from 1505, full **1508–1510**, gone by 1516 | **PASS** (0 f) | **FAIL**: the dark-brown arrow (RGB ~70,50,28; 9.7:1 against cream 246,228,193) brightens to ~248,196,111. That is **1.28:1** against the cream table, below 3:1 for about 6 frames (1507–1512). At its peak the arrow fades into the background instead of glowing. |
| Arrowheads to honey | "both" orig 2913 → **2893** | ramp starts **2894**, full by ~2902, held, then returns | **PASS** (+1 f) | **FAIL**: the teal heads (~1,97,77; 5.9:1) become honey ~209,150,57, which is **2.0:1** against cream for the whole held stretch (~2900–2925). The colour change is seen, but the heads are harder to see than before. |
| Photo flash | "keep" orig 2990 → **2970** | frame brightness 0.53 → 0.75 (2967) → 0.90 (2969) → **peak 0.968 at 2970** → back to 0.53 at 2974. The v1 flash (peak 2955) is gone. | **PASS** (0 f) | PASS. The flash curve is identical to v1's, just moved. |
| Speedboat arrow shimmer | "perpendicular" orig 3976 → **3932** | band travels from the tail (x≈648, y≈369 at 3927) to the head (x≈719, y≈498 at 3937). Centre of travel **x≈689 at 3932**, the midpoint of the arrow. | **PASS** (mid-arrow on the word) | **FAIL**: the band colour ~252,229,167 is **0.99:1** against the cream background. Where it passes, the orange arrow (~190,74,35; 3.9:1) turns cream, so it reads as a **gap travelling along the arrow**, not a glint. |

- **Word timings:** v2's voice is sample-identical to v1's (§3), so the word positions are v1's. These are the production Words.csv alignment mapped through the pause map. No speech recognizer is installed, so I could not do a fresh acoustic word alignment.
- **Why it fails:** all three accents make the object *lighter*, toward the cream table. The fix is to keep the accent's contrast ≥3:1 against cream: a deeper amber/orange (for example ~190,105,20 = 3.2:1, or ~176,96,18 = 3.7:1), or a glow drawn *around* the shape rather than lightening the shape itself. This needs a short re-render of the three ranges (1505–1516, 2894–2944, 3926–3938).
- **Hadi's call:** the colours are a taste choice, but legibility (≥3:1) is an objective standard, so this is a fail as built.

## 2. Shutter sound: PASS
- The residual (v2 mix − clean bed − v1 voice) is non-zero **only at samples 4,748,594–4,763,800**, which is the shutter. There is nothing else anywhere.
- **Placement:** the matched filter (clean shutter) on the v2 mix peaks at sample 4,748,594 (NCC 0.214). The next-best spot more than 1 s away scores 0.052, the clean bed scores 0.048 max, and v1's old wrong spot (frame 2912.9, NCC 0.057) no longer has a shutter.
- **Timing:** audible onset (10% of peak) at **frame 2969.7**. That is 5.7 f after 2964 (the builder's flash start = blades start), 2.7 f after the first bright frame (2967), and 0.3 f before the brightest frame (2970, "keep"). The sound sits inside the flash.

## 3. Music: PASS, with one minor flag
- **One continuous run:** after the 1 s crossfade, bed − recording[2,040,335 + n] × envelope has a max error of **1.2e-7** (≈1 LSB of 24-bit). The envelope's largest per-sample step is 4.3e-5, so there is no gain jump. Range −24.84 to −18.64 dB. Per-second correlation with the recording at that fixed offset is ≥0.945 everywhere, so there is no hidden jump. No shutter in the bed (NCC ≤0.048).
- **Level every 0.5 s:** minimum −56.2 dB. Only 3 isolated half-second blocks are below −55 dB (13.5 s, 20.5 s, 27.5 s), and there is **no stretch ≥1 s below −55 dB**.
- **Voice vs music, v1 → v2 (voiced 0.5 s blocks):** median 24.2 → 24.9 dB; 5th percentile 10.7 → 12.2 dB; worst 2.6 → 6.6 dB. On the whole, the voice stands out *more* than in v1.
- **Raised stretches:** v2 music is ≥3 dB louder than v1 in 22.5 s of blocks, mostly 86–106 s, where the old −31 dB splice ramp was. There the voice is ~−15 to −20 dB against music at ~−36 to −41 dB, so the voice is about 20 dB above the music. The lowest voiced block in those stretches is 8.0 dB.
- **Flag (minor):** two blocks got noticeably closer than v1:
  - 102.5 s: 9.6 dB (v1 21.8)
  - 132.5 s: 9.4 dB (v1 16.2)

  Both are word-tail blocks where the voice is quiet (−30 / −31 dB), so this is unlikely to be heard as competing. It is worth one listen at 1:42 and 2:12.
- My ≥3 dB count (22.5 s) is larger than the builder's "6.95 s raised". The difference is expected: v2 plays a different part of the recording, so the music's own loudness differs too, not just the volume curve.

## 4. Loudness, peak, clicks: PASS
- **MP4:** −14.5 LUFS integrated, LRA 3.6 LU. My ffmpeg true-peak line did not print; the builder's report gives −1.8 dBTP, and v1 was −1.7.
- **Click candidates:** 98.957 s is the shutter's own attack. 49.28 s and 86.95 s are in the voice and identical in v1 (second-difference identical in v1 mix and voice, bed ~0). So they are voice plosives, not new.

## 5. Stitch: PASS
- **Picture 2→3:** v2's first 3 frames are bit-identical (framemd5) to v1's, which passed the Unit 2 FINAL → Unit 3 stitch.
- **Picture 3→4:** v2's last frame differs from v1's by codec noise only (max 7 levels, 0 px >8). The step into Unit 4's first frame is 0.95 mean (v1 0.88), with the same 36 px >30. No new jump.
- **Sound 2→3:** the Cut 16 film bed ends at exactly recording 137.80 s at gain 0.0571. Unit 3's first bed sample equals the predicted next sample to 2.5e-5, smaller than a typical sample step of 2.1e-4, so the join is seamless. The crossfade's outgoing gain goes 0.0572 → 0.0008 and its incoming gain 0.0009 → 0.0574 over 1 s. It fits the two recording runs to 3e-4.
- **Sound 3→4:** Unit 4's clean bed continues the same recording run. Last block gain 0.05730 vs first block 0.05730 (step 6e-6 dB), both fitting to 1.2e-7. Seamless.

## 6. Curve scans: PASS
- **Scanner proven:** on Unit 2 v1 it still catches the known canoe blink (`B013 | Card canoe`, frames 1101–1105) and the brass-reader exit drift (`B019 | Brass reader`, 1.518 vs rest 1.349).
- **v2 scene (`Picture-03-Ravi-v2.blend`, 1,863 channels):** 0 blinks, 0 effective blinks. Exit drift 2, the same two intended slides as v1 (walnut cover, order register).
- **Overshoots:** 11 vs v1's 3. The 3 old ones are unchanged. The **8 new ones are all the arrowhead colour ramp** (`Map | canoe/hovercraft | head honey W4b`, Body/Bounce colour, teal → honey peak at 2923 → neutral by 2944). This is an intended rise-and-return of a colour, not motion.

## 7. Spelling: PASS
- 91 text objects. v2 = v1 = the original Cut 15 Unit 3, identical names and bodies.

## Recommended next step
Re-colour the three accents (glow, arrowheads, shimmer) so each stays ≥3:1 against cream: darker/saturated amber, or a halo outside the shape. Re-render only those three short ranges. Then repeat check 1 (one frame per peak is enough as proof). Everything else can stand as is. Nothing was published.
