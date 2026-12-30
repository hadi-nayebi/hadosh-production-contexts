# The Concept Space camera

Run from the directory containing `build.py`. The camera module needs Blender 4.3.2 and the adjacent `motion` package. It has no runtime dependency on older scenes, pictures or comparison files.

## Editing the shot

`camera.build(scene)` generates the camera, its target and the native curves. One sensor stays horizontal at 36 mm, one perspective lens changes continuously, and the same clip planes apply from 0.0001 to 145 world units. Nothing reparents the camera. A Track To constraint eases out as the free orbit takes over. Quaternion signs are chosen in the same hemisphere to avoid long turns.

- Move the opening eye or target by editing a `framing` knot in `rail.json`. Columns hold chapter frame, value, interpolation, left handle duration and value offset, then right duration and offset. B denotes Bézier and L denotes linear. The first two axes of image shift use fractions of the sensor width.
- Reframe the fleet using `fleet`. The optical solve uses the houseboat step and copy progress owned by `motion`. It solves focal length, distance and sensor shift together, then transports the up direction and rolls onto the dwelling plane.
- Edit `sweep` to change the tilt and arc around house. The first column of `progress` gives chapter frames. The second is the phase of the orbit spline expressed in 30 Hz ticks beginning at one. The phase is only an interpolation coordinate. The clock in Blender stays untouched. Each `arc` row contains phase in seconds, turn fraction, depth, fraction toward the house hub, focal length and vertical shift in pixels.
- Edit `surface` to adjust the approach, sphere survey and withdrawal. The `flight` columns are frame, longitude, latitude, altitude, pitch, bank and lens. The two angular coordinates are radians and pitch and bank are degrees. The final move solves a logarithmic retreat under the specified screen anchors. The 35 mm reveal holds through frame 11,608.

The opening target and eye knots retain authored optical actions from the revised boat study. The fleet framing uses the revised landing design, the dwelling orbit uses its final timing, and the spherical arc follows the final approach and reveal controls. Only creative controls and time mappings travel with the source. Evaluated world matrices are measurements in the tests.

### Recording a Blender adjustment

Use the Graph Editor to adjust the value of an existing interior camera location, target location, lens or sensor shift knot. You may also adjust the height of a free Bézier tangent. Run this in Blender's console with the chapter source directory on Python's import path.

```python
import bpy, camera, json
edits = camera.capture(bpy.context.scene.camera)
print(json.dumps(edits, indent=2))
```

Save the resulting list under `rail` in the settings JSON used by `build.py`. Capture is relative to the source and returns all current supported differences. Keep the previous settings for undo. For an incremental update on the clean rig, `camera.apply(cam, edits)` returns the inclusive channel intervals touched by control or tangent changes. Redraw the affected frames and any dependent overlays, projections, geometric line widths and composite effects. Expand export ranges for codec dependencies. Audio timing stays fixed.

The importer validates the edits before changing any channel. Stale knots, a changed rig, retiming, extra channels and unsupported overrides are rejected. Edit the source directly for orientation, interpolation, tracking, sensor changes and endpoint values. Use the same `houseboat_tip` argument in build and capture for a variant of the measurement.

## The shared light treatment

`light.build(scene, grid)` runs once after object creation. Only the grid collection appears in the rear layer. The other collections form the foreground. The rear layer supplies the environment. Keep renderable objects out of the scene root. The late glow builds gradually from frame 8,358 to 8,453. The side glass magnifies the current composited view. Its strength changes between 11,132 and 11,222. It has no separate camera or image input.

Use `light.profile(scene)` after a seek for native Cycles proofs. It returns the resolution multiplier and sample count. Reduce double-size pictures once in RGB with Lanczos filtering. The CPU evaluator in `glass.cc` shares `glass.inc` with the Blender compositor, takes linear RGB before the display transform and needs single-precision FFTW 3. The two entry points expect 1,280 × 720 or 2,560 × 1,440 pixels respectively. Supply the current `Glare.mix` and the second input of the `Math` node as floats. The mask and transforms derive from these same controls for every frame.

## Reproduce the camera tests

```sh
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 \
  -P camera/verify.py -- /tmp/camera-test.json
```

This disposable scene tests every camera segment and quarter-frame, random seeks, the final hold, deliberately broken copies, edit capture, regeneration and undo. The world-reset test uses a stationary witness at the common origin. The sampled values and times apply only to this isolated rig. Reopen a generated production scene separately against the intake's `check_camera.py` without a reference flag. Check clipping, visibility, readable type and motion against the full scene and the rendered film independently.
