# REV-KIT-MULTI-HUB-ZFIX-2: right way

Parent-only route confirmed; the REV-KIT-MULTI-HUB-ZFIX must-fix is closed.
No must-fix in scope.

## Covered (reviewer reruns, logs beside this file)

- Which group ran, real Blender (`probe_group.log`, rc 0, PROBE PASS): live rulers
  parented to `Hub | distant`, modifier group `SZ Screen Dash` linked from
  `kit/assets/grid.blend`, Self Object nodes 0. Fresh `build_group()` group:
  library None, Self Object nodes 0. Parented vs identity dash clusters identical
  live and fresh (z+ 22830 verts/1 cluster, z- 22840/31 clusters, max endpoint
  diff 1e-6); live-vs-fresh parented identical (diff 0.0).
- Revert complete: `gn_screen_dash.py` has no `GeometryNodeSelfObject` (grep count 0),
  camera Object Info RELATIVE, comment names why a Self Object world transform must
  not return. Ruler parenting kept in `kit/grid_asset.py place()` (`_parent(dl, ...)`).
  `kit/assets/grid.blend` untouched (mtime Dec 26 02:47 UTC, before both zfix rounds).
- Blender proof rerun: `BLENDER PROOF PASS []` (`blender_proof.log`); local
  z_axis-false window builds no Z, distant Z rulers on `Hub | distant`.
- `probe_multi.py` 69/69, `kit/selftest_grid_asset.py` SELFTEST PURE PASS (own logs).
  `kit/test_arrow_layer.py` 176/176 (builder logged 172/172; parallel U5-ARROW-3D
  added tests during this review, kit/test_arrow_layer.py mtime 20:37 UTC).
- Frozen Units 1-4: builder equiv/compare IDENTICAL at 15:35 EST. Reviewer rerun
  (`equiv.log`/`compare.log`) differs in u3-c1/u3-full/u4-full only by parallel kit
  work landing during the review (arrows.tip_arrows access from U5-ARROW-3D,
  kit/arrow_layer.py mtime 20:40 UTC; U4 L5b_fades now ok) — neither diff touches
  gn_screen_dash, grid_asset dash parenting, or grid.blend. Named limit: a clean
  frozen rerun needs a quiet kit tree; the zfix-2 files were unchanged since the
  builder's identical run (gn 20:32 UTC, grid.blend 02:47 UTC).

## Named limit, owner registered

- Unit 5 dry run still fails L6c_grid (`u5-dryrun.log`): `AttributeError:
  'FakeMatrix' object has no attribute 'Identity'` at gn_screen_dash.py:147
  `make_dash_line`. Real Blender passes (proof above); this is the dry-run fake
  stand-in, outside this job's boundary (ruler parenting + dash coherence), and it
  predates both zfix rounds. Owner job `KIT-DASH-DRYRUN-IDENTITY` registered
  scheduled. `U5-SPEC-EXTRACT` therefore stays held (grid layer does not pass its
  dry run yet, and U5-ARROW-3D is also still open).

## Archive

None.
