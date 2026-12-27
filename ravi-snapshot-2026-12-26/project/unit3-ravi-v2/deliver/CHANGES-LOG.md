# Unit 3 · Ravi v2 — changes log (Dec 23 2026, ~04:35–05:05 EST). NOT published.
Frames = original Unit 3 numbering (v1 pause map applied at assembly; v2 keeps 4,084 frames, no shift).

| Item | Worker | What | Edit s | Verify s | Proof chosen (why) |
|---|---|---|---|---|---|
| Label size | W1 | 1 test frame (2700): Oswald 16 px / Oswald 24 px / Unit 2 lowercase Lora | ~60 coord. | look | 1 frame render 21 s (comparison only; unit unchanged) |
| 2 shimmer, audit F1 | W2 → W2b | 24-ring shaft; cream #FFD694 band tail→head 3970–3982, peak mid-shaft 3976, head last 3978 | 353 (W2, orange 20 f, superseded) + 153 (W2b) | 53 + 62 | short range 3958–3994 in batch (look must be seen) |
| 3 galleon glow, audit F2 | W3 (+coord retime) | amber #F6BF63 via Bounce colour; 12 f envelope 1514→1518 peak→1520 hold→1526 off | 254 + ~60 retime | 47 | short range 1508–1536 in batch |
| 4 arrowheads, audit F3 | W4 → W4b | canoe+hovercraft heads ramp teal→HONEY #E69F37 over 10 f from "both" 2913, ride existing return to neutral by 2944 | 303 (W4 amber glow, superseded) + 117 (W4b) | 41 + 53 | range 2905–2948 in batch (shared segment with item 5) |
| 5 flash on "keep", audit F4 | W5 | whole photo block +14 f: blades close/flash peak on 2990; photo on 2996–3008; off unchanged 3055 | 264 | 38 | code keys + range 2905–3012 in batch; photo inset pixel-identical to v1 from 3008 on |
| 5 shutter sound, audit F5 | W5b | volume-duck + separate shutter — REJECTED by Hadi 04:50; not used | 122 | 59 | — (audio waits on clean music source) |

Coordinator: merge of W3+W4b+W5+W2b into Picture-03-Ravi-v2.blend 10 s; ONE batch render 84 s for 174 frames (s1 29 s/29 f, s2 37 s/108 f, s3 18 s/37 f); per-update pixel check 17 s; assembly picture-only.
Kit: kit/audio.py gained gain_env/effects + envelope proof (W5b) — left UNUSED for Unit 3 per Hadi 04:50; pre-change copy in unit3-ravi-v2/kit-backup/.

## Sound (J7b, Dec 23 2026 ~05:18–05:38 EST) — clean music + shutter as its own sound
| Item | What | Proof chosen (why) |
|---|---|---|
| Music | Replaced the Unit 3 score (which had the shutter mixed in AND a hidden loop jump at local ~1:41 since Cut 13) with ONE continuous run of the clean recording workshop-score, in-point 42.507 s, chosen by measured similarity to the music it replaces at the Unit 2→3 join (clean-music/PLAN.md). Volume curve = Unit 3's own Cut 16 ducking, re-timed with the moved voice, floored at the under-voice level (−24.84 dB) so the old splice ramp (~5 s, −31 dB) no longer dips. First second: 1 s equal-power crossfade from Unit 2's continuing run. | no render (audio). Proof: bed = recording × envelope × crossfade, max error 1.0 LSB (24-bit) over all 6,534,400 samples |
| Shutter | Clean original shutter sample × 0.346 (the exact Cut 13 gain) as its own effect, at sample 4,745,643 = moved flash start (out frame 2964) + 4,843 samples — the Cut 13 flash-to-sound relation. Audible onset frame 2969.7 = flash peak / "keep" (2970). | matched filter on the final mix: found at exactly that sample; nothing left at v1's wrong spot (2911); no shutter anywhere in the clean recording |
| Voice | unchanged from v1 (17 whole takes, same pause map) | mix − music − shutter equals v1 voice to 1 LSB |
| Assembly | Unit-03-Ravi-v2.mp4 = picture-only file (video stream copied, framemd5 identical) + new sound, AAC 256k | 4,084 frames, 136.13 s, 26.0 MB |

