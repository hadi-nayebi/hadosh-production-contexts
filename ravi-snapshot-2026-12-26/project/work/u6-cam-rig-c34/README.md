# U6-CAM-RIG-C34 evidence

Rig extended to GEN 2323 in `unit6-build/spec/camera.json` (merged rig keys
only; intended difference declared GEN 1 to 2323 in
`spec/intended-differences.json`; TODO row removed). Fit
`unit6-build/fit_cam_rig_u6.py`, check `unit6-build/check_cam_rig_u6.py`,
compare scope extended in `unit6-build/compare_u6.py`.

MF9 intended path, one rule whole film: orbit reference pos/aim about the
mean tip by theta(f) = -25deg * clamp((50 - ang_ref(f)) / 50, 0, 1).
C1+C2 theta is -25 exactly and the reviewed leg/dolly keys are preserved
rescaled by arc fraction (matrices verbatim, diff in fit log). Theta decays
to 0 at GEN 1391 as the reference swing itself passes 50deg off axis, so
C3+C4 keep the reference composition. Intended angle min 25.0 deg
(check log), theta_last_nonzero_gen 1391.

Rig shape: Bezier rails, rail_points 479, dolly_keys 158,
aim_remap_keys 52, sparse Track-To. Proof (check log): PASS,
worst_projected_err_px 0.0416 at worst_frame 780, subject_points 139,
hold drift at float noise, plants PASS (on-axis, dolly creep,
frozen-after-1319, sparse gap, TODO rig).

Known limit, named: spec_eval-domain worst 2.6002 px at frame 1406
(check log) because kit/spec_eval evaluates the aim remap on the unit
domain, widening the exact-match window vs the percent domain Blender
sees. Blender-domain proof above is the rig proof. Owner
KIT-REMAP-EVAL-DOMAIN (already scheduled); GEN build verify in C3 will
need it. No other limit claimed.

Compare: mf9 scope [1, 2323], rig-vs-intended worst 9.427e-05,
selftest PASS (compare log). Dry runs PASS for ranges 1320-1835 and
1836-2323 (dryrun logs, L6_camera and L6b_rigs ok).

Commands, from PROJ `python3 unit6-build/fit_cam_rig_u6.py --merge`,
from PROJ `python3 unit6-build/check_cam_rig_u6.py`,
from PROJ `python3 unit6-build/compare_u6.py --selftest`,
from PROJ `python3 kit/dryrun_build.py unit6-build/spec --range 1320-1835`,
from PROJ `python3 kit/dryrun_build.py unit6-build/spec --range 1836-2323`.
Logs in `unit6-build/proof/logs/u6-cam-rig-c34-*.log` and beside this file.
Before copies: camera-before.json, intended-before.json, TODO-before.tsv
beside this file.
