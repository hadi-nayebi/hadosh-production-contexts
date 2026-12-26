# PIPE-UNIFY: how each video-agnostic part is made, Units 1–6

Request H119 (Hadi, Dec 24, 2026 23:33): every unit has to be made the same professional way. A unit made differently is a defect to redo, not a style.

This audit is read-only. It used the build scripts, the per-unit `work/project/production.json`, the render routes, `kit/`, REV-METHOD.md and GRID-METHOD.md. No Blender run, no renders.

## Headline: three different renderers

Each unit's `production.json` names its renderer route:

| Unit | Route | What it really is |
|---|---|---|
| 1 | `workshop` (`opening/workshop/render.py`) | **Native Cycles**: the full scene rendered by Blender |
| 2, 3, 4 | `tabletop` (`opening/film.py`) | A **custom C++ rasterizer** (`opening/fast/raster.cpp`) draws the moving actors over still Cycles workshop plates. Unit 4 uses full Cycles frames only from f1788. |
| 5, 6 | `export` (`unit-0x/export.py`) | The **custom `light` CPU renderer**, inherited from ChatGPT |

My earlier note said "Units 1–4 are Cycles". That was true only of Unit 1. Units 2–4 were also not rendered natively. The fast tray path was allowed under a look-match rule (render_preset.FAST_PATH_RULE), so the workshop looks the same. But it is still a second production method. It also shares `light`'s blind spots: it reads node colours/gains per object, and its frame reuse reads only F-curves. That means it cannot draw the linked grid asset (collection instances), and constraint-based fixes would reuse wrong frames.

## Table: part × unit → method (✗ = differs from the one professional method)

| Part | U1 | U2 | U3 | U4 | U5 | U6 | One professional method (source) |
|---|---|---|---|---|---|---|---|
| Renderer | Cycles ✓ | fast raster ✗ | fast raster ✗ | fast raster + Cycles ✗ | light ✗ | light ✗ | Native Cycles with `kit/render_preset.py` (Blender manual, Cycles) |
| Render frame-reuse key | F-curves only ✗ | ✗ | ✗ | ✗ | n/a (light) | n/a | Evaluated state from the depsgraph (API: `evaluated_get`, `matrix_world`) |
| Materials | node materials ✓ | ignored by raster ✗ | ✗ | ✗ | object colour only ✗ | ✗ | Node materials; Units 5–6 via `kit/light_to_cycles.py` shared `LightLook` |
| Workshop set | local copy ✗ | local copy ✗ | local copy ✗ | local copy ✗ | n/a (computer space) | n/a | Link `kit/workshop_set.blend` (manual: Link & Append). **No unit links it today.** |
| Encode | CRF14 veryfast t4 ✗ | ✗ | ✗ | ✗ | CRF15 fast ✗ | CRF15 fast ✗ | One encode: `kit/encode.py` (CRF15 medium yuv420p) |
| Audio build | build_audio_final ✗ | build_audio_u2v1 ✗ | clean-music build_units ✗ | ✗ | ✗ | ✗ | One library: `kit/audio.py`. **The method is already the same** (one music run, volume only); only the scripts differ. |
| Camera rig | sparse keys ✓ | ✓ | ✓ | ✓ | per-frame baked ✗ (RD-J5J9) | per-frame baked ✗ (c32_swing L.bake) | Track To on a target empty + pivot empty, sparse keys (manual) |
| Object placement | sparse keys ✓ | ✓ | hard-coded/baked anchors ✗ (RD-J20) | baked rod / card ✗ (RD-J16, J28, J30) | baked tails ✗ (RD-J4J12) | baked + re-key reframe ✗ (RD-J4J12, RD-J11) | Parenting to Hub empties, constraints, sparse keys |
| Camera-facing items | — | — | — | — | baked with the camera ✗ | "camera-tracked" baked ✗ | Damped Track / Track To, rotation only, world-fixed |
| Labels / cards | kit motion ✓ | kit labels ✓ | ✓ | ✓ | mesh-converted, baked ✗ | ✗ | Text objects from `kit/labels.py` |
| Fonts | merged Fraunces ✓ | ✓ | ✓ (applying) | ✓ (applying) | Oswald/Lora clean ✓ | ✓ | `kit/fonts` merged |
| Arrows | 2D flat (true 2D) ✓ | ✓ | kit rod+cone ✓ | ✓ | baked rays ✗ (RD-J4J12) | ✗ | `kit/arrows.py` 3D, parented to the hub |
| Grids | — | — | 38 line objects ✗ | 38 line objects ✗ | ~21k baked segments ✗ | baked ✗ | One linked `kit/assets/grid.blend` instance per hub (GRID-METHOD) |
| Dashed lines | — | — | none | none | fixed-count pieces ✗ | ✗ | FA-J32 Geometry Nodes, screen-constant (GRID-METHOD) |
| Min solid line width | — | — | — | — | not checked | baked 122k keys ✗ (RD-J26) | Driver from camera distance |
| Retime | key remap ✓ | key remap ✓ | key remap ✓ | ✓ | timewarp.py re-bake ✗ | c32_swing re-bake ✗ | Move keys (`kit/timing.remap`, Graph Editor / NLA) |
| Gate reader | F-curves only ✗ (all units, GATE-EVAL) | | | | | | Depsgraph-evaluated transforms |

