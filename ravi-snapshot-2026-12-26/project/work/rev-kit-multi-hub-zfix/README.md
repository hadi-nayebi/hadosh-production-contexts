# REV-KIT-MULTI-HUB-ZFIX: shortcut — one must-fix

## MUST-FIX 1 (a + c): the gn_screen_dash change never ran in the live product, and as written it breaks the dash pattern once it does

Evidence (reviewer probe `probe_group.py`, log `probe_group.log`, real Blender):

- Live build (same two-hub shape as the proof): both distant rulers are parented to
  `Hub | distant` (parenting change in `kit/grid_asset.py place()` is real and correct),
  but their `Screen dash` modifier group is `SZ Screen Dash` **linked from
  `kit/assets/grid.blend` with 0 Self Object nodes** — the pre-change group.
  `link_asset()` links that group before `place()`, and `gn_screen_dash.build_group()`
  returns the existing group, so the new world-position math in
  `origin-grid/stability/dashes/gn_screen_dash.py` is dead code in every unit build.
  `kit/assets/grid.blend` was not rebuilt (mtime Dec 26 02:47 UTC, before the 20:21 UTC
  gn edit). The builder's proof and diag therefore judged the old group, and the README
  claim "screen math now runs on world position" is false for the shipped path.
- With the old linked group, parented vs identity dash clusters already match exactly
  (z+ 22830 verts one cluster; z- 22840 verts, same clusters) — the RELATIVE camera
  Object Info already accounts for the modifier object's transform, so parenting alone
  was sufficient; the premise "parenting a ruler alone would shift the measured dash
  pattern" is disproven by the builder's own diag numbers.
- Fresh group built from the new code (what a rebuilt library would store, 1 Self Object
  node): parented dash pattern changes vs identity — z+ 22830 verts / 1 cluster becomes
  22910 verts / many clusters; z- 22840 becomes 23070 with different clusters. The new
  math transforms local position to world, then still multiplies by the inverse of the
  RELATIVE camera transform, double-counting the hub offset. If anyone rebuilds
  `grid.blend` (the documented route: "edit here, rebuild"), Unit 5/6 Z rulers get a
  wrong screen-constant dash pattern — viewer-visible (a), and the stale library feeds
  every later unit build (c).

Birthplace: brief boundary named the two files but not the stored-library consumer;
builder probed only the live linked group. Lesson folded into worker_build rule 7.

Redo scope (exactly this): make the two changes coherent and proven in the live path —
either (i) parent-only: revert the gn_screen_dash world-position change (old group already
invariant, measured above), or (ii) keep world math but make camera info ORIGINAL to match,
rebuild `kit/assets/grid.blend` via `build_library()` in the same job, and prove in Blender
that the group that runs is the new one (library path + Self Object census) with parented vs
identity dash clusters identical. Either way the proof must name which group ran.

## Covered, passing (reviewer reruns, logs beside this file)

- Blender proof rerun: `BLENDER PROOF PASS []` (`blender_proof.log`); local z_axis-false
  window builds no Z; distant Z objects parented to `Hub | distant`.
- Dash parented vs identity with the live group: identical clusters/verts (`probe_group.log`
  LIVE-PARENTED vs LIVE-IDENTITY). Named y-extent tube-orientation shift (~6e-5 u, centre
  unchanged) accepted: sub-pixel, not viewer-visible.
- `probe_multi.py` 69/69, `kit/test_arrow_layer.py` 172/172, `kit/selftest_grid_asset.py`
  SELFTEST PURE PASS (own logs).
- Frozen Units 1-4 equivalence rerun: all five specs IDENTICAL to baseline
  (`equiv.log`, `compare.log`).
- Consumer census: only kit consumer of `make_dash_line` is the grid Z ruler
  (grep over kit/, origin-grid/, unit*-build/); smoke script is the other caller, identity
  object, unaffected either way.

## Archive

None. (The stale-library trap is the must-fix above, lesson in worker_build rule 7.)
