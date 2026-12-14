# ATOM-B042-2 — B042 camera key (fixed settled-flower pose, no move)
- What: add ONE camera key to B042's picture node in system/scenes/section-zero/b040-045.json (muse/sz-next); camera holds still for the whole beat — no move, no second key.
- Source: plans/context/B042.md:18 "picture settled flower fixed camera" (checked, CTX-CODE-B042): image38(7.28) pair.py:2 via cam=s.camera(1) flower.py:10, constant t=1.
- Pose (scene.py:14-19): yaw 0.86, dist 29.44975, pitch 5°, focal f≈4047.93, look ≈(-2.92, 2.82, 1.71).
- Prereq met: SKEL-B042 landed (row 3126 done; B042 compartment in b040-045.json).
- Exact change (beat-local only, JSONC form): in the B042 compartment's picture node camera track add key {at: ["@B042", 0], pose: {yaw: 0.86, dist: 29.44975, pitch_deg: 5, focal: 4047.93, look: [-2.92, 2.82, 1.71]}, hold: true, why: "fixed settled-flower camera, constant t=1 — src plans/context/B042.md:18 (flower/pair.py L2; flower/flower.py L10; flower/scene/scene.py L14-19)", src: "plans/context/B042.md:18"}.
- Adapt field names to the compartment's existing camera-track schema on staging; values and beat-local anchor unchanged. No absolute film second anywhere; never edit b036-040.json; nothing in the player.
- If an identical fixed B042 camera key already exists on staging, make no duplicate — record it and close as already-present.
- Verify: tools/validate_compartments.py + tools/validate_scene.py 0 errors; one 390 px still at B042 beat-local 0 (system/capture/review.py --time <beat-local anchor> --scale), path in report; identity render (2 renders, framemd5 equal).
- EXEC row: ATOM-B042-2-X (32077), then VERIFY ATOM-B042-2-V (390 px still + validator 0 errors).
