# U5-grid (build worker, Dec 24 2026), status at 17:31 EST

The g3 run is queued behind the U3 render (render-v6, f1251–4084, which started 17:22 EST at a measured ~8 frames/min).
When the slot frees, `watch_post.sh` runs `post_audit.sh`: motion_audit plus a camera dump in one slot hold, then check_camera.py and check_final_camera.py.
The flock wait expires at 18:22:38 EST. If it does, g3.times gets RC=75 and post.times says SKIPPED.

## Edits to origin-grid/grammar/g3_build_u5v7.py
Every edit is marked "U5-grid". The /tmp backup was lost in the 17:22 EST VM restart.
- G5 block after the A12 check: keys camera f2973–3235 from stability/camera-lookback-v7fixed.json and asserts ≤1e-5 u and ≤0.001°. Run 1 printed `G5 CAMERA OK`: keys_removed 1071, worst 6.4e-7 u, 0°.
- Both bake_objects calls now pass rect_cache=True.
- B040 SHA can come from the env (B040_SHA). The run uses B040_PNG=unit5-ravi-v2/photos/B040-exposure-v5.png, a copy of unit4 render-v5, SHA ca8f69be…
- Landed-rod direction is now measured from the matrix_world Z column in float64, with the same 0.01° limit. Before, it subtracted float32 endpoints 3.3 mm apart, which gave a false 0.0288° error.
- G3_STOP_BEFORE_BAKE env stops before the bakes (probe mode).
