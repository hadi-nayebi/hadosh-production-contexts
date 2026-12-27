# U6-ARCS — Unit 6 arcs via kit curve layer (Dec 26, 2026)

Measured from dump `unit6-build/dump/v5g.*`: the 48 Arc objects are 4 groups of
12 static chord segments on a sphere about Hub | local (matrix constant while
alpha > 0, rgb constant, alpha identical within a group, peak alpha in
build.log colour keys). Drawn GEN 1065-1350 overall (alpha > 0.01; per group
in probe.log). No kit route built them: bend `arcs` are tip-tied GN curves.

Kit (`kit/arrow_layer.py`, `kit/build_unit.py` material census): new
`arrows.curve_arcs` section — plan_curve_arcs (points/radius/material/
drawn_runs/color_keys, every key consumed or refused by name), validated in
plan_arrows and carried in plan_layer (multi + single hub), preflight material
resolve, build_curve_arcs (one CURVE object per item at identity in world
space, POLY spline through declared points, bevel tube radius, caps, material
slot, Object.color sparse LINEAR keys, CONSTANT hide_render outside drawn
runs including after the last run), verify_layer curve/bevel/points check,
anim_problems refuses anim double-keying a curve arc. Tests in
kit/test_arrow_layer.py.

Spec (`unit6-build/spec/arrows.json` curve_arcs, from
`work/u6-arcs/build_u6_arcs.py`): 4 items arc-0..arc-3, 14 points each
(12 segment centres extended half a segment at both ends), radius = median
segment x-column norm, material Glass object emission, color_keys rgb const
+ alpha refit, drawn_runs per group. Intended differences: 48 removed
Arc pieces + 4 gen_only curve arcs declared in intended-differences.json;
layout excluded arc set unchanged and equal to the removed set (probe.log).
TODO-FILL arcs.owner row removed. Exits per asset as v5g: alpha fade, then
CONSTANT hide_render.

Evidence (from PROJ):
- `python3 work/u6-arcs/build_u6_arcs.py` -> build.log
- `python3 work/u6-arcs/probe.py` -> probe.log PROBE PASS (census vs dump,
  sphere spread, alpha refit err, intended/layout sets, known-bads refused)
- `python3 kit/test_arrow_layer.py` -> test-arrow-layer.log PASS 213/213
- `python3 kit/dryrun_build.py unit6-build/spec-u6arcs-tmp --range 703-1319`
  -> dryrun-703-1319.log PASS (temp copy of live spec without sibling
  U6-LIGHT-SWEEP glow_runs, whose extra keys kit plan_bend refuses by name;
  owner U6-LIGHT-SWEEP; temp copy removed after)
- `python3 kit/dryrun_build.py unit6-build/spec-u6arcs-tmp --range 1320-1835`
  -> dryrun-1320-1835.log PASS (same temp copy)

Gaps: no Blender run (slot owned by Unit 5 as-is; GEN build proves the curve
objects in Blender). Live-spec dryrun currently refuses on sibling glow_runs
extra keys (owner U6-LIGHT-SWEEP), not arcs. Screen width: tube diameter is
the measured v5g diameter, about fleet shaft_d; no distance driver (same
named gap family as U6-ARROW-EXTRAS MF12).
