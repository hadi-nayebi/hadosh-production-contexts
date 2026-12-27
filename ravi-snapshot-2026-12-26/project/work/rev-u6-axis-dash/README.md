# REV-U6-AXIS-DASH — verdict: shortcut (2 must-fix, both downstream-consumer)

Reviewed U6-AXIS-DASH: `unit6-build/spec-pending/u6-axis-dash-fill.json`,
`kit/arrow_layer.plan_axis_dashes` + `build_axis_dashes` (SZ Screen Dash GN,
radius driver floors width at 1.5 px). No Blender (U4 priority); GN proof owed
owner U6-GEN-C1 stands as builder named it.

## What is right (evidence rerun under cpulock --job REV-U6-AXIS-DASH)

- Per-axis measured values re-derived from dump (probe.log): duty 0.5500 all
  axes, centres static (move 0), alpha/rgb identical across each axis's 20
  pieces (spread 0), one drawn run per axis in v5g (322-671 / 331-671 /
  341-671) mapping to GEN [[340,699]] / [[349,699]] / [[359,699]]; endpoints
  = outer centres ± half step (err < 5e-7). Fill dash/gap/width: axis-0
  21.344/17.464/1.552, axis-1 3.637/2.976/1.566 (foreshortened, per-axis is
  correct), axis-2 21.006/17.187/1.551; phase = gap/2 centres dashes on the
  reference pieces under GN `(s-phase) mod period < dash` semantics.
- GN screen dash, not ink: FA-J32 group, dash/gap constant on screen, radius
  driver `half_px*d/(lens/sensor*res_x)` = screen-constant width floored
  1.5 px; camera lens 35/sensor 36 in spec matches extract. Alpha sparse
  LINEAR keys worst err 0.0083 vs dump; absence CONSTANT hide_render.
- Reruns PASS: builder proof (proof-rerun2.log, incl. hostile refusals),
  `kit/test_arrow_layer.py` 176/176 (also after U5-ARROW-3D's 21:20 UTC
  arrow_layer edit), dryrun overlay (axis_dashes merged into a temp
  arrows.json under unit6-build) `--range 1-702` PASS with chunk plan axis=3,
  dryrun live spec 1-702 PASS.
- Backward compatible: no `axis_dashes` -> `plan_axis_dashes` []; plan_layer
  Unit 2 None, Unit 4 15 arrows axis 0, Unit 5 13 tip arrows axis 0 (U5
  shapes unbroken, its arrows.json carries no axis_dashes), Unit 6 live 0/0;
  Unit 3 refused only on pre-existing overlap_episodes TODO (owner LOCK-U3).
- Spelling/shape: live item keys census = exactly AXIS_DASH_ITEM_KEYS (0
  outside, spelling.log); unseen plant `dashPx` refused by name.

## MUST-FIX (redo scope = these two)

1. (c) Intended-difference declaration no consumer reads. The MF13 entry in
   `unit6-build/spec/intended-differences.json` is one prose row
   (object "Axis 0/1/2 pieces (60 baked rods)", kind `intended`, channel
   `presence+geometry`). `unit6-build/compare_u6.py` honours only
   `removed_v6`/`must_not_draw_gen` kinds and `scale` channels, keyed by exact
   object name — so GEN compare FAILs all 60 ref-only pieces
   (drawn-in-ref-not-in-gen) and all 3 GEN-only `Axis dash | axis-*` lines
   (drawn-in-gen-not-in-ref). Fix: per-piece removed entries (60, per-axis
   spans) plus a compare-honoured GEN-only exemption naming the 3 built
   lines (extend compare_u6 vocabulary if needed), proven by a probe against
   compare's entry parsing. Birthplace: declaration written as prose without
   checking the consumer's vocabulary; lesson landed in
   section_zero_unit_upgrade arrow/grid checks.
2. (c) New built name unregistered with screen-floors gate.
   `Axis dash | axis-0` matches check_screen_floors SCAN (axis/dash), is
   MESH, and `classify()` returns None (probe: spelling/README evidence) —
   the delivery gate refuses it by name as unclassified, and its 1.5 px width
   floor is exactly what that gate judges. Fix: add `^Axis dash \| ` to
   LINE_PATTERNS in `unit3-build/check_screen_floors.py` (not EXCLUDED) with
   a classify probe. Birthplace: unit_upgrade screen-floors line already
   required this; builder missed it.

## ARCHIVE (dispositions in review-archive.jsonl)

- No axis cases in kit/test_arrow_layer.py (proof only in work/u6-axis-dash):
  lesson in unit_upgrade arrow/grid checks (same line as must-fix 1).
- TODO-FILL merge row does not say drop the 60 layout pieces (fill `replaces`
  names them; layout.json still carries 60): job disposition U6-GEN-C1.
- Hostile extremes accepted (phase_px negative, dash/gap 0.001 px, width
  500 px, color alpha ignored since alpha_keys own color[3], id edge spaces):
  dropped — authored spec only, GN floored-modulo/floor handle the live
  shapes, no live input produces them.

Commands (cwd PROJ, heavy under `render-slot/cpulock --job REV-U6-AXIS-DASH -- nice -n 15`):
- `python3 work/rev-u6-axis-dash/probe.py` (probe.log)
- `python3 work/u6-axis-dash/proof_axis_dash.py` (proof-rerun2.log)
- `python3 kit/test_arrow_layer.py` (test_arrow_layer2.log)
- `python3 kit/dryrun_build.py unit6-build/spec --range 1-702` (dryrun-live.log; overlay variant dryrun-overlay.log)
