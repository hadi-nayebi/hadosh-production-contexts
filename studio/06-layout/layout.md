# Quadrillion: layout (06-layout), the one continuous camera

## Progress log (newest last; read this first after a cut)
- 2027-01-01 09:05 Read PLAN.md, script v8 + v8 word timings (film = WAV + 1.600 s), review-camera-v7 (14/100: the brief),
  keyframes.md R4 + keys4.py + path3.py, review-keyframes-v4 (24/100; camera points: KF01 keyed at 0.0 as an axial
  pull-back, rooms from 4-5 m on 35-40 mm, the 2017 page lifted into the lamp light at 89.4-90.7 s, pitch capped),
  the gate (review-gate-checks.md), anim_camera_stop.py / anim_local_jump.py, the asset docs (characters.md,
  environment.md; cloud_v2 at CC (-3150, 900), characters CH_<name> with <name>_rig). Load 0.1 (asset team idle).
- 09:10 Render test (Workbench, 960x540, the whole greybox city of 13,644 lots from dlayout + cloud_v2 linked): 8-sample
  AA 8-15 s a frame (too slow for 4,362 frames); FXAA + shadows + cavity 2.0-2.2 s; bare 0.6 s. Chosen: FXAA + shadows +
  cavity, depth-haze and the sky added in a numpy post pass from a log-depth PNG written by the compositor (File Output
  node). Object colours (Workbench color_type OBJECT) tint linked assets without touching them.
- 09:20 Scripts: lw_common (paths, clock), lw_world (greybox world in geo.py's frame from dlayout), lw_points (surface
  points by area, bake/points.npz), lw_keys (38 camera keys with subject / framing / why / blocking), lw_path (path
  solver + measures). Path solver: C1 cubic in space (centripetal tangents), image-travel timing with a quadratic
  speed per leg (speed continuous through every key, peak near the leg mean; PCHIP had let peaks reach 3x), heading /
  pitch / lens as monotone C1 curves in time (PCHIP), image travel measured with the angles the camera really has.
- 09:40 Path passes (first measure: p95 of all in-frame points, no occlusion) after re-staging: K8 moved onto the
  line cloud - her block (the push from the whole cloud to the city is axial, not a lateral sweep past the station's
  steam at 190 m, which the measure caught at 2,500 px/s), rooms re-staged on a shared balcony (L-D3), the office as
  one loop through two windows (in at the east window, out at the west; the v4 keys zig-zagged and nearly stopped).
- 09:50 Measure made honest: the in-frame points are z-buffered into a 64 x 36 grid (the nearest point per cell is
  the visible surface), so inside a room the walls drive the speed, not the city seen through them. Re-solving.
