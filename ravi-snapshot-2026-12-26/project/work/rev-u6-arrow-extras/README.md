# REV-U6-ARROW-EXTRAS — right way (Dec 26, 2026)

Reviewed U6-ARROW-EXTRAS (pin/nucleus 13+13, mean edge MF6 fade,
house-mean exit_shrink, screen_floor_px 1.6 driver MF12, mean f1 floors,
base caps declared intended). No Blender (as-is loop owns slot).

## Rerun (cpulock --job REV-U6-ARROW-EXTRAS, rerun.log)
- PROJ `python3 work/u6-arrow-extras/probe.py` PROBE PASS: arrows 28,
  pin 13, edge ['mean'], shrink ['house mean'], floor 28, anim_problems [],
  mean f1 shaft_px 1.618 head_base_px 11.000, edge alpha 1.0@1341
  0.5@1347 0@1353, shrink to 0.06@2250, base caps 28 intended.
- PROJ `python3 kit/test_arrow_layer.py` PASS 230/230.
- PROJ `python3 kit/dryrun_build.py unit6-build/spec --range 1-702` PASS
  (L2c_arrows, L6c_grid ok).

## Critical list
- Real product/claim: live spec census matches README; anim owners
  Pin 13 + Nucleus 13 + Mean shaft/tip edge present (own census).
- Viewer/story: pin/nucleus beyond tip on axis (offset<nucleus_offset,
  nucleus smaller, scale_keys cover drawn runs — refused otherwise);
  mean edge outlines (edge shaft_d > shaft_d refused otherwise), apexes
  coincide, MF6 fade 1341-1353 not pop; house-mean shrink starts 1.0,
  non-increasing, inside drawn runs, to 0.06@2250; floor driver
  max(1, floor*d/(lens/sensor*res_x)/shaft_d) on shaft y/z only, untouched
  when wider; mean shaft_d x1.2922 meets 1.6px/11px floors at f1.
- Base caps: declared intended, v5g alpha max 0.0599 (18 never >0.01),
  kit head carries flat base-cap ring — invisible, not a viewer defect.
- Malformed refused by name: builder KBs + reviewer unseen plants
  (plant.log): bool pin radius, string/NaN screen_floor_px, unknown pin
  key, duplicate exit_shrink frame — all refused by name.
- Generic optional kit keys; other units unchanged; nothing new in
  front of Blender/delivery; heavy steps under cpulock.

## MUST-FIX
None.

## ARCHIVE
- Blender proof of pin/edge/driver geometry rides next Unit 6 GEN/as-is
  build (named limit in builder README; consumer = that build's
  verify_layer/geometry_problems, which judges floor shaft radial
  uniform >=1, head exact). Disposition: dropped as archive row —
  already named limit with consumer; verdict right way on code evidence.
- Floor geometry verify has no radial upper bound (driver formula itself
  is bounded by floor_px; a wrong huge shaft would need a different
  defect). Archive, no consumer reads it wrong today.
- Fleet head bases over ceiling at f1: pre-existing preserved v5g
  overlap-shrink, already archived in REV-U6-ARROWS.

Verdict: right way. Close REV-U6-ARROW-EXTRAS and U6-ARROW-EXTRAS.
