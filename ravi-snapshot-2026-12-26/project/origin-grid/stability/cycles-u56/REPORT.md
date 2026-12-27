# CYCLES-U56 — Units 5–6 in Cycles: settings, conversion, 3-frame benchmark (Dec 24, 2026, 23:28–23:40 EST)

## 1. Settings
- **Units 1–4 Cycles preset** (`kit/render_preset.py`, the same as `unit4-ravi-v2/.../studio.py:99`): CYCLES, CPU,
  3 samples, no denoise, max_bounces 0, adaptive sampling off, transparent_max_bounces 5, 1280×720 / 30 fps,
  filter 1.15, Standard view, no motion blur or DOF, 2 threads.
- **Units 5–6 look today:** the `light` CPU rasterizer (`unit5-ravi-v1/work/project/light/raster.cpp`):
  - one linear RGBA colour per object, no shader nodes;
  - `flat` objects are unlit; others get the fixed-sun shading formula (raster.cpp lines 149–157);
  - screen-space radial background (`rad0`/`rad1`, mixed by camera `interior`; `halo` glow);
  - bloom from colour × alpha × `bloom`, box-blurred three ways and added at 0.18 / 0.115 / 0.080;
  - 2×2 coverage samples.
  - At all three test frames the U6 camera has interior 1.0, halo 0.0.

## 2. Conversion script: `kit/light_to_cycles.py` (`convert(scene)`)
- **One shared material** `LightLook` for every object. It reads Object Info Color/Alpha and Attribute(Object)
  `flat`/`bloom`. The shading formula is rebuilt in shader math as an Emission, mixed with Transparent by alpha.
- Photo plates get an image Emission material.
- The world rebuilds the radial field on Texture Coordinate > Window, with drivers from camera `interior`/`halo`.
- Bloom goes to a shader AOV, then three compositor Gaussian blurs. **Assumption:** blur size = 3σ, not calibrated.
- Then `render_preset.apply`.
- Sources: Blender 4.3 manual entries for Object Info, Attribute (Object), Emission/Transparent/Mix Shader,
  Texture Coordinate (Window), AOV Output, compositor Blur.

## 3. Benchmark (one Blender session, copy of `unit6-ravi-v2/v6/Direction-06-Ravi-v6.blend`, 2 threads)
- The copy still holds **11,269 objects (11,112 meshes)**, mostly baked grid segments. Peak RSS was 4.38 GB.

| Frame | light s | Cycles s | mean (look_match) | p99 | big % | mean abs RGB |
|---|---|---|---|---|---|---|
| 300 | 0.43 | 26.8 | 2.63 | 42 | 2.93 | 1.84 |
| 1500 | 0.10 | 13.5 | 3.25 | 39 | 4.95 | 2.42 |
| 1950 | 0.23 | 19.5 | 1.53 | 32 | 1.50 | 1.08 |

- **Time breakdown at f1500:** about 5 s syncing 11k objects, about 6 s for 3 samples, and the rest is frame
  change plus compositor.
- **Average 19.9 s/frame in the current object state.**
  - Unit 5: 3236 frames ≈ **17.9 h**.
  - Unit 6: 2346 frames ≈ **13.0 h**.
  - `light` today: about 0.25 s/frame, which is minutes per unit.
- **Unit 1 Cycles for comparison:** about 1–2 s/frame (`render-s1-u1/logs`).
- After the baked grids are removed, the sync share drops. The sampling share (6 s, transparent layers) is
  unmeasured for the lean state.

## 4. Look-match
- **Visually very close** (side_f0300/f1500/f1950.png: light | Cycles | diff ×4). Same background, colours,
  shading, labels and boats.
- It **fails** the strict `render_preset.LOOK_MATCH` thresholds (mean ≤ 1.5, p99 ≤ 12, big ≤ 0.5%):
  - Thin lines and line glows come out slightly brighter in Cycles. Mean RGB is +1 to +2 levels, which points to
    bloom blur size or strength.
  - Edge noise from 3 samples versus `light`'s 4 coverage samples.
  - One tiny stray object at the top right of f300 shows in Cycles but not in `light`. `light` skips
    near-zero-scale and alpha-0 objects; not yet identified.
  - Background border band differs by only 0.5–1.7 levels.
- **Not reproduced:** `light`'s "nearest surface of a translucent object counts once". Cycles shows back layers of
  closed translucent meshes.

## Files
- `kit/light_to_cycles.py`; `origin-grid/stability/cycles-u56/bench.py`, `compare.py`, `look-match.json`,
  `side_f*.png`, `out/` (light_*.png, cycles_*.png, bench.json)
