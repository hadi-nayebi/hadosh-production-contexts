# KIT-DASH-DRYRUN-IDENTITY: dry-run fake learns the dash-line path

Only `kit/dryrun_build.py` changed; no real Blender code, no dash math, no
spec. The Unit 5 dry run failed L6c_grid on the first fake gap and, once that
was taught, on two more behind it in the same `grid_asset.place` path. Each
fix mirrors the Blender API the builder already uses in real sessions:

- `FakeMatrix.Identity(size)`: mathutils classmethod, callable on class
  (`kit/rigs.py`) or instance (`gn_screen_dash.make_dash_line`). Size must be
  an int in the mathutils range, refused by name otherwise.
- `FakeModifiers.__getitem__`: bpy collections index by name or position
  (`dl.modifiers['Screen dash']`); a missing name raises KeyError naming it.
- `FakeVar.type`: the driver variable type decides the target count, so
  LOC_DIFF/ROTATION_DIFF carry two targets (the ruler radius driver sets
  both); unknown types refused by name.

Proof, logs beside this file:

- `u5-dryrun-before.log`: FAIL, L6c_grid ERROR FakeMatrix Identity.
- `u5-dryrun-after.log`: PASS, every layer ok including L6c_grid.
- `probe.log`: PROBE PASS. Hostile Identity sizes, modifier keys and driver
  variable types refused by name; known-bad grid specs (unknown hub, z_axis
  string, negative size, on a temp copy) refused by name in the dry run, so
  the grid layer is judged, never skipped.
- `test_arrow_layer.log`: ARROW LAYER TESTS PASS 176/176.
- `probe_multi.log`: KIT-MULTI-HUB PROBES PASS 69/69.
- `equiv-before.log` + `equiv.log` + `compare-own.log`: frozen Units 1-4
  IDENTICAL with this job's three fake additions removed in-process vs
  applied, same live kit otherwise. (`compare.log` against the earlier
  frozen-after differs only by parallel arrow-layer work landing between
  runs: tip_arrows/axis_dashes access and the fades layer, none of it in
  this job's file.)

Named limit: `selftest.log` is the dry-run selftest stopped by its timeout
under CPU contention, PASS lines only, no FAIL seen; it is not part of this
job's proof. The full selftest remains a between-units/CI concern, owner
none claimed here. U5-SPEC-EXTRACT can unhold once U5-ARROW-3D also lands;
its hold still names that job.
