# GRID-METHOD: how to build the grid and the dashed lines (research, Dec 24, 2026 23:20-23:40 EST)

Hadi's questions (H114, 23:20 and 23:22): what is the objectively correct way to build grid lines, was it researched,
and why does a scene hold 20,000+ pieces? Also: make the grid one stored asset that every unit links, and make
the dash count follow camera distance with no per-dash objects.

## 0. Honest answer: the old method was not researched

- `kit/origin_grid.py` `bake_objects` was written without checking Blender practice. It builds 10,728 objects per
  unit (38 lines x 280 pieces + ring + Z dashes), each with keyed alpha. It calls `frame_set` on every event frame and
  keys line widths in pixels. Unit 5 ended up with about 21k segment objects. That gave a 1.4 GB file, and the
  compressed v8 (47 MB) still loads to about 4.5 GB.
- **Why it was done that way (measured today):** Units 5-6 are not rendered by Cycles or EEVEE. They use a custom
  CPU rasterizer, `light` (`unit5-ravi-v1/work/project/light/__init__.py` + `raster.cpp`, about 465 lines, inherited
  from the ChatGPT units). Per object it reads only one RGBA colour and the world matrix. It has no per-vertex
  colour and no shader nodes, and it skips EMPTY objects, so collection instances are invisible to it. It also
  **reads mesh geometry once, when the renderer is created** (`Renderer.__init__`, `ev.to_mesh()`). The README says
  to "recreate after editing local mesh vertices… topology", and `build.py` creates the renderer once and then
  renders every frame.
  To get a soft fade with one colour per object, the old builder cut every line into 96 constant-alpha pieces.
  That's a workaround for a renderer limit, not a grid method.
- Units 1-4 render in Cycles (`kit/render_preset.py`: `engine='CYCLES'`, 3 samples). There the standard tools all work.

## 1. What Blender practice says (sources)

| Fact | Source |
|---|---|
| Linked duplicates share one mesh: "a new object with all of its data linked… Transform properties… still remain copies… so you still can rotate, scale, and move freely". Recommended "anywhere there is repetition". | Blender Manual, Duplication (docs.blender.org/manual/en/2.81/scene_layout/object/editing/duplication.html) |
| Link (not append) keeps a live reference: "changes made there will be reflected in the current file the next time it is reloaded". Link a collection with *Instance Collections*, and it comes in as "a single object that represents the entire collection", which *can* be transformed. Library Overrides allow "some level of editing/animating" on linked data. | Blender Manual 4.3 / 5.1, Link & Append (docs.blender.org/manual/sl/4.3/files/linked_libraries/link_append.html; docs.blender.org/manual/ar/latest/files/linked_libraries/link_append.html) |
| Practice: "I need it forty times in the scene and I need to move it: instance the collection"; "The asset will change and I want the improvements: link plus override." | CGI Academy Hub, linked libraries (cgiacademyhub.com/blog/librerias-enlazadas-library-overrides-blender) |
| **Per-instance values on a linked collection:** the shader Attribute node, type *Instancer*: "the attribute is looked up in the instancer particle system settings, followed by Geometry Node instance attributes… and finally in the instancer object". So a keyed custom property on each instance empty (e.g. `grid_alpha`) drives one shared material. Type *Geometry* reads per-vertex attributes (e.g. a `fade` float baked into the mesh). | Blender 4.3 Manual, Attribute Node (docs.blender.org/manual/it/4.3/render/shader_nodes/input/attribute.html; en/4.2) |
| The Color Attribute node exposes per-vertex colour and alpha to the material. | Blender Manual, Color Attribute Node (docs.blender.org/manual/en/dev/render/shader_nodes/input/vertex_color.html) |
| Lines as real geometry from edges: Wireframe modifier (edges → quads, thickness, vertex-group thickness), or Geometry Nodes Mesh to Curve → Curve to Mesh with a profile. | Blender 4.3 Manual, Wireframe Modifier (docs.blender.org/manual/zh-hant/4.3/modeling/modifiers/generate/wireframe.html); GN Mesh to Curve API (docs.blender.org/api/5.1/bpy.types.GeometryNodeMeshToCurve.html) |
| **Object count is what slows Blender:** a 17k-object scene, "per deleted object, X syncs the view layer with the full scene again"; a developer note says each object addition updates the whole scene, so it "became a pain at around 5000 and with more than 10K it was already impossible". Keyframes themselves are cheap data. | Blender Artists, Object Mode Performance p.8 (blenderartists.org/t/blender-object-mode-performance/1383784?page=8); Blender forum GSoC 2020 thread (forum.blender.org/t/gsoc-2020-faster-io-for-obj-stl-ply-feedback/13528/6); relaxmid.com/blender-animation-slow.html |
| Shader-only grids (procedural lines on a plane, `fwidth`/derivative antialiasing) give constant screen-width lines, but they alias or turn solid at grazing angles and in the distance. That suits a viewport floor, not a fading data grid. | "The Best Darn Grid Shader (Yet)" (readmedium.com/the-best-darn-grid-shader-yet-727f9278b9d8); deepraster.com/articles/derivatives-in-shaders-explained/ |
| Grease Pencil Dot Dash modifier: segment length/gap are user-set and keyframable. They're per stroke, not screen-adaptive. Line Art builds strokes from the camera. | Blender commit a2c5c2b406 "GPencil: Dot dash modifier"; 3e87d8a431 "Add LineArt modifier" (projects.blender.org archive) |

