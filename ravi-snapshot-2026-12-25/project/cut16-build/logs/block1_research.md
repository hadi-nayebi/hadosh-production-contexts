# Block 1 research (checkpoint) — 03:15 EST
- Score envelopes: logs/score_envelopes.json. Unit 1 score 43.0 s fades from ~41.0 s (−53 → −81 dB by 43.0); Unit 1 picture 45.2 s → 2.2 s with no music, then Unit 2 score (−44 body). Drop ≈ 41–45.2 s. Fade is BAKED INTO the source score (not our gain).
- Unit 2 bed in Cut 15 uses score 0–91.6 s of 92.733 (1.133 s = 34 frames spare, because Unit 2 got 34 frames shorter).
- Units 3–6 beds = full scores (exact lengths). Mix music gain ~0.997 (Blender mixdown), not sample-exact vs score (resid ≈ −35 dB rel.) — Cut 13 build.
- Joins: 2→3 ok (cut mid-score, 10 ms fade). 3→4 ok. 4→5: Unit 5 first 0.1 s quiet (tiny). 5→6: Unit 5 authored fade-out last ~1.5 s + Unit 6 near-silent head 2.4 s (≤ −57 dB) → ~3–4 s dip under continuous narration (same class, Cut 13 authored).
- Hard constraint: sum of all scores = 518.0 s; film = 519.07 s → at least 1.07 s must have no music somewhere unless music repeats (forbidden).

## Unit 2→3 tone step (Hadi B) — cause found 08:10 UTC
- Unit 2 FINAL (and v1) is uniformly ~1.17/255 darker than its own source segments: s10.mp4 vs Cut 14 Unit 2 = −0.02; Unit-02-FINAL vs s10 = −1.15.
- Cause: assemble_final.py decodes segments to rgb24 and re-encodes rgb24→yuv420p (an extra yuv→rgb→yuv round trip). Not a lighting key.
- Fix: assemble Unit 2 in the yuv420p domain (raw yuv420p pipe, no rgb conversion) → tone returns to source; seam should drop to ≈Cut 14 level.

## Re-encoded join frames
- Cut 14 film has a keyframe exactly at Unit 3 first frame (C14 frame 4201) → Units 3–6 stream-copy losslessly from there.
- Cut 14 film's Unit 1 tail GOP (from 1321) spans into Unit 2; but Direction-01-FINAL.mp4 (Cut 14 Movies, Unit 1 FINAL deliverable) starts/ends on unit bounds → stream-copy all of Unit 1 from it (one encode generation, zero re-encoded frames).
- Plan: TS (annexb) concat: Unit1 file + new Unit 2 encode + Cut 14 film from 4201; remux with new AAC track.

## Self-contained Unit 2 scene (Hadi A)
- Picture-02-FINAL.blend has no libraries, no images, fonts already packed. It is self-contained for PICTURE. Cut 14's 33.5 MB Unit 2 scene = Direction-02-R4.blend = picture + packed sound strips (opening/mix.py production timeline). So the fix = production blend Direction-02-FINAL.blend: picture FINAL + packed music + voice strips at FINAL frames.
