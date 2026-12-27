# U6-CAM-RIG evidence

Rig merged into `unit6-build/spec/camera.json` rig keys only after
REV-U6-SPEC-FILL closed (pending fill removed after merge);
intended-difference entry merged into spec/intended-differences.json. Fit script
`unit6-build/fit_cam_rig_u6.py`, check `unit6-build/check_cam_rig_u6.py`.
Later chunks TODO owner U6-CAM-RIG-C34 (named in the fill).

MF9 intended difference: rigid pitch orbit about the mean tip, angle off
mean axis 0.0001 to 25.0 deg, tip at frame centre and camera-tip distance
preserved, hub above the top edge at hub_px_after [640.0, -118.7].
Fleet head angles after: min 13.71 max 36.07 deg (mean axis is the MF9
axis; fleet cones fan around it).

Framing options (drawn subject origins, log beside this file): reference
min_margin_px 39.2 out 0 total 119243; recommended pitch orbit
min_margin_px 58.5 out 0; pitch the other way out 11461; side orbits
out 5961 and out 6537. Recommended built.

Proof: worst_projected_err_px 0.0416, hold_camera_drift_world 0.0,
angle_after_deg 25.0, PASS, plants PASS. Dry run on merged spec: from PROJ
`python3 kit/dryrun_build.py unit6-build/spec --range 1-702`
PASS, L6_camera ok, L6b_rigs ok.

Commands, from PROJ `python3 unit6-build/fit_cam_rig_u6.py` and from PROJ
`python3 unit6-build/check_cam_rig_u6.py`; logs in
unit6-build/proof/logs/u6-cam-rig-fit.log,
unit6-build/proof/logs/u6-cam-rig-check.log,
unit6-build/proof/logs/u6-cam-rig-dryrun.log.
