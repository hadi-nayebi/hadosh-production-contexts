# Precomputed reference numbers (2026-12-23 ~23:25 EST, before renders landed)

Measured from existing files only; ffmpeg -threads 1, one decode at a time.

## Reference encodes
- Unit 5 v3 `unit5-ravi-v2/deliver/Unit-05-Ravi-v3.mp4`: h264 1280×720 30/1,
  **3095 frames**, AAC 48 kHz stereo, sha256 `7ab820c7…ccd1`,
  loudness **−14.77 LUFS / −1.85 dBTP** (encode). Decoded-audio PCM sha `d39e3e0f…`.
- Unit 6 v2 `unit6-ravi-v2/deliver/Unit-06-Ravi-v2.mp4`: **2346 frames**,
  sha256 `227834cd…f6`, **−14.76 LUFS / −1.94 dBTP**, decoded PCM sha `a6c2ae50…`.
- Unit 4 v4 `unit4-ravi-v2/deliver/Unit-04-Ravi-v4.mp4`: 1962 frames, sha256 `42b4e908…`.

## Mixes (must be untouched)
- `u5-v2-mix.wav` sha256 `ae21e127…`, −14.77 LUFS / −1.88 dBTP (wav).
- `u6-v2-mix.wav` sha256 `9cd47832…`, −14.76 LUFS / −1.87 dBTP (wav).
- B040 v3 `origin-grid/build-final/B040-exposure-v3.png` sha256 `0f397f56…`.

## Joins (reference frames, expect same within encode noise)
- 4→5 (U4 v4 f1962 vs U5 v3 f1): mean diff **1.491**, luma step **1.254**.
- 5→6 (U5 v3 f3095 vs U6 v2 f1): mean diff **0.283**, luma step **0.026**.

## Known-bad proof of the script
`review_check.py` run with the reference encode as the "new" film:
- All unchanged/audio/format checks PASS with zero diffs.
- **f1962 check FAILS on U5 v3 as it must**: lit pixels (>40) 274,455 (f1961)
  → **247,512 (f1962, −10.65%)** → 273,865 (f1963). Pass bar for v5: max
  frame-to-frame lit-pixel step < 5% across f1960–1964.
- End hold v3 f2995 vs f3095: mean diff 0.013 (static). Pass bar mean ≤ 2.5.

## Arrowhead flicker (scene-side, already proven; grid bake adds objects only)
- U5: `unit5-ravi-v2/flicker/qa-kit.json` — size_jumps v3 **271** → v4 **0**.
  v5 bake key-time changes = 0 (build-final NOTES), so v4 head data carries over;
  reviewer confirms from the bake log, no new Blender dump needed unless the
  log disagrees.
- U6: kit factors `unit6-ravi-v2/flicker/kitfix/factors-v3-kit.json`, v3b
  size_jumps at 8% = **0**. Same carry-over argument for v4.

## Mask-boundary spots (absolute step, limit 2/255; from build-final NOTES)
- A1 f345 line y+1: ~**2.2/255** (fraction 0.218 × peak α 0.0536)
- A2 f744 line y−3: ~**1.8/255** (0.194 × 0.0506)
- B  f1706 line x−2: ~**1.9/255** (0.173 × 0.0606)
Rendered isolated-line check was inconclusive (sub-pixel sampling); the encode
4× crops are the deciding evidence. A1 sits just over the limit on paper —
a visible step there is a FLAG for Hadi with the crop, not an automatic fail,
unless it reads at phone size (then FAIL).

## Proof frames to compare against (origin-grid/prep/proofs/)
u5-A1-f0486, u5-A2-f0717, u5-B-f1680, u5-C-f2927 (pre-shrink; v5 is 85%),
u6-D2-f0547 — each has -400 (phone), -pair, -lineend-3x variants.
Final-bake proofs: origin-grid/build-final/proofs-u5/, u5-C-85-400.png.
