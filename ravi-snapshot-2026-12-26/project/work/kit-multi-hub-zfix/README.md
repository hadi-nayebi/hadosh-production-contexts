# KIT-MULTI-HUB-ZFIX: computer-env Z rulers on their hub (Blender proof PASS)

Cause, measured in Blender (`diag.py`, `diag-before.log`): the distant window's Z end empties were
parented to `Hub | distant` with correct evaluated world positions, but the two ruler objects had no
parent and sat at world identity. Their evaluated geometry was already in the right place, because
the dash group reads Start/End relative to the ruler object. The proof check was right: occurrence
objects sit on their hub, and the rulers broke that. The reason they were left at identity is in the
dash group: its screen-space dash math ran on the modifier object's local position, which equals
world only for an identity object, so parenting a ruler alone would shift the measured dash pattern.

Fix at the source, two coupled parts:
- `kit/grid_asset.py` `place()`: the ruler object is parented to the hub like the ends, grid and ring.
- `origin-grid/stability/dashes/gn_screen_dash.py` `build_group()`: screen math now runs on world
  position (Self Object, Object Info ORIGINAL), so a parented dash object measures the same dashes
  as an identity one. The only kit consumer of `make_dash_line` is the grid Z ruler.

Proof (logs beside this file):
- Blender proof rerun: `BLENDER PROOF PASS` (`blender_proof.log`), local window still builds no Z.
- `diag-after.log`: both rulers' parent chain ends at `Hub | distant`, evaluated world translation
  equals the hub point, dash vertex counts and z-clusters match the same rulers unparented to
  identity in the same session (cluster endpoints within rounding). One named difference: the tube
  profile orientation follows the local line, so the evaluated y-extent shifts by the small amount
  visible between the ZOBJ and ZIDENTITY bbox lines, centre unchanged, x and z extents unchanged.
- `probe_multi.log`: KIT-MULTI-HUB PROBES PASS 69/69.
- `test_arrow_layer.log`: ARROW LAYER TESTS PASS 172/172.
- `selftest_grid_asset.log`: SELFTEST PURE PASS.
- Frozen Units 1-4 equivalence (`equiv.log`, `compare.log`): IDENTICAL against the baseline.
