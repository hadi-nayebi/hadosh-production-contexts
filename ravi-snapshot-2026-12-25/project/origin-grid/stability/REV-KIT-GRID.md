# REV-KIT-GRID — review of the stored grid asset (Dec 24, 2026 ~23:55 EST)

Reviewed: `kit/grid_asset.py`, `kit/GRID_ASSET.md`, `kit/assets/grid.blend` (927 KB), `kit/selftest_grid_asset.py`, `kit/assets/grid-selftest-hold.png`.
Ran: `python3 kit/selftest_grid_asset.py` → `SELFTEST PURE PASS` (one mesh 40,644 verts, 20 grids → 2,500 keys, 0 fails). Code/data only; no Blender.

## Verdict: SHORTCUT (redo RD-KIT-GRID). The storage method is right. The four look changes are not.

### Right (keep)
| Part | Verdict | Source |
|---|---|---|
| One library file, collections linked with `bpy.data.libraries.load(link=True)`, asserted linked, never appended | right | Blender 4.3 Manual, Link & Append; API `BlendDataLibraries.load` |
| One Collection Instance empty per occurrence, parented to its Hub, identity parent inverse, no rotation input; `place()` refuses a rotated or scaled hub; `from_spec()` refuses camera-derived or non-world axes and origins off the hub | right | Manual, Collection Instances / Duplication; standards "one coordinate system" |
| Per-vertex `fade`/`col` attributes + one emission material; per-instance `grid_alpha` read with Attribute node type Instancer; Backfacing used to drop a tube's far side | right | Manual, Shader nodes › Attribute (Instancer), Geometry › Backfacing |
| Old per-frame bake deleted with its actions and meshes (`remove_baked`) | right | GRID-METHOD.md §1–2 |

### Minor method flags (fold into the redo)
- Each ease is sampled as 6 LINEAR keys, so the pure-Python check matches Blender exactly. The professional form is 2 keys per ramp with Bézier ease handles (Manual, F-Curve interpolation & easing). The pure check can evaluate the Bézier instead.
- The same alpha envelope is keyed twice: on `grid_alpha` and again on object colour alpha, so the gate can see it. Two copies can drift. The gate's evaluated reader (`kit/eval_state.py`) already reads keyed custom properties, so keep one source: either a driver `color[3] = grid_alpha` or have the gate read `grid_alpha`.

### Look changes: unrequested, unresearched, and they break the shared grid look
GRID-METHOD.md covers storage and instancing only. None of the four changes below has a source or an ask from Hadi. The standard (Hadi 11:55): "SHARED by every grid: the look (fading XY grid + Z axis, same line style and pulse look, lines dissolve inside the frame)". The look he watched is the Unit 4 source grid (B037, f57–533).

1. **Open: whole grid grows from a 3% dot (uniform scale) instead of lines building outward from the centre.** Unit 4's source build has each line grow over 30 f, staggered by distance from the centre, about 55 f in total (origin-grid/RESEARCH.md §1). Scaling the whole instance also sweeps every line across world space while it opens, so the grid is not fixed in world space during the open (standards, grid stability 15:02–15:04). The 3%-dot grammar is for labels. **Right way:** keep the instance at full size. Add a per-vertex `reveal` attribute (normalised line-centre offset + distance along the line, matching the old stagger) and a per-occurrence `grid_reveal` value with 2 eased keys, read with the Attribute node (Instancer) and compared in the shader (Math Greater Than / Map Range → alpha mask). This reproduces the centre-out line build with one mesh and no geometry change. Source: Manual, Attribute node (Instancer); Math and Map Range nodes; this is a standard shader reveal/wipe mask.
2. **Z axis: a solid tapered tube instead of the dashed ruler (computer space) or the brass spindle with cone (workshop).** Environment rule (RESEARCH.md §3; standards 12:14 "solid/dashed chosen per scene"): one environment keeps one axis look. The asset only builds the `computer` constants and has no workshop variant, so GRID-IN-U3/U4 would mis-style the workshop. **Right way:** keep the Z axis out of the lines mesh, as variant collections in the same library: `GridZ_ruler` = FA-J32's Geometry Nodes dashed line (dashes constant on screen, Hadi 23:02) and `GridZ_spindle` = brass spindle + cone. Each occurrence links the variant its environment uses.
3. **Line width fixed in world units (0.003 × size half width) instead of fixed on screen; nothing enforces Hadi's 1.5 px minimum** (`min_px_report` exists but nothing calls it). Width at the grid centre, measured from the baseline frame dumps (35 mm lens, 1280 px wide; full width = 0.006 × size × 1244 / distance), before the edge taper:
   - Unit 4 suspended grid (L 1.29, camera 5.46–6.58 u): 1.76 → **1.46 px**
   - Unit 5 local grid (size 0.0404, camera 0.176–0.246 u): 1.71 → **1.23 px**
   - Unit 6 local grid (size 0.034–0.040, camera 0.143–0.195 u): **1.30**–2.11 px

   So held lines fall under 1.5 px in Units 4, 5 and 6, and grow when the camera moves close. The old look was a constant 1.5 px line and a 2.6 px principal axis. **Right way:** the same camera-distance method as FA-J32 and RD-J26. Store a Geometry Nodes group (`GridAsset | screen width`) in grid.blend. Each occurrence object carries that modifier: Collection Info (GridAsset) → per-point radius = target_px × distance(Active Camera, point) / focal_px, floored at 1.5 px, with the line taper multiplied in. It is still one linked asset and one object per grid, with no keys. Source: Manual, Geometry Nodes › Active Camera (4.1+), Object Info, Collection Info, Self Object, Set Curve Radius / Curve to Mesh.
   - **Note:** GN inside an instanced collection cannot see its instancer's transform. That is why the modifier sits on the occurrence object, not inside the collection. The same modifier inputs can carry `grid_alpha` and `grid_reveal`, which merges items 1 and 3 into one method.
4. **Overlaps no longer masked.** Removing the old per-frame screen-rect mask is right: it was camera-derived and baked. But the established rule that the grid is the lowest layer and never draws over an arrowhead or card (ORIGIN_GRID.md; RESEARCH.md "draw behind arrows, heads, dots and labels") is now lost. It matters in real scenes: heads below the plane (e.g. the Unit 4 houseboat) put grid lines in front of the head. **Right way:** layer with compositing, not geometry. A view layer "grid+background" and a view layer "foreground" (Film Transparent, grid collection excluded), joined with Alpha Over. Source: Manual, View Layers; Collection exclude/holdout per view layer; Compositor › Alpha Over. The extra grid layer is cheap, but measure its cost in the native-Cycles bench before committing.

### Also flagged
- **GRID-IN-U3:** Unit 3's tray grid is the workshop tabletop (the main origin), not a local-origin grid (RESEARCH.md §2: no fade, no ring). Linking the origin asset there would change a grid Hadi accepted as the table. The job owner has to confirm what that job replaces.
- **Exit:** old = thin + retract; new = alpha dissolve and scale to 0 one frame after it ends. A dissolve fits the standard's "smooth dissolve inside the frame". Keep it, but drop the scale snap: alpha already reaches 0.

## Jobs
- `KIT-GRID`: `method_verdict = shortcut`, source = this file.
- `RD-KIT-GRID` (build, scheduled, redo_of KIT-GRID): items 1–4 + minor flags, keeping the storage method. The GRID-IN-U3/4/5/6 jobs depend on it.
