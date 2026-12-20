# motion_check R4 — fixes to review MOTION-CHECKER-CALIB-R3 (FAIL 74)

Maker: Ravi machinery worker (not R1/R2/R3 reviewer), 2026-12-20 17:41–18:00 EST. Base: muse/sz-jobs b133d4a6d786 (backup scratch/motion/motion_check.r3-backup.py, sha 55d7f300…).

## Changes
1. **Major 1, pixel double (D-pixels).** A region now fires only if BOTH hold (each alone rejects the s1c photo):
   - quiet backdrop: std of every pixel outside the region ≤ 5.5 (live void 1.1–3.9; s1c faded room photo 7.4);
   - two-print outline: a straight-edged polygon (≤ 12 vertices, polygon area within 7 % of the outline, eps 1.5/2/3 % of perimeter) that one chord between two reflex corners cuts into two convex pieces (solidity ≥ 0.85, each ≥ 12 % of the area). The s1c lit-window patch has 16 vertices / 10.6 % fit and fails.
2. **m1, highlight overlay.** DOM probe now records `soft` (share of partly transparent pixels among visible pixels) and `blend` (mix-blend-mode up the tree). An overlay with soft ≥ 0.5 or an additive/lighten blend (screen, lighten, plus-lighter, color-dodge, overlay, soft-light, hard-light) is lighting, not a second picture. Unknown softness = picture (fail closed). Asset-file fallback measures softness when the probe has none. Real Chromium check: radial glow PNG a=0.6 → soft 0.999 (exempt); opaque print → soft 0 (counted); screen-blend node → exempt.
3. **m3, real-frame fixtures in --selftest.** `--build-fixtures` copies byte-exact real frames + DOM into `review_line/motion_fixtures/` with a sha256 MANIFEST (frames ~60 MB, local only, not in git; MANIFEST.json landed). `--selftest` replays them (missing/changed fixture = FAIL); `--selftest --synthetic-only` skips them.
4. J/R/Z unchanged (no line of the motion core edited).

## Re-proofs (all on existing frames, no new capture)
- `--selftest`: 13/13 synthetic ok (new: highlight PASS, highlight_unknown D 40–109) + 5/5 real fixtures ok → SELFTEST PASS (87 s).
  - live_double 9810–9880: D 9824–9864 required → got D 9824–9864; no D outside.
  - s1c_photo 10310–10365 (U5 owner run 17:18, 344.10 s): no D.
  - u1_control 30–180 (live U1 1.0–6.0 s): no J/Z/R/S/D.
  - u4_crt_seq 9690–9812 (U4 tree2 gate run, b048-crt sequence): no S, no D.
  - u5_atlas: 220 tiles of u05-cluster-s1 × 3 sizes on computer/void.png: 0 pixel-double hits.
- Planted regression: the R3 pixel rule swapped back in → fixture s1c_photo WRONG (D 10323–10355), fixture_selftest False. The fixtures catch the R3 major.
- Live B048–B050 calibration (826 frames, calibration subjects): J7 Z3 R4 S4 D1 — identical counts to R3; D span 327.467–328.800 s (R3 328.867; the last two frames' outline merged with the crossfade).
- s1c full run (619 frames, subject u5-cluster): D gone; J 327.867, J 328.200 remain (unchanged, owner's).
- False-positive scan, new pixel rule, every cached real frame set (~4,900 frames): U4 tree2 G9 693, U1 control 151, u4-one motion-s1 937, motion-u4 403, u5 motion-s1 559, s1b 559, s1c 619, U3 w1–w5 467, U1/U2 A/B audits 75, twice audit 44 → 0 hits. Live B048–B050: one run 9824–9864 (true two-image) + 1 isolated frame.

## Caveats
- A feathered print with mostly soft alpha (≥ 50 % partly transparent) would be treated as a light; real prints in this film are opaque-edged.
- Cached DOM records from before this probe have no `soft`: overlays there count as pictures (fail closed) until the frames are re-probed by the next gate run (the G9 cache key includes the checker hash, so it re-probes).
- R3 m2 (U4 J 323.97/324.47/325.40 s layer-vs-layer adjudication) is a build-review question, not a checker change; not touched here.
