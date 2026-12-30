# Rendering Concept Space

## Render from the saved scene

Use Linux x86-64 with Blender 4.3.2, NumPy, GNU C++17 with OpenMP, the FFTW 3 single-precision runtime (`libfftw3f.so.3`) and FFmpeg 7.1.6 with libx264. Run these commands in the chapter directory. Choose a fresh destination for each review.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PAINT_THREADS=2
blender -b --factory-startup --disable-autoexec -t 1 Chapter-2.blend \
  --python-exit-code 1 -P project.py -- \
  --frames 11608 1250 2400 10000 11160 11608 2400 10000 \
  --output proof --receipt review.json
blender -b --factory-startup --disable-autoexec -t 1 Chapter-2.blend \
  --python-exit-code 1 -P project.py -- \
  --range 2780 2840 --film passage.mp4 --receipt passage.json
```

Frame numbers start at one. Both endpoints of a range are included. The output folder contains five-digit PNG names. Repeated poses overwrite the individual PNG and retain each measurement in the receipt. Each record stores the SHA-256 of the top-down RGB bytes, frame number, render seconds and cumulative seconds. Compare the RGB hashes at repeated frames. A range can also write a silent MP4 directly, with no intermediate image files. Individual outputs replace their destination only after successful generation. The receipt appears after the entire request. Keep partial exports out of an accepted cache.

In Blender Python, create `p = project.Projector(bpy.context.scene)` once for a loaded file. `p.raster(frame)` returns a 720 × 1280 × 3 RGB8 array. Call `.copy()` to retain the array across seeks. Create a new projector whenever the scene or its resources change. Treat an untracked change as a full invalidation. Track the source scene, upstream settings and media, Blender and compiler versions, flags, and the following files for render identity.

* `project.py` reads Blender's dependency graph and the evaluated perspective camera for each requested time. Only static geometry and input textures are reused. The 4.3.2 triangle reader verifies the stride and endpoints of Blender's packed corner array before making a private index copy. Other Blender builds fall back to ordinary copying and require fresh qualification.
* `paint.cc` clips triangles to both camera planes, interpolates attributes in perspective, and resolves eight separate samples per pixel with depth-sorted transparency. Both Blender view layers use the same camera. The grid forms the rear layer. Local grids remain in the foreground. Dashes, curves, lettering, shape keys and ray meshes come from evaluated geometry.
* `camera/glass.cc` and `camera/glass.inc` evaluate glow and the live magnification of the current camera image in linear RGB. Native controls in `light.py` drive the same effects. Glass frames use 2,560 × 1,440 then a single RGB Lanczos reduction. The rest render directly at 1,280 × 720.
* `project.py` compiles a temporary library with `g++ -std=c++17 -O3 -fopenmp -fPIC -shared paint.cc camera/glass.cc -l:libfftw3f.so.3`. The display transform is Standard sRGB, exposure zero and gamma one. The viewing encoder uses 30 fps, BT.709 conversion, YUV 4:2:0, libx264 fast at CRF 14 with one encoder thread. Encoded RGB differs from the lossless frame hashes.

## Review and limits

Use the native Cycles proof settings in `light.profile(scene)` for independent checks. This renderer implements the production's emission materials. It reads the approved print textures, animated object colors, memory mix controls, ray material slots, point tints, chart attributes and exposure values. It mirrors fixed shader formulas in code, including the sky gradient, speedboat mask, contour line calculation and grid response. New shader structures, altered fixed node constants, arbitrary lighting, motion blur and changes to the display transform require updating and requalifying this implementation. A name match alone cannot validate a changed material.

Initial review exposed a stale grid when seeking directly to the last frame. Visibility now comes from the evaluated object in each layer. The corrected build returned identical RGB at repeated random seeks to 2,400, 10,000 and 11,608. The optimized geometry reader and the earlier copy path agreed for the twelve requests in the pilot. A five-frame test across 4,180–4,184 reloaded the same RGB from each PNG. Its MP4 had five frames at 30 fps, 1280 × 720, BT.709.

On an AMD EPYC 9V74 with GNU C++ 14.2, a 14-frame timing probe using one Blender thread and two raster threads took 11.66 seconds including 2.28 seconds to initialize the renderer. The eleven dense probes from 9,600 through 10,640 had a median of 0.763 seconds per picture. The clock excludes launching Blender and opening the file. These figures came from a shared CPU and a development build. Measure the current scene before budgeting a new export.

The compressed viewing reference and Cycles proofs have different sample patterns. Check text weight, fine ray coverage, glow, memory mask edges, grid density, the sphere’s printed surface and both sides of every change. Results on selected poses do not establish whole-film fidelity. Keep frame differences and audio verification separate. See `sound/README.md` for the continuous mix.
