# Review brief — grid-timing rollout (Dec 24, 2026)

Root: `~/workspace/projects/section-zero-blender/`. Review worker: change NOTHING in scenes or delivered files.
No Blender. ffmpeg `-threads 1`, one decode at a time (a render may be running beside you).
Write everything into `origin-grid/timing/rollout/review/` (create `review/START` first thing — it is the
block's start evidence), final verdicts in `origin-grid/timing/rollout/review/REVIEW.md`.

Tools: `origin-grid/build-final/review-prep/review_check.py` (copy it into review/ and edit the copy's CFG:
film path, events frames, `nxt`/`prev` join films; do not edit the original). Reference numbers:
`origin-grid/build-final/review-prep/REFERENCE-NUMBERS.md`. Previous reviews for comparison:
`unit5-ravi-v2/review-v5b/REVIEW.md`, `unit6-ravi-v2/review-v4b/REVIEW.md`, `unit4-ravi-v2/review-v4/REVIEW.md`.
Timing rule and per-event numbers: `origin-grid/timing/TIMING-TABLE.md`; proof review `origin-grid/timing/REVIEW.md`.

Timing rule under test (Hadi approved): grid full (built) when the naming word starts, held at full ≥60 frames
through the sentence end + 20 frames, then the unchanged 42-frame thin-and-retract exit; lines dissolve inside
the frame (no lit pixel > 3/255 in the outer 4 px caused by the grid).

## Films
| Unit | New film | Reference (previous delivered) | Frames | What changed |
|---|---|---|---|---|
| 5 | unit5-ravi-v2/deliver/Unit-05-Ravi-v6.mp4 | Unit-05-Ravi-v5b.mp4 | 3095 | B 1634/1674/1804 (k 0.425 unchanged, exit starts 1762); C 2875/2913/3001 (k 0.65 ≈24% smaller, exit starts 2959, hold 1.8 s geometry cap) |
| 6 | unit6-ravi-v2/deliver/Unit-06-Ravi-v5.mp4 | Unit-06-Ravi-v4b.mp4 | 2346 | D2 515/555/653, pulse on "dimensions" f555, exit starts 611; 49 axis alphas hold then fade with the grid to 0 at 653 |
| 4 | unit4-ravi-v2/deliver/Unit-04-Ravi-v4b.mp4 | Unit-04-Ravi-v4.mp4 | 1962 | edge ramp: lines approaching the frame edge fade to 0 at 12 px (full at 132 px); timing unchanged |

## Hard checks per film (PASS / FAIL / FLAG with numbers)
1. Format: exact frame count, 1280×720, 30 fps.
2. Audio: decoded PCM hash identical to the reference film's audio; loudness within ±0.3 LU of the reference
   (U5 ≈ −14.8, U6 ≈ −14.76 LUFS), TP ≤ −1.
3. Outside the changed window, frames match the reference (encode noise only, mean abs diff ≤ 2.5).
   U5 windows: 1630–1810, 2870–3005 (sample at least 1, 500, 1000, 1500, 2000, 2500, 2860, 3050, 3095).
   U6 window: 500–660 (sample 1, 300, 480, 700, 1000, 1500, 2000, 2346; f2346 must be identical in content to v4b:
   Unit 7 starts from it). U4: grid frames 77–1802 change only near edges; sample outside (1, 50, 1850, 1962).
4. Edges: no grid-lit pixel > 3/255 above the reference/no-grid level in the outer 4 px on every 2nd frame of
   each event window (U5 B 1634–1804, C 2875–3001; U6 D2 515–653; U4 every 10th frame 77–1802).
5. No pops: per-frame lit-pixel count / mean luma over each event window — no single-frame step > 5% that is
   not explained by the designed build/pulse/exit; check the exit end frame (1804, 3001, 653) fades to nothing.
6. Timing: grid at full at the word frame (U5 1674 "local", 2913; U6 555 "dimensions"), still at full at the
   hold end (U5 ~1760, ~2958; U6 ~610), gone by leave. Use luma/lit-pixel curves over the window, plot one PNG
   per event (grid strength vs frame with the word frames marked).
7. Joins: U4 v4b last frame vs U5 v6 f1; U5 v6 last vs U6 v5 f1 (5→6 head ease must still read: arrowheads
   same width across the cut); compare means to the previous joins in the prior reviews.
8. Phone strip at 400 px per film (key frames of each event + joins) for Ravi to send Hadi:
   `review/Unit-0N-<ver>-phone-strip.png`.

## Known flags to restate (not fails unless worse)
- U5 C: pulse ring edge-on at "local"/"origin" does not read at 400 px (held grid reads by ~f2960); C grid ≈24% smaller.
- U5 B: grid at 42.5% of approved proof size (size unchanged by this rollout).
- U4 v4b: total grid light ≈71–74% of v4 at peak frames (whole grid reads ~¼ dimmer, not only the edges) — measure it.
- U6 v4b flags still stand (step-arrow flare ~1:00, cream drum words, steep axis-fade tail — re-check: the axis
  fade is now reshaped with the grid exit 611–653; say whether the old steep last step at 585–586 is gone).

Report: per film verdict, the numbers, PNG paths. Fix nothing; if something FAILS, say exactly what and where.
