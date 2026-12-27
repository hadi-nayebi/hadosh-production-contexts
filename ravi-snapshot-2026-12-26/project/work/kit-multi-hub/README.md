# KIT-MULTI-HUB: named hubs, one kit master grid instance per window (spec shape for U5-SPEC-EXTRACT)

Unit 5 happens inside the computer and has two origins. The kit builds them from the spec. When a spec declares
none of the new keys, the kit behaves exactly as before: the one `Hub | tray`, from `sets.grid`, as in Units 3 and 4.

## Unit 5 spec shape

### sets.json (also see KIT-SETS-OPTIONAL: `../kit-sets-optional/README.md`)
```json
{
  "library": null,
  "library_reason": "Unit 5 is inside the computer: no workshop set",
  "groups": {"rigid_movers": {}, "rigged_assets": {}},
  "hubs": {"Hub | local": [x, y, z], "Hub | distant": [x, y, z]},
  "z_story_frame": 414,
  "grids": [
    {"name": "U5 local 1", "hub": "Hub | local", "size": 1.0, "appear": 217, "leave": 929, "pulses": [],
     "level": 1.0, "env": "computer", "z_axis": false,
     "z_axis_reason": "<narration line>", "reason": "<why this grid shows here>"},
    {"name": "U5 distant 1", "hub": "Hub | distant", "...": "..."}
  ]
}
```
The values above show the shape only. Real points, sizes, pulses and the Z frame come from FINDINGS F2–F5 and the
spec fill. `z_story_frame` is the first GEN frame at which the narration has introduced the Z axis. Choose it from
F5 (the speed axis grows at 393 and the word lands at 414), or use `null` if Z is never introduced while these
grids show.

### Rules (each one is refused by name)
- **Hubs**
  - `hubs` is a non-empty object, and every name is `Hub | <space>`.
  - Each point is 3 finite numbers.
  - No two hubs may sit at the same point, and no hub key may be duplicated in the JSON text.
  - Every hub must carry at least one grid window or arrow.
- **Grid model**
  - `grid` and `hubs`/`grids`/`z_story_frame` together are refused, because a unit has one hub model.
- **Grid windows**
  - One `grids` entry is one window, which becomes one `grid_asset.Occurrence` named `Origin grid | <name>` on its hub.
  - Names are unique.
  - A window has no `origin` key: the origin is `hubs[hub]`, so there is never a second copy.
  - `env` is required and must be one of `computer` or `workshop`.
  - `reason` is required.
  - Allowed keys are exactly `name, hub, size, appear, leave, pulses, level, env, z_axis, z_axis_reason, reason`.
  - The kit grid event rules apply at plan time (open + exit must fit, every pulse inside the window).
- **Window overlap**
  - Windows on the same hub may not overlap. An equal frame counts as overlap.
  - Windows on different hubs may overlap; this is the slide between spaces.
- **Z axis (story order)**
  - `z_axis` is a bool for the whole window.
  - `z_axis: true` is refused unless the window opens at or after `z_story_frame`.
  - There is deliberately no `z_from` or mid-window pop-in. If Z must appear inside a window (the Unit 5 local
    window 217–929 contains GEN 393), the scene's own speed-axis asset grows it and that grid keeps
    `z_axis: false`. This follows the Unit 4 precedent.
- **Hub fill**
  - `spec-hub-fill.json` (next to the spec dir) carries `"hubs": {name: point}` with the same names and the same
    points (within 1e-6) as `sets.hubs`.
- **Arrows** (`arrows.json` map items and history rods)
  - Each entry carries `"hub": "<name>"`. It may be left out only when exactly one hub is declared.
  - The tail sits on that hub, axis z is checked against that hub's z, and the plan carries `plan["hub"]`.
  - A `map_arrows.defaults.seat.hub_z` that disagrees with an arrow's hub is refused.
  - In single mode, an entry that declares `hub` is still refused, as before, as an unknown arrow spec key.
- **Grid-only units**
  - A multi-hub unit without `arrows.json` still builds its hubs and grids.
  - A `leaders.json` without `arrows.json` is refused.

## What the kit builds (kit/arrow_layer.py)
- `L2c`: `build_hubs` makes one empty per hub (translation only) and refuses a hub name already in the shot.
- `L6c`: `build_grids` links the master grid asset once, checks every Occurrence with the kit proof, and places each
  window on its own hub.
- `verify_layer` and `verify_grids` check every planned window built once, on its own hub, with world axes, a scale
  equal to its size and the linked node group. They also check that no unplanned grid exists and that every map
  arrow's tail is on its own hub.

## Proof (from PROJ; logs in `after/`)
- **Units 1–4 unchanged**
  - Command: `python3 work/kit-multi-hub/equiv.py work/kit-multi-hub/after/frozen-after`, then
    `python3 work/kit-multi-hub/compare.py work/kit-multi-hub/baseline/frozen-before work/kit-multi-hub/after/frozen-after`.
  - Result: IDENTICAL (`after/compare.log`).
  - The comparison covers the dry run of build_unit's real layer code (layers, log, spec fields read, seed) plus
    `plan_layer`, on the frozen spec copies (`frozen/MANIFEST.sha256`).
- **Multi mode**
  - Command: `render-slot/cpulock --job KIT-MULTI-HUB -- nice -n 15 python3 work/kit-multi-hub/probe_multi.py`, giving
    `after/probe_multi.log`.
  - Unit 3 C1 and the full Unit 3 spec in multi form with one `Hub | tray` plan the same arrows and grid as single
    mode, and C1 dry-runs to the same log apart from the hub lines.
  - A two-hub spec with cross-hub overlap dry-runs to one grid object per window, each on its own hub.
  - Grid-only units plan.
  - The known-bad shapes, verify_grids on synthetic matrices and the build_hubs collision are each refused by name.
- **Existing kit tests**: `kit/test_arrow_layer.py`, `kit/selftest_grid_asset.py` and
  `kit/dryrun_build.py --selftest` (`after/*.log`).

## Limits (named, with owners)
- **Computer-env Z rulers have not been through Blender with this layer yet.** The dry-run fake bpy cannot run
  `gn_screen_dash` (missing `Matrix.Identity`, unsubscriptable modifiers), and the fake was not extended (a hand
  imitation of Blender is not proof).
  - `work/kit-multi-hub/blender_proof.py` builds the Unit 5 two-hub shape with a Z-on distant window in real
    Blender and judges it with verify_grids.
  - It needs Ravi's admission to the Blender slot.
  - Until then the evidence is the existing `grid_asset.place` computer-Z path that Unit 6 grids used.
- **Arrows moving between hubs** (Unit 5 tails at FAR from about v7 880) are not supported. An arrow has one hub
  for the whole unit. Owner: the Unit 5 arrow builder job.
- **3D arrow directions**: map-arrow direction is still the XY story angle from `boats_map`. Unit 5's d4 has a Z
  component. Owner: the Unit 5 arrow builder job.
- The bend rig is out of scope.
- Collection name: arrows and hubs build into `U3 | arrows`, the existing `COLL_NAME`, which was not renamed in
  order to keep Units 3–4 identical. This is cosmetic.
