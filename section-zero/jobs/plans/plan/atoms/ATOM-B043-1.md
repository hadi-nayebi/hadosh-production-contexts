# ATOM-B043-1 — B043 camera: fixed, no move (strip fades/highlights only)
- What: B043 carries NO camera move; motion = "[ size, history, speed ]" strip fades/highlights only.
- Source: plans/context/B043.md:146 (camera-fixed line :138) hadi-direction camera fixed (checked,
  CTX-H-B041-045) — src AGENTS.md CAMERA FIXED (Hadi 2026-12-11 10:14);
  corroborated B043.md PICTURE: camera STATIC, endframe() no warp/camera()
  (workshop/ending.py L115-135); visual[0] static camera, full 13-ray flower.
- Transcript src: plans/context/units/unit-04/TRANSCRIPT_LOCKED.md:16 (cutter/size/history/speed line).
- Exact JSON change (EXEC, muse/sz-next via stage_writer.py only):
  system/scenes/section-zero/b040-045.json, B043 compartment picture node:
  camera track = one static pose key anchored beat-local ["@B043", 0],
  pose = the pose inherited at B043 entry (no interpolation inside B043);
  delete/never add any camera-move key whose span intersects B043.
  `why`/`src` on the key cites plans/context/B043.md:146 (camera-fixed line :138) + transcript above.
  If an identical cited static key already exists, EXEC records no-op evidence
  (key + hash) instead of adding a duplicate. No absolute film second anywhere;
  cross-beat anchors only as ["@Bxxx", offset]. Never edit b036-040.json.
- Verify (VERIFY-ATOM): tools/validate_compartments.py + validate_scene.py
  0 errors; grep of the B043 compartment shows no absolute film second and no
  camera-move key; 390 px still at B043 mid-beat (review.py --scale) attached;
  identity render (2 renders, framemd5 equal) if picture bytes changed.
