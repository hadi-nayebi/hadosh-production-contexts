# Render gate (GATE-harden, Dec 24, 2026)

`motion_audit.py` is the render gate. Code: `frame_rules(gate=True)` + G1-G7/W always together. Tests: `tests/test_motion_audit.py`, 40 cases, all pass (9 old G1-G7/W, 7 J1 cases updated to step 1, 24 new incl. every REV-CHECKS synthetic bad scene).

Run on a scene (read-only, never saves):

    flock -w 300 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b SCENE.blend -t 2 \
      --python origin-grid/stability/motion_audit.py -- --frame-spec uN [--frames A-B] \
      --frame-out /tmp/fd-uN.json --dump /tmp/wd-uN.json --out /tmp/gate-uN.json

Exit 0 + `GATE RESULT PASS` = may render. Without Blender: `--from-frame-dump fd.json --from-dump wd.json`
(a frame dump alone FAILs "G1-7 not run"). `--scout` = step 4, unsigned, no G1-G7: a look, never a gate.

What changed vs J1 (REV-CHECKS holes 1-9, G11-FRAME-CHECK refinements 1-4):
- G0 new: every frame sampled; every spec grid / shaft pattern / required cover+point pattern resolves; duplicate shaft keys FAIL. Waivers only as written reasons in `spec['waivers']`.
- G8 signed: Z=+world Z, X=+world X, Y=+world Y (spec x_dir/y_dir), right-handed; runs at any alpha > 0.
- G9: tails = centre of the shaft's end cap farthest from the head tip (from vertices); no head / no arrows = FAIL; behind-camera px no longer reads 0.
- G10: absolute floor 0.2 (window alpha_min/scale_min; U4 windows scale_min 0.9), grid alpha = segment median; dimming <50% of peak = FAIL; no window = FAIL.
- G11: own-pin exemption only; rects clipped to frame; heads by projected silhouette hull; rows split overlap/clearance x settled/moving (moving clearance-only = FLAG); optional Label/Card/Model/Boat covers and Ball/Tip points; thin thread/tether/leader parts excluded from cover rects; behind-camera parts flagged.

