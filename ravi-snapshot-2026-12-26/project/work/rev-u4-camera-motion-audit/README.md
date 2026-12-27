# REV-U4-CAMERA-MOTION-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence beside this file:
kb.log, run.log, spot.log (census + reviewer plants).

## Critical list covered

- Known-bad and live re-runs from a scratch copy diff-empty
  (kb.log, run.log; segments.csv byte-identical): one-frame jump
  FAIL-JUMP, roll wobble FAIL-ROLL-WOBBLE, reversal FAIL-REVERSAL,
  NaN NONFINITE, smooth PASS-MOVE, hold PASS-HOLD, extra CAMERA
  judged, dolly/camera/viewfinder near-miss named; locked Unit 3
  reference chunks 6, segments 6 all PASS-HOLD, steps 4346,
  vel_max 0.0000.
- Census re-derived: keys 1516 = judged 1 + named unjudged 1515
  (near-miss 8 Viewfinder corner named, other 1507), difference 0;
  segments 4 judged 4; steps 1961 moving 213 still 1748,
  still_vel_max 0.000057, exact_zero 1745; channels 1016,
  camera channels 6 judged.
- Findings spot-derived independently (spot.log): vel_max 0.1152
  at f1916, end_vel 0.0565, roll -0.000003..0.000002 level whole
  unit; opening swing f2-96 dist 4.9695 settle_gap_f 47 before
  B037; hold f96-1843 through B037-B046; end rush f1843-1962
  dist 9.1150 rush_lead_f 4 before B048, still moving at unit end;
  accel_max 0.0032 jerk_max 0.00032 reversal_max 4.07; lens
  35.0000 sensor 36.0000 shift 0 clip constant, basis 1.0000,
  nonfinite 0. Decisions (1)-(4) verified in U4-GEN-INPUTS task
  text; its depends_on includes the audit.
- Unseen-spelling census (spot.log): word-cam/gimbal/steadicam/
  word-rig keys outside the near-miss set count_outside 0;
  lens/focal/sensor/shift/clip channels outside camera| prefix
  count_outside 0; CAMERA-type keys exactly 1, the camera_key.
  Reviewer plants the builder did not contain: one-frame forward
  rotation FAIL-ANG-JUMP (no builder plant covered that verdict);
  constant roll, jerk spike and synonym names below.

## Archive (3 rows, lesson folded into worker_research same hour)

1. judge() bounds roll range/step, never absolute roll: constant
   roll 30 and upside-down 180 plants PASS-HOLD; live roll level
   to 0.000003 and decision (4) states level, so no wrong data
   reaches GEN, but the GEN check inheriting these bounds must
   judge absolute roll beside range.
2. jerk_max printed per segment, never judged: alternating-speed
   plant jerk 0.038 PASS-MOVE under the accel bound; live
   jerk_max 0.00032 and the consumer carries the number.
3. Census judged counts CAMERA-type keys while only camera_key's
   path is measured, and synonym names Steadicam rig / Cam | Wide
   / Gimbal classify other unnamed; live CAMERA keys 1 and
   synonym count_outside 0, conclusions unchanged.

Named limits accepted on builder evidence (audit bounds vs live
maxima, still-threshold segment split with live still_vel_max
0.000057, start-pose continuity is the continuity audit's read,
framing out of scope).
