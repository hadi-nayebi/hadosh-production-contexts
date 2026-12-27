# Unit 4 camera-motion audit (Dec 26, 2026)

Read-only prep the first Unit 4 build consumes. Rules: only the
camera moves, world fixed; motion smooth, no jump at landing;
framing judged separately. Evidence: audit.py, known-bad.log,
run.log, rerun.log (diff-empty), segments.csv.

## Method

From the Unit 4 dump camera matrices per frame: maximal
still/moving segments (still = speed at or under the printed
threshold; live still steps are exact zero or under it), per
segment distance, speed, accel, jerk, forward-angle step, roll
(camera X axis vs world Z), direction reversals. Verdict bounds
printed beside live maxima in run.log. Lens constancy from the
camera channels. Holds against narration beats from the
voice-placement table. Known-bad plants (one-frame jump, roll
wobble, reversal, NaN, extra camera, synonym names) through
classify+judge together; locked Unit 3 GEN camera through the
same code path.

## Census

- Keys 1516 = judged 1 (the one CAMERA) + named unjudged 1515
  (near-miss 8 Viewfinder corner members named in run.log, other
  1507), difference 0.
- Segments 4, judged 4, named unjudged 0, difference 0.
- Channels 1016, camera channels 6 judged, named unjudged 1010.
- Steps 1961: moving 213, still 1748, still_vel_max 0.000057,
  exact_zero 1745.

## Findings

- Reference: locked Unit 3 camera static in every GEN chunk,
  segments 6 all PASS-HOLD, vel_max 0.0000, roll_range 0.0000.
- Unit 4 has exactly two moves and one long hold. Opening swing
  segment 1 f2-96, dist 4.9695, vel_max 0.0964, ang_step_max
  1.090, pitch -63.82 to -8.00, settles f96, settle_gap_f 47
  before beat B037; the swing runs under beat B036 only.
- Hold segment 2 f96-1843, steps 1747, vel_max 0.0001: camera
  still through beats B037 to B046, pose pos 0.1000 -6.7989
  2.2580 pitch -8.00 yaw -0.00.
- End rush segment 3 f1843-1962, dist 9.1150, vel_max 0.1152 at
  f1916, end_vel 0.0565 (still moving at unit end), yaw -0.00 to
  12.00, pitch constant -8.00. Rush starts rush_lead_f 4 before
  beat B048 (4 moving steps inside the pause after beat B047).
- Smooth throughout: accel_max 0.0032, jerk_max 0.00032,
  reversal_max 4.07, no FAIL-JUMP, FAIL-ANG-JUMP,
  FAIL-ROLL-WOBBLE or FAIL-REVERSAL anywhere; verdicts PASS-MOVE
  and PASS-HOLD only.
- Roll exactly level: roll_min -0.000, roll_max 0.000, whole
  unit. Basis min 1.0000 max 1.0000, nonfinite 0: no camera
  scale, no shear.
- Lens constant: camera|lens 35.0000, sensor_width 36.0000,
  shift_x 0.0000, shift_y 0.0000, clip_start 0.1000, clip_end
  1000.0000, nonfinite 0 on every channel. No silent zoom.

## Decisions for U4-GEN-INPUTS

1. GEN camera check re-proves: segments judged with the same
   bounds, zero FAIL-JUMP/FAIL-ANG-JUMP/FAIL-ROLL-WOBBLE/
   FAIL-REVERSAL/NONFINITE; any new camera move declares its
   segment and beat.
2. Opening swing and end rush are the only moves; the long hold
   pose is the unit's home framing, kept exact or re-declared.
3. Rush start declared: on beat B048 or deliberately in the
   pause before it (source starts 4 frames early); camera still
   moving at unit end, so the Unit 5 join declares the carried
   motion or eases to rest.
4. Roll stays level and lens stays at the contract value with
   shift zero; any roll or zoom is a declared per-scene choice,
   never silent.

## Named limits

- Bounds are audit bounds set against live maxima, not researched
  perceptual limits; they catch jumps and wobble, not taste.
- Segment split uses the printed still threshold; a slower drift
  under it would read as hold (live still_vel_max 0.000057,
  exact_zero 1745 of 1748 still steps).
- Start pose continuity against locked Unit 3 end pose is the
  continuity audit's read, not judged here. Framing/edge
  crossing already audited, out of scope.
