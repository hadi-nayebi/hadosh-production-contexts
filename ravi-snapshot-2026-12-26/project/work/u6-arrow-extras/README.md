# U6-ARROW-EXTRAS — Unit 6 arrow extras (Dec 26, 2026)

Built into live spec + kit (code only, no Blender; as-is loop owns the slot):
- Pin/Nucleus: fleet tip items carry `pin` (offset/radius/nucleus_offset/
  nucleus_radius/scale_keys from the v5g dump: centre beyond the tip on the
  arrow axis, radius = dump scale, scale factor refit); kit builds
  `Pin | id` / `Nucleus | id` spheres on the arrow root, location/scale keyed
  by the builder, colour/fade in anim.json from the dump.
- Mean shaft/tip edge: mean item carries `edge` (dark outline shaft/head,
  names `Mean • shaft edge` / `Mean • tip edge`, drawn to GEN 1353); anim
  colour dark from dump median, alpha fade exit GEN 1341-1353 (MF6, was a
  full-alpha pop).
- House-mean shrink exit: `exit_shrink` factor keys from dump head scale
  (full size to 0.06 at GEN 2250); kit keys Length y/z + headpivot scale.
- Shaft screen floor MF12: every tip item `screen_floor_px` 1.6; kit driver
  on shaft scale y/z in the grid phase, max-one floor*d/(lens/sensor*res_x)
  /shaft_d), untouched when already wider. Geometry verify judges the
  floor-enlarged shaft by uniform radial scale >= 1, head exact.
- Mean below floors at f1: shaft_d raised x1.2922 (build.log) so shaft and
  head base meet the floors at the f1 camera (probe.log); declared intended.
- Arrow base caps: declared intended-difference, not built — v5g alpha is
  near zero (build.log census) and the kit head mesh carries its own flat
  base-cap ring.
- Kit route is generic optional tip-item keys (pin/edge/exit_shrink/
  screen_floor_px), refused by name on malformed shapes; other units
  unchanged. Materials/preflight/anim colour roles cover the new objects.

Evidence (from PROJ):
- `python3 work/u6-arrow-extras/build_extras.py` -> build.log
- `python3 work/u6-arrow-extras/probe.py` -> probe.log PROBE PASS
- `python3 kit/test_arrow_layer.py` -> test_arrow_layer.log PASS 230/230
- `python3 kit/dryrun_build.py unit6-build/spec --range 1-702` ->
  dryrun-c1.log PASS (L2c_arrows, L6c_grid ok)
- `python3 kit/dryrun_build.py unit6-build/spec --range 1320-2323` ->
  dryrun-late.log PASS

Remaining gaps: Blender proof of pin/edge/driver geometry rides the next
Unit 6 GEN/as-is build (slot was Unit 5 as-is); fleet head bases over the
ceiling at f1 stand as preserved v5g overlap-shrink sizes (declared in
REV-U6-ARROWS archive, no change here).