Not counted as divergences, because they are environment or story choices, not video-agnostic parts: the world/background look (workshop vs computer space) and 2D vs 3D arrows.

Unverified: label-flight motion in Units 5–6. kit `motion` is used in Units 1–4; Units 5–6 flights come from the ChatGPT export, likely baked. RD-U5-LABELS and RD-U6-LABELS rebuild them with `kit/labels.fly_in`, which covers it.

## Count

- **Divergent parts: 15.**
- **Unit-level divergences: 52** (✗ cells, counting the gate reader once per unit).
- **Already carried by existing jobs:** CYCLES-U56, RD-J4J12, RD-J5J9, RD-J11, RD-J16, RD-J20, RD-J26, RD-J28, RD-J30, GATE-EVAL, KIT-GRID.
- **New jobs: 24**, all scheduled in jobs.json under H119, each with `method_source`, `est_min` and `depends`:
  - **Render:** NATIVE-BENCH (measure first), RENDER-STATE-EVAL, RD-U2-NATIVE, RD-U3-NATIVE, RD-U4-NATIVE.
  - **Workshop set:** RD-SET-U1, RD-SET-U2, RD-SET-U3, RD-SET-U4.
  - **Pipeline:** RD-ENC, RD-AUDIO.
  - **Camera:** RD-U6-CAM, RD-U5-FACING, RD-U6-FACING.
  - **Labels and timing:** RD-U5-LABELS, RD-U6-LABELS, RD-U5-TIME, RD-U6-TIME.
  - **Grids:** GRID-IN-U3, GRID-IN-U4, GRID-IN-U5, GRID-IN-U6.
  - **Dashes:** DASH-IN-U5, DASH-IN-U6.

## Order and risks

1. **NATIVE-BENCH first.** Native Cycles for Units 2–4 has an unmeasured render cost: the fast path exists because Cycles was slow on 1.5 cores. Unit 4 currently renders 1962 frames in 1438 s. Measure s/frame for native Cycles and present it with CYCLES-U56's numbers before committing render time.
2. **RENDER-STATE-EVAL and GATE-EVAL before any constraint-based redo is rendered or gated.** Otherwise the renderer and the gate both read stale F-curves.
3. **Grids in Units 3–4 depend on native Cycles.** The fast rasterizer cannot draw collection instances.
4. **Units 1–2 are locked originals.** RD-SET-U1/U2 and RD-U2-NATIVE save to new files only. Their pixel match is proven with `check_set` / `look_match`.
5. **RD-ENC changes encodes.** Future splices must join same-encode segments, or re-encode the join once.
