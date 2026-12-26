# Direction · Unit 5 CPU preview

Open the Unit 5 scene in Blender 4.3.2 to edit the named actors, object color, opacity, camera, curves or typography. The review export uses this CPU pass for reproducible transparency and luminous edges. It reads the Blender camera and evaluated mesh poses at each requested frame.

## Check the renderer

From the Unit05 source directory, run the following on Linux with Blender 4.3.2, FFmpeg, g++ and the zlib development headers installed. The package compiles a machine-specific shared library in this folder on first use. Keep this directory writable.

```sh
blender --factory-startup -b -t 2 -Y --python-exit-code 1 -P light/validate.py
```

The test reads the two supplied PNGs, packs them into independent materials, and compares each full-frame exposure to its source pixels. It also checks a partially transparent overlap, scale and return, reversed actor order, the effect of bloom and a near-plane crossing. The color test uses the byte-depth sRGB PNGs supplied in the kit.

## Render a local frame

The following snippet runs in Blender Python with the Unit05 source directory on the Python path and the picture project loaded.

```python
import bpy
import light

scene = bpy.context.scene
render = light.Renderer(scene)
try:
    scene.frame_set(1)
    render.render("proof.png")
    scene.frame_set(2)
    next_frame_rgb24 = render.render()
finally:
    render.close()
```

Recreate the renderer after editing local mesh vertices, font text, curve shape, image data or topology. Object transforms, linear object color including opacity, camera projection and visibility update every frame. If changing custom properties by Python between evaluations, call `obj.update_tag()` and `bpy.context.view_layer.update()` before rendering.

## Light controls

| Property | Meaning |
|---|---|
| Object color | Linear red, green, blue and alpha. One color per object. |
| `flat` | Unlit mesh for lettering and diagram accents. Otherwise the mesh receives a soft directional and edge response. |
| `bloom` | Multiplier for light spread. Zero makes no halo. |
| `plate` | A four-vertex photo plane, bottom left first, counterclockwise. The first material has an image node named Exposure. Use white object color to preserve the photo. Both source prints are camera parallel and sit behind the geometry. |
| Camera `interior` | Mix from the inherited radial field at zero to the darker interior at one. |
| Camera `halo` | Strength of the amber field behind the separate light object. |

The renderer resolves four coverage samples per pixel and sorts visible surfaces by reciprocal camera depth at each sample. A translucent object's nearest surface contributes once to avoid a second outline at the back of its mesh. Separate a form into multiple objects if several layers must be visible through each other. The review renderer ignores arbitrary shader node networks, shadows and depth of field. F12 in native Cycles can therefore differ in background, shading, bloom, edge sampling and transparency. Use the same render path on both sides of a replacement.

Adapted from the R4 opening's native geometry pass. The source clocks, animation paths, shot composition, object decisions and scene organization remain in the Blender scene and authoring modules.
