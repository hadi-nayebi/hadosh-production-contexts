# B6 / B9 / B10 (Unit 6 world space), code only, Dec 24 2026 ~15:40-15:44 EST
Scene patches on Direction-06-Ravi-v5.blend (build.py is not in the v5 chain, see J65-NOTES). v4b never touched.
Run (inside the render-slot flock, -t 2):
  B_SAVE=<v5-B.blend> blender -b Direction-06-Ravi-v5.blend -t 2 --python v5-prep/atomic/run_b6_b9_b10.py
Order vs other Unit 6 jobs: after B4/B5 (J65 patches) is fine; B9/B10 DEFER anything anchored to a vessel
(Role houseboat/cutter, Voyage, Voyage pointer) until B8 makes the vessels world objects - rerun B9+B10 after B8
to convert those (already-converted objects are world, so a rerun only picks up the deferred ones... NOTE: a rerun
re-converts converted labels too; they are already world so the result is identical within asserts).
Method for labels/line ends: per visible span, fixed world offset from a world anchor while the camera moves;
authored motion (grow arc, bounces, slides) carried only on frames where the camera is still; same pixel/size at
the span ref frame (env B_REF_<alnum name>=<frame> overrides). Rotation untouched (labels face camera).
Mock: camera still f1-40, orbit 30 deg f41-120: label/leader offset from pin constant to 1e-16 while moving,
grow arc kept, Role label deferred, heads off by up to 34 deg fixed to 0, leader width 1.358 px = old at ref.
Not run in Blender yet: object names, FONT rotation modes and windows come from the real scene at run time.
