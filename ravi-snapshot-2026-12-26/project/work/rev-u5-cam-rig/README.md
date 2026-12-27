# REV-U5-CAM-RIG — right way (Dec 26, 2026)

Judged `unit5-build/spec/camera.json` against its `reference_path` and
FINDINGS F11, every GEN frame 1–3380, not the builder's log.
Probe: from PROJ `python3 work/rev-u5-cam-rig/probe_rev.py` (log `probe.log`
beside this file). Builder check rerun from PROJ
`python3 work/u5-cam-rig/check_cam_rig_u5.py` (log `check-rerun.log`,
byte-identical to builder `check.log`). Dry run rerun from PROJ
`python3 kit/dryrun_build.py unit5-build/spec` (log `dryrun.log`).

## Critical list covered
- Held framings exact: boundary position error max 1.89e-07 (frame 1798)
  over frame 1, every hold start, and 3380 vs reference_path; short holds
  42–317 / 380–759 / 1043–1129 camera move exactly 0.0.
- Long holds push in, then blend back exact: distance to aim shrinks
  monotonically 3.49% (1421–1683), 3.33% (1798–2048), 4.00% (2157–3116),
  max rate 0.42%/s; next framings 1798 / 2157 / 3380 err ≤1.89e-07; no
  frame-step jump at drift ends (steps ≤2.9e-04, unit max 0.027 at f21).
- Aim returns to Hub | local and stays: aim t = 0 on every frame
  3195–3380; O at (640, 360), travel 1.5e-11 px (v7: 887 px, F11).
- No overshoot: aim t every frame in [0, 0.490659], off hub line ≤1.1e-15.
- Dolly monotonic: min step 0.0, range 0→1. World-Z up: TRACK_TO /
  TRACK_NEGATIVE_Z / UP_Y; camera X z-component exactly 0 every frame,
  camera Y z ≥ 0.197.
- Consumer: dry run L6_camera ok. Remaining failure is L6c_grid only:
  `AttributeError: 'FakeMatrix' object has no attribute 'Identity'`
  (arrow_layer build_grids ← grid_asset place ← gn_screen_dash
  make_dash_line) — the grid layer, owner KIT-MULTI-HUB-ZFIX (code-done,
  in review), not the camera. Line moved 149→147 since builder log:
  ZFIX editing in flight, same error.

## Own known-bads (probe.log, through builder check)
Frozen third hold → "long hold 2157-3116 frozen"; aim returning only
halfway → "O travels 1120.3 px on look-back landing"; wide aim-rail
points pushed 1.5× → "aim t overshoot [0.0000, 0.7359]". All refused
by name.

## Must-fix / archive
None / none. Builder's named limits accepted on their evidence: no
Blender session (kit mirror + dry run; GEN verify asserts built matrix
against the same mirror), mid-move timing is the rig ease, push
0.4%/s capped 4% is a judgment Hadi sees in chunk drafts.

Verdict: **right way**. U5-CAM-RIG + REV-U5-CAM-RIG closed done,
method_verdict right way.
