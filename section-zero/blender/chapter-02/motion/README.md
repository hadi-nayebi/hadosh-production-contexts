# Chapter 2 bearings

The scene owns 46 named bearings. Each has one persistent cone and one straight shaft. Thirteen boat and twelve dwelling bearings also have an articulated shaft. Their cubic controls follow the neck of the same cone. A bearing can be visible as a point while its shaft retracts. The standalone sphere points live in the stage registry.

## Editing

- `measurements.json` owns the selected boat positions, local and shared hubs, the scores for the two readings of the dwellings, the copy progress, the sphere frame, the final bearings and the distant origin. The six entries in a dwelling record are era, size, wood, example material, brick and stone.
- `fleet.json` contains the native drawing gestures and two cubic poses for each boat. Control points are relative to the local hub. The neck adjusts to the current tip direction.
- `events.json` sets the moving origin, bend, projection, grouping gestures and dilation. The grouping clock maps design seconds to final chapter frames once. The original speech pauses are included.
- The four `*_style.json` files group the animated dimensions, exposure and linear-light color by the identity of the bearing. A `$C` reference identifies a reusable control within its own file. The modes `hold`, `line` and `ease` take frame and value pairs. For `curve` each knot contains the frame, value, left handle value and right handle value. Each handle sits one third of the way to its adjacent knot in time. Colors are RGBA. The x and z scales of a cone are its radius and length in world units before any event multiplier. The sphere uses its own radius for normalization.
- `tracks()` constructs fresh bearings. The camera uses the same selected houseboat and normalized copy progress. Set `copy_scale` in the build settings to change the size of the travelling step locally. The envelope takes effect at 4460 and ends after 4699. The measured tip, final shared landing and all other bearings stay fixed.

All evaluated keys and Blender actions are derived. Rebuild affected tracks after any measurement, timing or profile change. Recheck the camera, child geometry, captions and leader lines against changes to the anchors. A widened global head profile also changes the derived crowd profile. Freshly generated actions do not preserve unrecorded viewport modifications.

## Checks

Run `python motion/verify.py` with NumPy to exercise the full authored model and one reversible copy edit. In Blender 4.3.2 run the following command against a generated scene.

```sh
blender -b --factory-startup --disable-autoexec -t 2 Chapter-2.blend --python-exit-code 1 -P motion/check_exit.py
```

The check examines geometry and visibility, all frames of both bends, all three old joins including fractional frames and the full terminal hold. Append `-- --all-frames` to examine each frame of the chapter. Append `-- --negative` for a deliberate failure simulating a visible terminal opal. The historical exit fixture is used only by this test. `pilot_checks.json` records the exact scene hash for its sample. Run the check again after a revision.

The corrected coincident palace arrow shares green with castle until the wood coordinate separates the two. The original drawing colors remain independent. The English cone is fitted to the short first segment of its growth. Its shaft now meets the neck directly, removing the historical extension inside the cone. These adjustments can change a pixel comparison against the historical reference.

## Revision 2 teaching controls

The primary bearings retain their names. The twelve measured dwelling examples and their mean form the housing group. The traveled wood step stays a separate calculation. Use the four-point curve in `_house_turn` for the local corner.

At the fleet hold, `../normal.py` trims the thirteen coincident curve starts to the end of the first cubic. One dashed mesh takes their place and the construction reverses during departure. Change the caption, tip names and timing there. For the lifted families edit `../families.json`. The evaluator in `../families.py` builds each curve in the local grid and holds the three pairs into the comparison. The two maps inside the sphere use the same turn function and head profile. Their directions, menu of three labels each and the wood score adjustment live in `../context_maps.py`.

Run these checks from the chapter root in a disposable copy.

```sh
blender -b -t 1 --factory-startup --disable-autoexec Chapter-2.blend --python-exit-code 1 -P proof/review_maps.py -- ../map-trial.json
blender -b -t 1 --factory-startup --disable-autoexec Chapter-2.blend --python-exit-code 1 -P motion/check_exit.py
```
