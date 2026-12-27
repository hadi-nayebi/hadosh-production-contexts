# REV-J1 — review of kit/film_frame.py (FA-J1)

Reviewer: REV-J1 (worker 9f6e04ea), Dec 24, 2026 ~22:05 EST. Read-only; nothing changed.
Yardstick: section_zero_standards (one coordinate system, Dec 24 20:24; origins/grids are
story decisions case by case, Dec 24 21:54–21:56; objects live in the world, camera moves).

## Verdict: FLAG — core passes, enforcement has gaps

The frame definition itself is right and the test catches the actual historical offenders.
But the central invariant that failed in Units 5–6 (grid origin = arrow tails) is stated,
not enforced, and the static test is a tripwire for known spellings, not a guarantee.

## Checks

### 1. One FILM_FRAME, Z up, one XY plane — PASS
- `FILM_X/Y/Z` are the identity axes (film_frame.py:17–19); Z = world up.
- `basis_ok` is signed and identity-checked: identity passes; Z-down fails; X/Y swap
  fails (ran all three). Tolerance 0.05°.
- A 55.8°-tilted basis (the Unit 5 fault) reports worst error 55.21° — caught.

### 2. Hub per origin; grid origin = arrow tails from the same object — FLAG
- `hub()` creates/gets one `Hub | <name>` empty, identity rotation, scale 1, hide_render.
- `check_scene()` verifies per frame: grid axes == FILM_FRAME (signed), hub axes ==
  FILM_FRAME, grid origin == hub location within 1e-4 u. Missing grid/hub objects FAIL
  (reported, not silent).
- **Arrow tails are never placed or checked.** "every arrow tail drawn from that origin"
  appears only in the docstring (line 8) and a tolerance comment (line 21). There is no
  helper that parents/places an arrow tail on the Hub and no check comparing a tail to
  the Hub. The exact 1.023 u defect of Units 5–6 would pass `check_scene` today if the
  grid sat on the Hub and the arrows started elsewhere. The invariant holds only if
  every builder voluntarily reads the Hub.

### 3. Any number of origins; origins/grids are story decisions — PASS
- No fixed origin names or count; `hubs()` returns whatever `Hub | *` objects exist.
- Nothing forces a grid per origin or forbids one at any origin; `hub()` creates no grid.
  Case-by-case story choice is preserved. Geometry that is fixed (grid on its hub, one
  Z, one XY plane) is what gets checked.

### 4. No camera-derived basis — PASS in the module, FLAG in the test's reach
- film_frame.py itself derives nothing from a camera; camera appears only in the checks.
- Selftest passes: `python3 kit/film_frame.py` → "film_frame selftest PASS".
- Known-bad proof (review lesson: prove the scan catches the known bug): `no_camera_basis`
  flags the real offenders — `origin-grid/prep/u5geom.py:11,13` and
  `origin-grid/stability/camera_lookback.py:48`.
- Probe of 10 spellings of a camera basis: 4 caught (the known TURN pattern, `@ cam.matrix_world`,
  `cam.matrix_world @ …`, `scene.camera…to_quaternion() @ …`), **6 missed**:
  `cam.matrix_world.to_3x3()`, `Quaternion(camera.rotation_quaternion)`,
  `Euler(cam_obj.rotation_euler)`, `camera.matrix_world.col[1]`, a TURN assignment split
  across two lines, `Matrix(cam.rotation_euler.to_matrix())`. A future builder writing any
  of these passes the static test. The per-frame numeric checks (G8/G9, check_scene) are
  the real backstop; this test only stops the known pattern returning verbatim.

### 5. check_scene holes — FLAG
- **Parent chain not checked:** grid and hub both parented to a camera that translates
  without rotating would pass every check (axes identity, grid on hub) while the whole
  frame rides the camera. Constraints/drivers targeting a camera are checked; parenting
  is not.
- **Vacuous pass:** empty `grid_hubs` or empty `frames` returns no failures.
- Driver check only sees driver variables whose target id is a camera; a scripted
  expression naming the camera object is missed. Constraint check only reads `.target`.
- `hub()` silently resets rotation/scale (and location if given) on an existing hub;
  harmless if called at build time, but it can mask a keyed hub rotation in the file
  (check_scene per frame would still catch the result).

## Recommended follow-up (one atomic build job, not done here — review changes nothing)
Extend `check_scene` to take arrow tails per hub and assert tail == hub per frame;
walk parent chains for a camera; fail on empty inputs; broaden `no_camera_basis`
(or AST-based) to catch the 6 missed spellings above, with those spellings as tests.
Until then, builders must read tails from the Hub by construction and the gate
(G8–G11, hardened) carries the arrow-tail invariant.
