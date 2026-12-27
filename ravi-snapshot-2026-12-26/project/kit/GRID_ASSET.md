# kit/grid_asset.py — one stored, linked origin grid

**Storage method:** `origin-grid/stability/GRID-METHOD.md` §2 (Blender Manual: Link & Append; Attribute node; linked duplication). **Look:** restored to the Unit 4 B037 grid per `origin-grid/stability/REV-KIT-GRID.md` (job RD-KIT-GRID, Dec 25 2026). **Renderer:** Cycles.

> Hadi, Dec 24 23:06: "create one object with all its grid line and axes as one object that you can carry and define it in multiple different location rather than recreating a grid line for every occasion from scratch … only adjusting what needs to be adjusted like its absolute location or its absolute relative size"

`origin_grid.bake_objects` (10,728 keyed objects per unit) is retired.

## The library — `kit/assets/grid.blend` (built once by `ga.build_library()`)
| ID | What | Method (source) |
|---|---|---|
| Collection **GridAsset** | ONE edge-polyline mesh `GridAsset \| lines`: 36 lines + 2 principal axes, unit size, hub at 0, world axes. Point attributes `fade`, `principal`, `col`, `col_build`, `reveal`, `wtarget`, `taper`. No Z axis inside. | attributes on geometry, read by the shader's Attribute (Geometry) node |
| Node group **GridAsset \| screen width** | Collection Info → Realize → Mesh to Curve → Set Curve Radius (= ½·max(1.5 px, wtarget·taper)·depth/focal_px/own scale) → Curve to Mesh (6-sided circle) → Set Material. Depth from the camera object (Object Info, Relative); own scale from Self Object + Object Info (Original); lens driven from the camera data. | Blender 4.3 release notes (Grease Pencil): screen-space thickness is now done with a GN modifier using camera data; Curve to Mesh scales the profile by point radius (manual 4.2); Object Info Original/Relative (manual 4.2). Same pattern as FA-J32 dashes / RD-J26. |
| Node group **SZ Screen Dash** | FA-J32 dashed line, stored here for the computer-space Z ruler | `origin-grid/stability/dashes/gn_screen_dash.py` |
| Collection **GridZ_spindle** | workshop Z axis: brass rod (r .009, length 2.38 at L 1.29) + cone; its material grows it by object-space height from `grid_reveal` and ramps the brass colours | origin-grid RESEARCH.md §1; Texture Coordinate (Object) mask |
| Collection **GridRing** | pulse ring (own instance per occurrence; radius keys unchanged) | as KIT-GRID |
| Materials | `GridAsset \| emission`: colour = mix(col_build, col, smoothstep(grid_reveal, 30/54..1)); alpha = fade × mix(base line, base principal) × `grid_alpha` × reveal mask (Map Range of grid_reveal − reveal over a 1.5-frame soft front) × front-facing. Also `GridZ \| ruler`, `GridZ \| brass`, `GridRing \| emission`. | Attribute node type **Instancer** reads instance attributes, then the instancer object, and falls back to Object mode when the object is not instanced (Blender manual, Attribute node), so one material serves the GN grid object, ring/spindle instances and ruler objects. |

To change the look, edit `grid_asset.py` and rebuild the library; every unit picks it up on reload. Never edit grids inside a unit.

## In a unit (inside its ONE apply session)
```python
import sys; sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import grid_asset as ga, film_frame as ff
ga.remove_baked()                                  # old per-frame grid objects, actions, meshes
linked = ga.link_asset()                           # LINK, never append (collections, node groups, ruler material)
hub = ff.hub('local O', location=O)                # one Hub per origin the story needs
occ = ga.Occurrence('u5-local-1', 'local O', O, size=L, appear=1744, leave=2224, pulses=[1760], level=.8,
                    env='computer', reason='narration: local space is the subject from "bend them at the local origin"')
ga.place(occ, hub, linked, scene.camera)           # grid object on the Hub (+ Z variant, + ring if pulses)
ga.setup_layers(scene, background_colls=('Workshop set',))   # grid under subjects (render cost: speed test)
```
NOTE: the API changed from KIT-GRID (`link_asset()` returns a dict; `place()` takes the camera). Old unit scripts (e.g. `unit6-ravi-v2/v6/j13b_grid_asset.py`, already on an older API) must be updated by their unit lane.

Per occurrence `Origin grid | <name>` (empty mesh + `Grid screen width` modifier; identity parent inverse; no rotation; **scale = size, constant, never keyed**):
- `grid_alpha`: **2 Bézier keys in (6 f rise), 2 out (alpha dissolve, no scale snap)**; handles flat at ⅓ of the gap = smoothstep, mirrored exactly by `ga.interp_ease`.
- `grid_reveal`: open clock, 2 linear keys 0 → 1 over `open_len` (default 54 f = the Unit 4 build: each line grows centre-out over 30 f after a lag of round(10·|offset|); principal axes over 39 f). The per-line ease and stagger live in the `reveal` point attribute, so the build matches the source within 1 frame (pure test).
- `color[3]` of every grid object is a **driver** = its occurrence's `grid_alpha` (one keyed source).
- Z axis: `env='workshop'` → one `GridZ_spindle` instance (scale = size; `grid_alpha`/`grid_reveal` copied by driver). `env='computer'` → two FA-J32 dash objects Hub → end empty (+Z weight .95, −Z weight .57); end height driven from `grid_reveal` (grows over the first 30 f to 1.10 / 0.95 × size); dash 20 px / gap 16 px constant on screen; tube radius driven from camera↔hub distance for 1.8 px.
- `ga.from_spec(sp, hub, point)` converts an `origin_grid.Spec` (env, z_axis carried) and refuses camera-derived/moving or non-world axes and an origin off its hub.

