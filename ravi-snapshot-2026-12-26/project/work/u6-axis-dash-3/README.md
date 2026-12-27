# U6-AXIS-DASH-3 — gen_only presence requirement + rotation consumption

One must-fix from REV-U6-AXIS-DASH-2, plus the coordinator's
KIT-TEXT-FACING rotation-consumption note, both in
`unit6-build/compare_u6.py`. No Blender.

## Fix
- `gen_only` is a presence requirement, not only a permission: a declared
  object must be present in GEN as a rendered type and drawn on every
  judged frame inside its span. Absent from both dumps FAILs
  `gen-only-absent` by name (judged outside the key-union loop, so a
  missed GEN merge cannot hide), present-but-undrawn FAILs
  `gen-only-undrawn`, non-rendered type FAILs `gen-only-not-rendered`.
  Frames outside the span or outside the judged range are not required.
- Exact kind match: entry `kind` must be in the vocabulary
  (intended, gen_only, must_not_draw_gen, removed_v6,
  removed_v6/must_not_draw_gen); `not_gen_only` and padded spellings
  refuse by name as input-malformed. Live census in probe.log:
  live entries 82, gen_only 3.
- Intended rotation consumed (channel rotation, kind intended): in span,
  translation and scale judged against the reference, basis shape
  (Gram of normalised columns) against the reference so shear or
  reflection cannot hide, colour as before; rotation judged against
  the camera — GEN +Z points at the GEN camera and the label is not
  rolled against the camera axes. Screen-parallel reference rotation
  FAILs `rotation-not-facing-camera`. Overlay declares 11 rotation
  labels (probe.log); live spec carries none yet, so consumption is
  proven against the overlay declarations merged onto live entries.

## Plants (probe.log, compare-selftest.log)
- Axis dash drawn in span PASS, gen_only_declared 3; absent x3 FAIL
  gen-only-absent; present-undrawn x3 FAIL gen-only-undrawn;
  partial-span axis-2 undrawn 361-362 FAIL only those frames,
  undrawn before span not judged.
- Kind not_gen_only and padded gen_only refuse by name.
- Rotation facing PASS; screen-parallel, roll, shifted and scaled
  plants FAIL by name in the selftest.

## Commands (cwd PROJ, heavy under cpulock --job U6-AXIS-DASH-3)
- `python3 work/u6-axis-dash-3/probe.py` (probe.log, PROBE PASS)
- `python3 unit6-build/compare_u6.py --selftest` (compare-selftest.log)
- `python3 kit/dryrun_build.py unit6-build/spec --range 1-702` (dryrun.log)

Limit: rotation roll is judged by sign against the camera axes, not an
exact expected roll; exact constraint roll is verify_facing's in-session
proof at the GEN build. No live GEN dump exists yet, so facing is proven
on synthetic dumps only.