Real-scene probe (U4 v5-final copy, f1000-1003): reader works end to end, eval frameset; catches grid gone (G8/G9/G10), patrol-course cutter over houseboat head/pin (#10) and over its own head; G1-G7/W ran and FAILs W4 on 11 camera-parented photo-overlay objects (B040, shutter, viewfinder, flash, 02 tag/ink). Those need a fix or written waiver per unit before any U4 gate PASS.

## GATE-fix2 (Dec 24, 2026, REV-GATE must-fix 1-5 + P5/P22)

Tests: 56 cases, all pass (40 previous + REV-GATE probes P1/P1b/P1c, P2c, P3/P3b, P4, P5, P6/P6b,
P12, P19/P19b, P22, P17a/P17b, W4 waiver).
- G9 grid->arrow assignment in the spec: grid `arrows` = `'*'` | `[keys]` | `[{a,b,keys}]`. Each grid
  checks only its own arrows' tails; a correct multi-origin scene (grids at O and FAR) PASSes, a grid
  off its own hub FAILs, no assignment FAILs, an assigned arrow never present while its grid is on
  FAILs (P22). Specs: u3/u4/u6 `'*'`; u5 frame ranges matching its windows (same shafts switch origin).
  Reader records any alpha > 0 arrow/cover/point (faint-but-visible is checked, not dropped).
- G10 per grid, no max-masking (P2c; `mode:'any'` must be written in the spec to mean one-of).
  `alpha_min` (near intended level, P3) and `scale_min` (P6) are mandatory in every gate window:
  u3 0.9/0.9, u4 suspended grid only (tray grid leaves f93, before the window) 0.9/0.9,
  u5 Origin 0.25/0.036, Common 0.25/0.276, u6 Common 0.25/0.276 (scale = 90% of full lines-grid scale).
- A subject window extending beyond the sampled frames FAILs (P4); G10 lines state the sampled range.
  A gate run must therefore cover every window (in practice the whole unit).
- Frame dump vs world dump cross-checked: same `source`, world frames cover frame frames/range;
  mismatch or empty analyse (no grids, no objects) FAILs (P17).
- Cover/point with no rect on any frame, or partial (behind-camera) rects, FAIL unless a written
  waiver `norect:<name>` / `partial:<name>` in the spec (P12/P19). `w4:<object>` waivers are honoured
  by analyse() (U4 camera-device overlays, FA-J30).
- The film frame is fixed: spec `x_dir`/`y_dir`/`z_dir` cannot redefine world X/Y/Z (P5).

## GATE-READER-HIDE (Dec 24, 2026 ~23:15 EST)

- `frame_dump` now reads keyed `hide_render` per frame from its F-curve (`keyed_flag`, Blender's >= 0.5 float->bool rule), in `on()` (arrows, cover/point rects) and in the grid-segment alpha median. Before, it read the static flag saved in the .blend, so dissolving parts (U2 B013 yacht/galleon word cards) had no rect on any frame while on screen. Frameset mode already read the animated value (frame_set writes it).
- `hide_viewport` is evaluated per frame too but only recorded in `D['viewport_only']`: it does not remove an object from a `-b` render, so gating on it would drop visible geometry from the checks.
- Not covered: collection-level hide_render (static or keyed) and view-layer exclusion; objects are only read per object.
- Tests: `tests/test_motion_audit.py` adds keyed-hide cases (hidden at f720, visible at f721; static flag ignored when keyed; unkeyed -> static; threshold; frame_dump wiring).
- U2 waivers `norect:B013 | Card yacht/galleon` are KEPT: the only U2 dump (`fixes-u12/fd-u2-spec2.json`) was taken with the old reader (0 rects for both). Remove them only after a fresh dump in the Unit 2 render/apply session:
  `flock -w 900 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b unit2-ravi-v1/work/project/opening/Picture-02-FIX1.blend -t 2 --python origin-grid/stability/motion_audit.py -- --frame-spec u2 --frame-out fixes-u12/fd-u2-hide.json --dump fixes-u12/wd-u2-hide.json --out fixes-u12/gate-u2-hide.json`
  Done when both cards have rects on f721-1295 (yacht f751-1295) and G11 lists no failing pair for them; then delete the two `norect:` waivers from the u2 spec and rerun from the dumps (`--from-frame-dump ... --from-dump ...`) for `GATE RESULT PASS`.

## GATE-EVAL (Dec 24, 2026, ~23:35): the gate reads the evaluated scene

- **Method (cited):** Blender Python API, Depsgraph, "Dependency graph: Evaluated ID example" (https://docs.blender.org/api/dev/bpy.types.Depsgraph.html): `scene.frame_set(f)`, `depsgraph = context.evaluated_depsgraph_get()`, `obj.evaluated_get(depsgraph)` — the evaluated object "has animation and drivers applied on it, together with constraints and modifiers"; evaluated mesh data / `to_mesh()` carry the modifier stack.
- **Code:** `EvalReader` in `motion_audit.py`, used by both `frame_dump` (G8–G11) and `blender_dump` (G1–G7/W): world matrix, object alpha, hide_render (and recorded hide_viewport), evaluated bound box, evaluated vertices for shafts/heads that carry modifiers or shape keys, evaluated camera lens. One `frame_set` per sampled frame; only the gate's objects are read, each once per frame.
- **Gate runs always use it.** `--eval fcurve` (stored keys) is scout-only; a gate run with it exits `FAIL G0`. The old auto-switch looked only at the camera and grids in `blender_dump`, so a constrained/driven object elsewhere was read from its keys; that path is gone. Dumps record `eval_mode: depsgraph`.
- **Not evaluated, reported:** an object absent from the background (viewport-type) depsgraph — disabled in viewport — is read from the original after `frame_set` and listed in the dump's `not_evaluated`; review must check that list is empty or explained.
- **Tests:** `tests/test_motion_audit.py` (all stub tests pass); `tests/test_eval_blender.py` (factory scene: parented shaft tail = moving hub, Copy Location card, driver-scaled object, Array-modifier shaft tail, control proving the fcurve reader misses the constraint).

## GATE-EVAL-HOLES (Dec 25, 2026, from REV-GATE-EVAL)

- **Holes closed:** the direct CLI refused `--eval fcurve` for a gate run, but a stored-key dump fed
  back via `--from-frame-dump` / `--from-dump` passed (`eval_mode` never checked on the dump path),
  and a non-empty `not_evaluated` list was only listed, never a failure.
- **Fix (fail closed, `motion_audit.py` `_eval_problems`/`_check_eval_provenance`):** gate mode
  FAILs G0 unless every dump it reads — frame, world, and join — has `eval_mode='depsgraph'` and a
  present, empty `not_evaluated` list. The only exception is a written per-name waiver
  `not_evaluated:<name>` (in the frame spec's waivers for the full gate, which analyse() inherits;
  `--waiver 'not_evaluated:<name>=<reason>'` for a standalone analyse run). `eval_mode` itself is
  unwaivable. Missing `eval_mode`/`not_evaluated` (old dumps) FAILs: re-dump evaluated. `--scout`
  reports the same problems as FLAGs and never fails them; a standalone `--from-dump --scout` is a
  look, and a standalone gate run with `--eval fcurve` now exits `FAIL G0` before dumping.
- **Method (cited):** Blender 4.3 Python API, Depsgraph "Evaluated ID example" (frame_set +
  evaluated_depsgraph_get + evaluated_get carries animation/drivers/constraints/modifiers; stored
  F-curves carry none) — as in `kit/eval_state.py`. Provenance is part of the evidence: a check
  that cannot prove how its input was read has checked nothing.
- **Tests:** `tests/test_motion_audit.py` 73 cases, all pass (58 previous + EH1–EH15: REV probe,
  missing fields, per-name waiver, one-name-only waiver, unwaivable eval_mode, scout, world/analyse
  path, CLI frame/world/standalone dump-fed paths). Genuine depsgraph dumps still PASS the full gate.

## GATE-WAIVER-REASON (Dec 25, 2026, from REV-U1-LATEST flag)
A waiver is a written reason. `_split_waivers` filters every waiver map at the two entry points
(`frame_rules` spec waivers, which also feed `must()` and the no_assignment check; `analyse` waivers, which feed
provenance and W4, including CLI `--waiver name=reason`). A reason that is not a non-empty, non-whitespace string
never waives; gate mode FAILs G0 "waiver ... has no written reason", scout mode FLAGs it. Tests WR1–WR12.