## Axes window (U4-KIT-GRID-AXES, Dec 26 2026 — Unit 4 NE-1)
Optional per grid entry (`sets.grid.instance` or `sets.grids[k]`): `"axes": {"leave": F, "exit": "shrink", "exit_len": 14, "reason": "..."}`.
The grid's two principal (axis) lines then get their own lifetime: `place()` makes a second object
`Origin grid | <name> | axes` on the same hub from the SAME linked master (mesh, GN width group, material) — one master
asset, only per-object properties differ: the grid object gets `grid_base_principal = 0`, the axes object
`grid_base_line = 0`. The axes build with the grid's open clock (identical picture until the grid's exit), hold at
level, and leave by shrink: their `grid_reveal` runs back from full to 0 over `exit_len`, so each axis retracts into the
hub along the per-point ease it grew with. No library or material change. Absent `axes`: one object, keys and
properties exactly as before (proof: work/u4-kit-grid-axes/test_axes_option.py against the pre-change kit, plus
selftest_grid_asset.py and test_arrow_layer.py). Limits: the two axes share one object, so they leave together and
cannot pulse separately (per-axis emphasis goes on their tags); about double the GN line geometry while both objects
exist (render cost belongs to the speed test); `Occurrence.drawn_alpha` is the pure picture with or without axes.

## Layering (grid below arrows, heads, cards)
`ga.setup_layers(scene, background_colls)`: view layer **grid+background** (background collections + `Origin grid`, Environment pass on) under view layer **foreground** (`Origin grid` excluded; background collections set to Holdout so depth occlusion stays right). Film Transparent; compositor Env → Alpha Over (grid+background) → Alpha Over (foreground) → the existing chain. Sources: Blender manual View Layers (per-collection Exclude/Holdout), Passes (Environment pass with transparent film), Compositor Alpha Over; artisticrender.com view-layer stacking. **Render cost is not measured here; it belongs to the speed test.**

## Verify in plain Python (before Blender)
`python3 kit/selftest_grid_asset.py`: origin == hub, world axes, constant scale every frame (20 grids × 3000 f); 4 alpha keys + 2 reveal keys per grid; Bézier(⅓ flat handles) == smoothstep (max err < 1e-6); drawn width ≥ 1.5 px at all REV-KIT-GRID cases (U4 suspended, U5 local, U6 local), principal 2.6 px at the centre; reveal centre-out on every line and within 1 frame of `origin_grid.state`; Z ends.

## Gate spec (motion_audit) — changed
`dict(name='Origin grid | <occ>', kind='named', arrows=...)` — origin/axes from the object; **scale is constant = size from the first frame** (no grow), so `scale_min` passes for the whole event; use **`grid_reveal ≥ 1`** (or alpha) for the hold window. Colour alpha = `grid_alpha` via the driver; `alpha_min` = 0.9 × level unchanged.

## Self-test in Blender (admitted session only; never self-queue on the lock)
Commands in the header of `kit/selftest_grid_asset.py`: builds the library, links it into an empty scene, places 20 grids (both Z variants), checks evaluated values per frame, probes the GN tube radius at near and far camera against the formula, renders two 320×180 Cycles frames, writes `setup_layers`, saves; then a fresh-load memory check.

## Known differences from the Unit 4 source (for Hadi's eye, not silent)
- Width floor: non-principal lines are 1.5 px everywhere (the source tapered them thinner toward the oval edge; Hadi's 1.5 px floor wins). Ends still dissolve through `fade`.
- Exit: alpha dissolve only (REV-KIT-GRID: drop the scale snap); the source's exit colour dim and line retract are not reproduced.
- Ring: thickness thinning and the cream peak colour change are not reproduced (ring unchanged from KIT-GRID).

## Review findings (REV-KIT-GRID, Dec 24 2026)
- Grid look is shared and must not change silently (REV-KIT-GRID, Dec 24, 2026 23:55): a storage/method rebuild of the grid keeps the established look Hadi watched (Unit 4 B037): lines build outward from the centre (shader reveal mask, not scaling the instance), Z axis per environment (computer = dashed ruler via FA-J32 GN, workshop = brass spindle + cone), lines constant on screen (1.5 px line / 2.6 px principal, never under 1.5 px; GN screen-width modifier on the occurrence object), grid drawn below arrows/heads/cards (view layers + Alpha Over). Any look change needs a cited reason and goes to Hadi in a watched version. Detail: origin-grid/stability/REV-KIT-GRID.md.