## 2. Recommendation: GRID (one stored, linked asset)

**Professional method (standard Blender):** one master grid mesh, built once and stored in its own library file
`kit/assets/grid.blend` inside a collection `GridAsset`:
- XY lines + principal axes + Z axis as **one mesh**, with ribbon quads (or edges + Wireframe), in unit size,
  hub at (0,0,0), world axes.
- The soft edge fade baked as a per-vertex float attribute `fade`, which the material reads with
  Attribute (Geometry).
- One emission material: colour x `fade` x Attribute(Instancer) `grid_alpha`.

Each unit scene **links** the collection (never appends or rebuilds). Each grid occurrence is one Collection
Instance empty, parented to its `Hub | …` (kit/film_frame.py). On that instance you change only:
- **location** = the hub;
- **uniform scale** = size;
- a keyed custom property **`grid_alpha`**, with sparse keys for appear / hold / pulses / leave.

That's 1 object per grid, about 5-10 keys per grid, and zero per-frame keys. No library override is needed,
because every per-occurrence value lives on the local instance empty. Editing the asset once updates every unit
on reload.

**What this needs in our pipeline (the honest blocker):** the `light` renderer used by Units 5-6 cannot draw this
as it stands. It skips instance empties, ignores materials and vertex attributes, and uses one colour per object.
There are two correct ways to remove that blocker:
1. **Extend `light` (small, recommended now):**
   - Iterate `depsgraph.object_instances`, the standard API that yields every instanced object with its world
     matrix and its instancer. This replaces `scene.objects`.
   - Read a per-vertex `fade` attribute into the vertex data and multiply it into alpha in `raster.cpp`.
   - Read the instancer's `grid_alpha` (or the object colour) as the per-instance alpha.
   - Update `light/validate.py` to prove it.

   That's about 30-60 lines of C++/Python. Cycles reads the same asset unchanged, so Units 1-4 and 5-6 share
   one grid.
2. **Move Units 5-6 to Cycles** like Units 1-4 (bigger: needs a look-match against the current units).

**Interim (what KIT-GRID wrote):** `kit/grid_asset.py` uses 16 brightness bands x linked meshes, about 74 objects
per occurrence. That fits today's `light` renderer and is 145x fewer objects than the bake, but it is still a
workaround. It is **not** the stored-asset method Hadi asked for: it's built per scene, not linked from a library.
Use it only if the `light` change can't land before the Unit 5/6 apply sessions.

## 3. Recommendation: DASHED LINES (count adapts to camera, no per-dash objects)

Options compared:

| Option | Dash count follows camera | No per-dash objects | Works in `light` today | Works in Cycles |
|---|---|---|---|---|
| a. Fixed dash objects (current) | no: gaps grew 42→284 px | no | yes | yes |
| b. FA-J32 Geometry Nodes, screen-projected dashes, one object per line | yes | yes | **NO**: `light` freezes geometry at frame 1 (mesh read once in `Renderer.__init__`) | yes |
| c. Shader dashes: material computes dash phase from distance along the line divided by on-screen length (camera distance via Object Info / Camera Data) | yes | yes | no (no shaders) | yes, cheapest, no geometry change per frame |
| d. Grease Pencil Dot Dash / Line Art | no: dash/gap are per-stroke values, not screen-adaptive (keyframable only) | yes | no | needs GP render path |
| e. Freestyle dashed strokes | dash pattern in image space (screen-constant by design) | yes | no | yes, but a slow extra render pass and a different line look |

- **FA-J32 flag (critical):** its README and smoke test never mention the renderer. In `light` the GN modifier is
  evaluated once, when the renderer is created, so its dashes would stay frozen at frame 1's camera for the whole
  render. That's the same constant-count fault, hidden. It must not be applied as "fixed" in Units 5-6 without a
  renderer change.
- **Recommended:**
  - In `light`, add one property `dynamic=True`: for those few objects, re-read `to_mesh()` and re-upload the
    geometry every frame. That's a few lines in `__init__.py` plus a `geometry_update` entry in `raster.cpp`.
    Then FA-J32's GN line (option b) is correct as written: screen-constant dash/gap, more dashes as the camera
    nears, one object per line, no keys. Its math is already proven in plain Python (worst gap 42.9 px vs 284 px).
  - For Cycles units, option c (shader dashes) is the lighter standard alternative, but b also works there
    unchanged. Keep one method film-wide: **b + `dynamic` in `light`**.

## 4. Benchmark

- **Not run.** The Blender lock stayed busy (Unit 1 crop render + Unit 4 apply) through a 120 s bounded wait, and
  MemAvailable was 1.37 GB. Per the rules, no queueing or loop.
- The script is ready: `/tmp/gm/bench.py`, copied to `origin-grid/stability/grid-method-bench.py`. It builds the
  recommended asset as one 38-line ribbon mesh with a `fade` attribute, an Instancer `grid_alpha` material and
  20 collection instances with sparse keys over 3000 frames. It prints vertex/object counts, build time,
  frame_set time, peak RSS and file size.
- Comparison point already measured: the baked method gave 10,728 objects per unit, a 1.4 GB file and 4.5 GB loaded.
- Expected for the recommended method (to confirm): 21 objects, about 15k vertices, a file under 5 MB.
- Run it at the next free slot:
  `flock -w 300 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b --factory-startup -t 2 -P origin-grid/stability/grid-method-bench.py`
