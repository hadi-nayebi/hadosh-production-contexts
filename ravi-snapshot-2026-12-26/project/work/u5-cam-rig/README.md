# U5-CAM-RIG — evidence (Dec 26, 2026)

Fit: from PROJ `python3 unit5-build/fit_cam_rig_u5.py` (log `fit.log` beside
this file). Check: from PROJ `python3 work/u5-cam-rig/check_cam_rig_u5.py`
(log `check.log`). Dry run: from PROJ `python3 kit/dryrun_build.py unit5-build/spec`
(log `dryrun.log`): L6_camera ok; the remaining L6c_grid ERROR is the grid
layer (owner KIT-MULTI-HUB-ZFIX), not the camera.

## Method
Kit dolly rig (Unit 2 pattern): one eased dolly controller, Bezier camera
rail concatenated from legs through the measured held framings in
`spec/camera.json` reference_path, aim rail through a remap driver curve,
TRACK_TO with world-Z up (FINDINGS F11). Aim targets measured from the v7
evaluated dump camera ray against the Hub | local → Hub | distant line:
t = 0 in close holds, t = 0.4907 in wide holds (fit.log), so the aim rail
traverses O → mid → close → mid → O on that line. Moves ease (zero dolly
slope at held framings); held framings are exact (check.log
boundary_pos_err 1.8887794385127585e-07).

## F11 changes
- Long holds GEN 1421–1683, 1798–2048, 2157–3116: slow push-in toward the
  aim target at 0.4%/s of camera–aim distance, capped 4% (fit.log push
  0.0349 / 0.0333 / 0.0400; check.log camera move 0.05303428795954213 /
  0.006097714272779266 / 0.06072609665131902 units). The following move leg
  blends the push offset out quadratically; the next held framing is exact.
- Look-back: aim reaches Hub | local by GEN 3195 and stays; O projects to
  (639.9999999999989, 360.00000000000034) with travel
  1.5248028581188994e-11 px over GEN 3195–3375 (check.log), against the
  887 px travel measured in v7 (FINDINGS F11).
- Aim t stays within [0.0, 0.4906589700273768] (check.log): no overshoot
  past the wide aim, none behind O. Dolly monotonic (dolly_min_step 0.0).

## Known-bads (check.log, plants on copies)
Aim never returning to O fails "O travels 1415.5 px on look-back landing";
a flattened drift segment fails "long hold 1421-1683 frozen"; the old TODO
rig string fails "camera.rig missing or not an object".

## Limits
- Move timing is eased between held framings, not the reference move timing;
  the path and every held framing match reference_path, mid-move timing is
  the rig's ease (the brief's "eased moves between held framings").
- Camera roll is now world-Z-up Track To everywhere, replacing the rotated
  v7 roll (SPEC-EXTRACT-README limit 7); framing centres match the measured
  aim targets, roll is the F11 fix.
- No Blender session run: the rig is judged by the kit mirror
  (spec_eval.camera_rig_matrix) and the builder dry run; the GEN build's
  own verify asserts the built matrix against the same mirror.
- Push rate/cap (0.4%/s, 4%) is a judgment within F11's "slow drift/push";
  Hadi sees it in the chunk drafts.
