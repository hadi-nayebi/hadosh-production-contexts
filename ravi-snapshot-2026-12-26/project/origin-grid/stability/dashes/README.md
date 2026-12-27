# FA-J32 — dashed lines keep constant dash density on screen (H109, Hadi 23:02 Dec 24, 2026)

## Cause of the long breaks
Every dashed line was built as a **fixed number of world-length pieces**: Unit 5 straight lines use 14 pieces at 55% duty, from FAR to tip (`origin-grid/grammar/g3_build_u5v7.py` ~L404–426, 'Dash | boat | NN'). The dash and gap lengths are fixed in world units, so on screen they grow with camera closeness.
Measured on the dumped camera f1645–1869 (`measure_current.py`): Unit 5 gaps grow from **42 px to 284 px** (6.8×), and dashes from 49 to 337 px. That is the long break Hadi saw.

## Every dashed line in Units 3–6
| # | Unit | Line | Built by | Pattern | Window |
|---|---|---|---|---|---|
| 1 | U5 | straight shafts turned dashed (13 lines, 'Dash \| boat \| NN', 14×) | g3_build_u5v7.py L404–426; re-keyed by unit5-ravi-v2/fix-v8/apply_u5.py L166–176 | 14 fixed pieces, 55% | f1644–1871 |
| 2 | U5 | landed dashed axes ('Landed axis j ±i', 3×20) | g3_build_u5v7.py L304–350 via u6_grid_frames.axis_rods | 20 fixed rods, span ±1.5 L | f3075–3236 |
| 3 | U6 | dashed scene axes ('Axis j i', 3×20) | unit6-ravi-v2/v5-prep/u6_grid_frames.py L113–167; re-laid by v6/j11_rebuild.py L115–123 | same | f326–1348 (j13) |
| 4 | U5–U6 | grid Z ruler (13 + 10 dashes) | kit/origin_grid.py `z_dashes` L425 | fixed count | with each grid |
| — | U3, U4 | none found (only a "bright dash" colour comment in purpose.py) | | | |

Not a dash pattern: Hadi's #30 "dotted/sprayed" house lines at 8:30 in Unit 6 are **solid lines thinner than a pixel** breaking up. That is FA-J26 (line-width floor at least 1.5 px), not this job.

## The fix (one object per dashed line, no per-frame keys)
`gn_screen_dash.py` → node group **SZ Screen Dash**. Each line is one object with one Geometry Nodes modifier:
- Line from the Start object to the End object (Hub empties or empties on the moving end).
- Resampled to 4096 points.
- Each point is projected through the live scene camera: Object Info Transform → Invert Matrix → Transform Point.
- s = on-screen arc length in px from Start. Segments behind the camera count 0.
- Dash where `(s − phase) mod (dash+gap) < dash`. The rest is deleted, and the dashes become round tubes with the original material.
- Lens follows the camera through a driver.
- `Trim` (0..1, 2 keys) hides the line from Start, so dashes vanish toward the tip as before.

Targets, taken from the current look:
- **Straight-line dashes: 50 px dash / 41 px gap.** This is the look at f1645, the first frame the Unit 5 dashes draw (51.5 / 42.0 px).
- **Dashed axes and ruler: 20 px / 16 px.** These are their current sizes: U5 landed 19.9 / 16.4, U6 f329 20.2 / 16.4.

## Proof (plain Python, no Blender, no scene opened)
`python3 proof.py [fd-u5.json] [fd-u6.json]` uses the dumped camera of every frame; result in `proof-result.json`.

```
U5 straight-line dashes  PASS f1645-1869 (57 frames) 13 lines | worst dev 5%, worst gap 42.9 px (limit 82) | CURRENT gap max 284.3 px
U5 landed dashed axes    PASS f3077-3236 (41)  6 half-axes   | worst dev 1%, worst gap 16.1 px (limit 32)  | CURRENT gap max 20.7 px
U6 dashed axis rods      PASS f329-1348 (256)  6 half-axes   | worst dev 1%, worst gap 16.1 px (limit 32)  | CURRENT gap max 24.9 px
OVERALL PASS   (criterion: interior dashes/gaps within ±25% of target, no gap > 2× target)
```

Caveats:
- The dumps are the baseline v7-land / v5g scenes (step 4 frames, camera-basis world). Camera-relative geometry is what matters, and FA-J2 kept it identical (≤6.5e-7). **Rerun proof.py on each apply-session dump** (v8b, v6) after the coordinate and camera fixes (FA-J3/J5/J25 move the lines and the camera).
- Axis geometry in the proof is through the grid origin along the grid axes, with L = median arrow length. This is approximate for U6 v6, where the axes go through the new common hub; rerun on the v6 dump.
- The GN group has **not yet been executed in Blender**. The slot was busy with the Unit 1 render, and an empty-scene check must not contend with it. `smoke_blender.py` (factory startup, empty scene, about 10 s) compares the GN output with dashmath in 3 camera views. Run it first in the apply session.

## Instructions for the unit apply sessions
1. Run `blender -b --factory-startup --python origin-grid/stability/dashes/smoke_blender.py`. Each view's interior GN dash lengths must be 50 ±12 px, and counts must match py_dashes ±2 (py counts only on-frame runs). If not, fix the group before step 2.
2. **Unit 5 (U5-APPLY):**
   - Delete every 'Dash | boat | NN' object (14 per straight shaft) and its keys.
   - For each straight shaft, create Start = empty at its tail Hub (FAR) and End = empty at its tip (parent to the head if the tip moves).
   - Call `make_dash_line('Dash | <boat>', start, end, sc.camera, 50, 41, 0, radius=<shaft radius>, material=<shaft material>, color=<shaft colour>)`.
   - Key object colour alpha with the old 4 keys: DASH_IN 0→1, DASH_OUT 1→0.
   - Replace the per-dash lag with `key_trim(ob, [(DASH_OUT0, 0), (DASH_OUT1, 1)])`. Dashes now vanish from FAR toward the tip.
   - Replace the 60 'Landed axis' rods with 6 half-axis objects. Start = O Hub, End = empty at O ± 1.5 L along world X/Y/Z, 20/16 px, phase = 8 px (gap centred on the hub as now), alpha keys as before.
3. **Unit 6 (v6 apply):**
   - Replace the 60 'Axis j i' rods with 6 half-axis objects through the hub they belong to (j11: common hub), 20/16 px, phase 8 px.
   - Keep the j13 alpha windows on the 6 objects, constant 0.36 while on.
4. **Grid Z ruler** (kit/origin_grid.py `z_dashes`): when the master grid asset (kit/grid_asset.py, Hadi 23:06) is built, make its Z ruler with `make_dash_line` at 20/16 px instead of fixed counts.
5. After the apply, dump the scene and rerun `proof.py` on the new dumps. PASS is required before the render session.
