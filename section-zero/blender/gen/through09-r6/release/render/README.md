# Unit 9 camera renderer

This helper reads the editable Blender scene and its linked libraries. Keep the supplied filmwork folder intact. Run it on Linux with Blender 4.3.2, Bash, GNU C++17 with OpenMP, and FFmpeg with libx264. The first run compiles a local shared object in this writable folder for the current CPU. When changing machines, run `bash compile.sh` again.

## Render

Run from this folder. Set `scene` to the actual location of the editable picture. The first two commands use the same three poses for a direct comparison. Native renders are Cycles PNGs. The video command takes the first and last Blender frames, both inclusive. Use a fresh video filename and fresh still prefixes to preserve prior renders.

```bash
scene="/path/to/filmwork/unit9-final/Picture-09-GEN.blend"
PREFIX="$PWD/check/raster-" bash run09.sh "$scene" stills 750 1130 1368
PREFIX="$PWD/check/cycles-" bash run09.sh "$scene" native 750 1130 1368
bash run09.sh "$scene" film 1366 1371 "$PWD/sequence-test.mp4"
```

Use a larger frame interval to render a longer section. The output is a silent 1280 × 720 H.264 video at 30 fps with BT.709 color and 4:2:0 sampling. The helper disables sequencer sound for this process only. It never saves the open Blender file. Use the production sound master in the assembly step.

## Verify

The optional comparison requires Python 3 with Pillow and NumPy. Review the PNGs at full size, especially the tips, crossings, word spacing and faint grid lines. The numeric report supplements that inspection.

```bash
python3 compare09.py check/raster- check/cycles- 750 1130 1368
```

The recorded checks in `calibration09.json` identify their two input scenes by SHA-256. They document development tests on the original picture and a revised globe. Repeat these checks after changing the scene.

## Scope

Blender evaluates the active camera, linked geometry, object colors, transforms, drivers, shape keys and curves. The CPU renderer projects those meshes through the evaluated camera and resolves transparency at eight subpixel depths per pixel. The grid uses its vertex attributes. Hairline packets use the scene's emission mix against the fixed dark color. Straight cylinders in static hairline packets use a projected silhouette optimization. The arrowheads use their mesh triangles.

This renderer is specific to Unit 9's perspective camera, Standard view, radial world, emission materials and single view layer. Fog Glow uses a calibrated six-scale approximation. Sampling, light spread and some subpixel overlaps can differ from Cycles. For changes to shaders, world, compositor, clipping, unsupported geometry or output dimensions, use Blender's own renderer and repeat the comparisons before adapting this helper.