## Contrast fix (Dec 23 2026, ~06:04–06:27 EST) — independent review FAIL on 3 accents fixed
Review (review/INDEPENDENT-REVIEW.md): glow, arrowheads, shimmer all lightened their object toward the cream tray. Same mechanism, keys, frames; colour only. Frame numbering: scene = original Unit 3 frames; video = v1 pause map applied (offsets −10 / −20 / −44 here).
| Item | Worker | What | Edit s | Verify s | Proof (why) | Contrast at peak vs cream (rest → old v2 → new) |
|---|---|---|---|---|---|---|
| C1 galleon glow | C1 | added emission amber (0.922,0.521,0.125) → deep ember amber lin (0.440,0.090,0) | 18 | 25 | 1 frame (scene 1518) 43 s, then batch | 9.7 → 1.28 → **3.55** |
| C2 arrowheads | C2 | shared colour HONEY #E69F37 → deep honey **#B16D19** (same hue); peak is 2923 (no hold) | 52 | 22 | 2 one-frame tries 43 + 39 s, then batch | 5.9 → 2.0 → **3.6** |
| C3 shimmer | C3 | cream band, strength to 1.48 → hot red-orange glint lin (1.040,0.024,0), strength held 0.36; same 24-ring sweep | 59 | 38 | 2 one-frame tries 39 + 40 s (queue 39 s), then batch | 3.9 → 0.99 → **3.9** (brightest 10 % 3.3) |
Coordinator: merge C1+C2+C3 into Picture-03-Ravi-v2c.blend 17 s; ONE batch render at -t 1 (Unit 4 render running) c1 1508–1536 39 s, c2 2905–2950 49 s, c3 3958–3994 98 s = 186 s / 112 frames; assembly 394 s; audio stream copied from the previous v2 (md5 identical); QA 199 s. Wall ~24 min vs 30 estimate.
Previous file kept: deliver/Unit-03-Ravi-v2-pre-contrast.mp4. Strips: deliver/strips/C1-galleon-glow.png, C2-arrowheads-deep-honey.png, C3-speedboat-shimmer.png.

## Shimmer made visible (C3b, Dec 23 2026 ~06:28–06:47 EST)
Why: the contrast-fixed C3 shimmer passed 3.9:1 but looked identical to rest at any size — its band spans ~19 of the 24 shaft rings at the peak (sum of weights 18.9), so the whole arrow only turned slightly hotter; no travelling glint was visible.
| Item | What | Edit s | Verify s | Proof (why) | Result |
|---|---|---|---|---|---|
| C3b shimmer bead | Existing 24-ring sweep kept unchanged. Added a compact travelling glint bead on the shaft (new objects `Shimmer bead | speedboat | rim/core`, parent `Vector | speedboat`, `lesson`=3 so the fast renderer draws them): dark rust rim sleeve ~2× shaft width (sRGB 120,28,12) with a hot cream-gold core stripe (255,196,92) on top. Position each frame = centroid of the existing sweep (tail→tip scene 3970–3982, mid-arrow on "perpendicular" 3976, gone as the arrowhead light peaks); grows from a 3 % dot over 3 frames and shrinks back. Script `contrast-fix/C3b/apply.py` (dump-compare: 0 existing keys/materials changed). | 6.5 (script) + ~4 min writing | 3 × one 7-frame test render (38 + 38 + 41 s; try 1 invisible: new objects lacked the `lesson` prop; try 2 bead short; try 3 longer, final) | looked at phone size (640 px) — bead obvious | rim vs cream **8.4:1**, core vs rim **8.8:1** (measured in render, scene 3976); bead centroid ~52 % along the arrow on the word |
Render: scene 3966–3990 at -t 1, 42 s (ran beside the scene-retime proof renders). Splice: full yuv420p reassembly (no RGB round-trip) 340 s; audio stream copied (sha256 of audio stream identical). Changed output frames 3929–3936 only (MSE > 2); all others MSE ≤ 0.27 (encode noise). Previous file kept: deliver/Unit-03-Ravi-v2-pre-shimmer.mp4. Scene: work/project/opening/Picture-03-Ravi-v2d.blend. Strip: deliver/strips/C3b-speedboat-shimmer.png. Wall ~19 min vs 20 estimate.
