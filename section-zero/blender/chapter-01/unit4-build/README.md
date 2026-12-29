# Unit 4 · A third dimension

Run commands from the chapter root in a working copy. The approved defaults cover local frames 1–1962, joined frames 8189–10150 at 30 fps. Add 8188 to a local frame number. B036–B048 are Blender timeline markers. The stereo mix follows the same cut.

## Edit and review a question mark flight

```sh
python3 studio.py inspect question
python3 studio.py edit question 286
```

The second command calculates the change without writing the control. Look for 34 local picture poses, 1569–1602, joined 9757–9790. The B040 exposure and flight endpoints must remain valid. To exercise the edit in the working copy and then roll it back, run the following without intervening edits.

```sh
python3 studio.py edit question 286 --apply
python3 studio.py --threads 2 preview question
python3 studio.py restore
python3 studio.py --threads 2 scenes --unit 4
```

The review window includes context on both sides. Missing or damaged cache entries can add work. Restore returns the source to its previous value. Use the chapter build command to refresh the master after restoring.

## Build an independent scene

For a source check outside the chapter cache, run this in a disposable working copy with Blender 4.3.2. The command writes the scene and its current exposure into a dedicated directory.

```sh
blender -b -t 2 --factory-startup --disable-autoexec --python-exit-code 1 \
  --python-expr "import sys; sys.path.insert(0, '.'); import map4; map4.generate('scratch/04.blend')"
```

The public call is `map4.generate(out_path, controls=None, exposure=None)`. Pass a dictionary such as `{'arc_top': 286.0}` for a temporary override. Omit `exposure` for a fresh capture. Only the chapter cache planner should supply an existing exposure after validating both its dependency key and content receipt. Each output directory has one `B040.png`.

## Control sources

The defaults in `controls.json` feed the generated native curves. The `question` edit has a precise cache rule in `inputs/controls.json`. For an unregistered control the planner conservatively invalidates the whole unit, including its photograph. Check both seams, screen clearances and photo consumers before narrowing a rule.

| Source | Default | Effect |
| --- | ---: | --- |
| `arc_top` | 294 | Crest y in 1280 × 720 camera coordinates. Decrease to raise the mark. |
| `lift_clearance` | 0.30 | Extra speedboat nameplate lift, with keys at 1, 40, 240 and 310. |
| `lift_height` | 1.30 | Suspended XY height at the end of its 128–190 rise. |
| `register_slot` | 0.974 | Local x of the fourth underline and the question mark landing. |
| `camera_pitch` | 18 | Pitch in degrees during the map view. The adjustment tapers at the seams. |
| `exit_start`, `exit_end` | 1842, 1861 | Shared scale and visibility exit of the thirteen nameplates. |
| `shutter` | 697 | Live exposure frame before the paper appears. |

`flight.py` projects the CRT glass and the register cell through the generated camera. It spaces the mark along a three-segment path and resolves depth, rotation and scale on each frame from the cue at 1563 through contact at 1603. Takeoff is 1568 and the crest is 1576. The reserved cell and the zero at 46 are checked at generation. Check glyph overlaps visually after any change to the camera, register or flight path.

## What the builder reads

`map4.py` uses the common `kit/build_unit.py` stage sequence. Shared render and sound stages read the unit specifications. Unit stages assemble these inputs.

- `spec/sets.json` names the workshop, dictionary and plane library objects. Their local owners carry shot-specific placement, animation and material assignments. The grid is generated from the shared grid asset.
- `assets/geometry.blend` and `assets/surfaces.blend` supply reusable geometry and materials. The builder rejects a unit bank containing a scene, camera, object, action or image. `spec/assets.json` defines membership, constraints and modifiers. `spec/layout.json` defines parenting, local transforms and set overrides. `spec/look.json` routes material slots and coordinate references.
- `spec/motion.json`, `labels.json`, `vectors.json`, `pigment.json`, `camera.json` and `optics.json` store calibrated Blender property curves by owner, data path and component. Each key contains frame, value and interpolation. C holds the value, L interpolates linearly, B adds left and right handle coordinates. Constant runs are reduced. Some calibrated paths retain dense keys to keep their exact evaluated values.
- `spec/rig.json` identifies the camera, opening seam, exit group and CRT shell. `assets/entry.json` stores the fixed exit alignment reference. No adjacent production scene is opened. The CRT shell switches off at 1950 and the camera and local hub are checked at 1961 and 1962.

## Exposure and verification

The film holds pose 696 at frame 697. The camera must expose the live scene at 697. The finder, shutter blades and print are temporarily excluded from camera and shadow rays. Capture uses 1280 × 720, eight samples, RGB. The renderer then restores all overrides and packs the new print. The scheduled paper image uses 17 distinct poses across local playback 711–795. Check the decoded RGB of the exposure, then the visible print in the film. PNG metadata can differ across machines.

For a parity audit, reopen the saved scene, compare evaluated native curves at every local frame, check the world transforms and visibility at critical frames, then compare fresh Cycles renders to the approved RGB hashes. The pose-cache profile uses 960 × 540 and four samples. Include both sides of changed intervals and a visible print frame. An unchanged flight must match all 36 poses from 1568 through 1603. A changed crest must keep both endpoints, the B040 exposure and every unrelated channel unchanged.
