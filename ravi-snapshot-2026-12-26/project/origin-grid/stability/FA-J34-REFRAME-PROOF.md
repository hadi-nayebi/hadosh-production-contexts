# FA-J34 — FA-J2 re-frame proof completed (Dec 24, 2026, build worker 1c8898fe)
Code/data only; Unit 5 scene not opened. Sources: `unit5-ravi-v2/fix-v8/probe.json`
+ `objs.json` + `probe2.json` (dumped from `Direction-05-Ravi-v7-land.blend`,
the exact input stage1.py re-framed), `stage1.py`/`stage1.log`, builder code.

## Construction proof (all roots, every frame)
stage1.py parents **all 1234 roots** (probe: 1234 roots of 22,528 objects;
1,208 render-visible) plus the camera under one static `FILM_FRAME` empty
(matrix = TURN^-1 about O, `hide_render`, no keys inserted anywhere in
stage1.py), `matrix_parent_inverse = Identity`, local keys untouched.
So for every object, on every frame: `matrix_world' = Minv @ matrix_world`,
camera included, hence camera-relative matrices are identical by algebra,
not sampling: `cam'^-1 @ obj' = cam^-1 @ obj`. The 40-root × 5-frame sample
(worst diff 6.5e-07) is a float check of that identity. Non-root objects
inherit through their parents. Nothing can break the identity in this scene:
- **Constraints: 0** (probe over all 22,528 objects).
- **Object drivers: 0** (probe anim counter has no DRIVERS entry; keyed paths
  are only color 22,385 / scale 860 / location 807 / rotation_quaternion 607 /
  custom props bloom 28, halo 1, interior 1 — all local values, unchanged).
- **Frame-change handlers: 0.** Lights: none. Engine: Cycles.

## World background
`probe2.json`: world has **no node tree** — plain colour
(0.0022, 0.0116, 0.0212). A constant background is rotation-invariant; the
TURN^-1 parent cannot change it. No world shader to rotate. ✔

## Drivers / shader nodes referencing camera or world coordinates
- Object drivers: none (above). The only `driver_add` in the builders is
  kit/arrows.py base-cap colour (`c` / `c*darken`, variable = head object
  colour) — parent-relative, and absent/baked in v7-land per the probe.
- Materials (stage.py `material()`, wireboats.py, fix-v8 lean_grids.py):
  Object Info node feeds **Color and Alpha only** (never Location/Random);
  Emission + Transparent mix; TexImage with no Texture Coordinate node
  (default UV). No TexCoord / Geometry / Light Path / Camera Data nodes
  anywhere in the Unit 5 builders. Object colour/alpha and UVs are unchanged
  by a rigid parent. ✔
- Custom renderer (unit5-ravi-v2/project/light/): reads `matrix_world`,
  camera matrix and object colour — all camera-relative quantities, identical
  after the re-frame.
- Not dumped: drivers on material/world/camera *data* blocks. Builder code
  contains no such driver creation (grep `driver_add` over unit5-ravi-v2/project,
  origin-grid/grammar, origin-grid/prep, kit: only the kit cap driver above),
  so none exist to reference world/camera. The one new driver in the tree,
  origin-grid/stability/dashes/gn_screen_dash.py (`lens` → dash modifier),
  is FA-J32 work not yet in the scene; it reads camera lens, which the
  re-frame does not change.

## Verdict
FA-J2's re-frame is picture-preserving for **all** render-visible roots on
every frame, world background included; no driver/constraint/shader sees
anything different under the TURN^-1 parent. No code fix needed. Residuals
already recorded in REV-BATCH1 stand: 0.012° basis residual from rounded
audit axes; grid-on-hub is FA-J4, not FA-J2.
