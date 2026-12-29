# Direction · Unit 10 · Boat plus ness

This directory holds the R4 picture generator, Blender scene checks and emission renderer. Use the corresponding editable archive for the linked source scene, clocks, word data, audio and shared libraries. Keep its directory structure. A Blender user can edit the supplied R4 file directly.

| Edit | Source |
| --- | --- |
| Raised grid, aligned arrows and passage through the shell | `gen/opening.py` |
| Camera controls, rail spacing, suspension and label seats | `gen/rig.json`, `gen/ride.py` |
| Adjective and verb bearings, five displacements | `gen/ride.py` |
| Nine bundles, 500 terminal splines, orbit and local comparisons | `gen/root_geometry.py` |
| Align a working copy of R3 with the R4 cue clock | `gen/revise.py` |
| Validate the incoming pose, tips, voice timing and stereo mix | `gen/pair.py`, `verify_scene.py` |

## Inspect and render

In the extracted project directory, use Blender 4.3.2, Python 3.12 with NumPy, a Linux C++17 compiler and FFmpeg 7 with libx264. The picture covers 7,654 samples at 30 fps. Each picture spans 1,600 stereo samples at 48 kHz. Choose new output directories for a new build.

```bash
SCENE=filmwork/r3/Direction-10-R4.blend
blender -b --factory-startup --disable-autoexec "$SCENE" -t 2 --python-exit-code 1 -P verify_scene.py -- --edit-test --receipt check.json
blender -b --factory-startup --disable-autoexec "$SCENE" -t 2 --python-exit-code 1 -P fast/bake.py -- bake
python3 -B check_entrance.py bake
python3 -B check_motion.py bake
python3 -B check_labels.py bake --json labels.json
g++ -std=c++17 -O3 -ffast-math -march=native -o fast/film fast/render.cpp
PARALLEL=3 python3 -B fast/encode.py bake frames
```

The Blender export samples the linked geometry, camera, lettering, animated splines, colors and visibility. The emission renderer projects the tubes and composes them in linear light. The finished picture has a SHA-256 receipt. The archive includes the audio and assembly procedure.

## Reuse and review

Preserve the exit from the paired Unit 9. The first Unit 10 sample continues the same lens, velocity, active bearings and screen position. The entrance check excludes early tree tips. Watch the camera travel against the rail bands as each label settles. The motion check measures both wheels and projected distances in the moving frame, then checks that the five suffix heads are separate before they converge. The last section traces branches as the spoken examples return.

For a local edit, compare two full bakes with `python3 fast/impact.py old-bake new-bake`. A different object order, geometry or shared background requires a fresh render. For the same geometry, the report identifies intervals whose evaluated data changed. Compare the moving edit with both adjacent intervals and audition the sound across them. Retain the original assembly until the revised one passes the same checks.
