# REV-U4-RIG-FILLS — verdict: right way (no must-fix)

Reviewed U4-RIG-FILLS: unit4-build/fit_cam_rig_u4.py, check_cam_rig_u4.py, hub_u4.py, boats_map_u4.py, spec-camera-fill.json, spec-hub-fill.json, spec-boats-map-fill.json, proof/boats-map-proof.json, builder logs work/u4-rig-fills/.

## Re-runs (each log holds only its command's output)
- from PROJ `render-slot/cpulock --job REV-U4-RIG-FILLS -- nice -n 15 python3 unit4-build/check_cam_rig_u4.py` -> work/rev-u4-rig-fills/check-cam.log: PASS, identical to the builder log (worst 0.0015 px at f1959, C1 worst 0.0001 at f96, hold drift 0.0, 8 known-bads above tolerance), rc=0.
- from PROJ `python3 work/rev-u4-rig-fills/indep.py` -> indep.log: moves re-derived independently from the dump camera matrix (motion starts f1, one break at 1842, last moving pair ends 1961 -> moves 1-97 and 1842-1962, equal to the fill); max |fwd.z| 0.897 (never near straight down), keyed camera roll max |x-axis z| 4.5e-08; rig 217 knots, rail_resolution 16, TRACK_TO, TRACK_NEGATIVE_Z, UP_Y.
- from PROJ `python3 work/rev-u4-rig-fills/consumer_probe.py` -> consumer-probe.log: real consumer kit/arrow_layer.plan_arrows accepts the fill's 13 rows; unseen plants (case variant Canoe, angle as string, length NaN/0/negative) all refused by validate() and plan_arrows; census of Map pin objects in dump v3: 13, outside the claimed 13 boats: 0.
- from PROJ `python3 work/rev-u4-rig-fills/plant_up.py` -> plant.log: own camera plants: dropping knot 50 is caught (0.0604 px > 0.05); up=UP_X is NOT caught by the check model (archived, see below).

## Method judgments
- Per-frame-knot rail: right way for this job. The rail passes exactly through the accepted dump pose at every move frame with C1 Catmull-Rom handles; the animator still keys one dolly property, holds are flat (zero drift by construction and by measure). It is a baked match of an approved move (matchmove practice), not a hand model; the U3 least-squares fit measurably left 0.7-7 mm shape error on move 2's sharp start, so exact knots are the objectively better fit. Cost: 217 knots x 16 = ~3.5k evaluated points, trivial for Blender.
- TRACK_TO (-Z track, Y up, use_target_z False) vs Damped Track: right way. Blender 4.3 manual: Track To keeps the up axis aligned to world Z (the standard camera aim setup); Damped Track has no up control and rolls on a yawed tilt (known-bad shows 170 px). Flip/roll risk: Track To is degenerate only when the view is parallel to world Z; here |fwd.z| <= 0.897 (~26 deg from vertical at worst), so no flip. The keyed camera never rolls, so Track To reproduces it.
- Named limit (not archived; covered downstream): the plain-Python proof uses kit/spec_eval's Follow Path arc-length table. Blender's bevel list also drops near-duplicate evaluated points (< 1e-5 per axis), which happens at the camera's slow ease ends; the effect is sub-micron on a nearly straight stretch. The real proof is the post-build Blender-evaluated compare against dump v3, which travels with the C1 draft.
- Boats_map: Unit 3 GEN values will be used at the 3->4 join per coordinator decision; v3 values here are reference only, not a must-fix.
- Hub [0.1, -0.58, 0.1442] = tray floor 0.083 + rest head radius 0.0612, equals the U3 hub (builder hub.log, accepted).

## Archive (all dropped, rows in OPS review-archive.jsonl)
1. check model ignores rig up/track: live fill is UP_Y/TRACK_NEGATIVE_Z, kit/rigs writes those; real-Blender compare catches a roll.
2. METHOD prose says resolution_u 64, value field is 16 (what kit/rigs reads).
3. plan_arrows accepts angle+360 (same direction; validate() refuses).

Note: OPS archive_report --check exits 1 on two pre-existing rows (427 dead target SKILLS-UNJUDGED-LINES-1339; 436 REV-U4-GEN-INPUTS-2 disposition), not from this review.
