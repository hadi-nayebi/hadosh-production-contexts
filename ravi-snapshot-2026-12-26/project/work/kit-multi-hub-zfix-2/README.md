# KIT-MULTI-HUB-ZFIX-2: parent-only dash group, coherent in the live path

Route taken: parent-only, as REV-KIT-MULTI-HUB-ZFIX must-fix 1 allowed. The ruler
parenting in `kit/grid_asset.py place()` stays. The world-position change in
`origin-grid/stability/dashes/gn_screen_dash.py build_group()` is reverted: screen
math again runs on Input Position against the RELATIVE camera Object Info, with a
comment naming why a Self Object world transform must not be added (it double-counts
the hub offset). `kit/assets/grid.blend` was not rebuilt and needs no rebuild: the
stored group and a fresh group from the current code are now the same math.

Which group ran, measured in Blender (`probe_group.py`, log `probe_group.log`):
- Live path: both distant rulers parented to `Hub | distant`, modifier group
  `SZ Screen Dash` linked from `kit/assets/grid.blend`, Self Object nodes 0.
  Parented vs identity dash clusters identical: z+ 22830 verts, clusters 1;
  z- 22840 verts, clusters 31 (endpoint float rounding only, max diff in log).
- Fresh group from current code (the rebuilt-library shape): library None,
  Self Object nodes 0. Parented vs identity identical, same counts as live, and
  live-vs-fresh parented identical. `PROBE PASS`.

Other proof, logs beside this file:
- `blender_proof.log`: BLENDER PROOF PASS.
- `probe_multi.log`: KIT-MULTI-HUB PROBES PASS 69/69.
- `test_arrow_layer.log`: ARROW LAYER TESTS PASS 172/172.
- `selftest_grid_asset.log`: SELFTEST PURE PASS.
- `equiv.log` + `compare.log`: frozen Units 1-4 IDENTICAL against the baseline.
