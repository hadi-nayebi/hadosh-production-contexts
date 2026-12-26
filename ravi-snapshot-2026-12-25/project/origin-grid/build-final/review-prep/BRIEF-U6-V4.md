# Review brief — Unit 6 v4 (grid build)

Film: `unit6-ravi-v2/deliver/Unit-06-Ravi-v4.mp4` — **2346 frames exactly**,
1280×720, 30 fps (length must not move: music ending has zero margin).
Reference: v2 encode. Numbers: `REFERENCE-NUMBERS.md`.
Run first: `python3 review_check.py 6` (one decode pass, ffmpeg -threads 1;
writes `out-u6/`). Then judge pictures. PASS / FAIL / FLAG + evidence.
Do not render, do not touch scenes. One ffmpeg at a time beside any render.

## Hard checks (script)
1. Format exactly 2346 / 1280×720 / 30 fps. Any other frame count = FAIL.
2. Audio identical to v2 encode (decoded PCM hash), `u6-v2-mix.wav`
   unchanged (sha `9cd47832…`); loudness −14.76 ±0.3 LUFS, TP ≤ −1.
3. f1 and f2346 unchanged vs v2 (encode noise only) — grid must not touch
   the 5→6 join frame or the house-map end frame (Unit 7 starts from it;
   house local-map grid is deferred to Unit 7, so NO grid at the end).
4. Join 5→6: v4 f1 vs U5 last frame, mean ≈0.283 / luma ≈0.026
   (recheck vs U5 v5 f3095 when both landed).

## Picture checks (phone 400px first, then full frame)
5. D2 f547 "dimensions": new grid behind the three axes, reads at 400px,
   drums/labels on top, pulse peak on "dimensions", line ends dissolve
   (no hard end, no oval boundary). Compare
   `origin-grid/prep/proofs/u6-D2-f0547-400.png` + crop4x-f0547.
6. Grid/axes exit together (~f505–590): phone-f0590 and phone-f0620 —
   grid never outlives the axes, axes fade extended to match, no pop.
   No pulse inside the "axes?" question pause.
7. Common origin: glow only, NO grid (shared/global origin; check the
   "common origin" moment frame from CHANGES.md — if a grid appears there,
   FAIL). House-map end: no grid (check 3).
8. Arrowheads: no flicker anywhere. Scene-side proof v3b size_jumps = 0
   (kitfix factors; v4 bake adds grid objects only — confirm key-time
   changes 0 in bake log). Spot-check houseboat/cutter ~f380–470 equal and
   steady (~27px), transport heads f1310 full size but separate.
9. Labels: group labels grow from dot, land on words, inside safe margin;
   drum words ≥16px. Cream drum words on dark space = FLAG for Hadi
   (accept cream vs bright axis tints), never a fail.

## Flags to carry to Hadi (not fails)
- Item 17 fallback C (Unit 6 ~1:00–1:01, "it still points the same way":
  both steps flare, readable at 400px — accept C vs restage).
- Cream drum words vs bright axis tints.
- Minor: f1830 gold flare blown flat ~10 frames (phone-f1830),
  f2190 end-on head bulbs (phone-f2190), glow plateau, camera swing.
  Judge in motion on the joined film; stills only confirm nothing new broke.
