# Fixed-set render pass

The Blender scene owns the objects and all keyframes. This optional CPU pass accelerates the tabletop shots. It projects the evaluated Blender meshes into the same camera as the empty workshop rendered by Cycles. The sun direction, diffuse fill and material colors follow the workshop setup. Four samples per pixel resolve thin arrow edges and letter outlines. A projected shadow map places contact shadows on the tray.

The first call builds a local shared library in this folder. Rebuilding requires a writable folder, a Linux C++17 compiler named `g++`, zlib development headers and FFmpeg. Blender 4.3.2 supplies the Python modules. All scene objects remain editable and can be rendered directly in Cycles. The compiler and FFmpeg are needed only for this faster export path.

## Check the installation

From the directory containing `film.py`, run

```sh
blender -b --factory-startup --python-exit-code 1 -P fast/validate.py
```

The test checks motion, restoring a pose, hiding an object through its parent scale and handling a triangle that crosses the near clipping plane.

## Render from Blender Python

```py
import fast
actors = [o for o in scene.objects if o.get('lesson') == scene['unit'] and not o.get('background')]
renderer = fast.Renderer(scene, actors, bare_workshop_png, ground=.083)
scene.frame_set(frame)
renderer.render('proof.png')
rgb = renderer.render()
renderer.close()
```

Omit the output filename to obtain RGB24 bytes suitable for piping to FFmpeg. When the camera changes, call `renderer.background(path)` with that frame’s empty workshop before drawing its actors. A background can also be passed as RGB24 bytes. Its size must match the scene resolution.

The mesh cache stores topology, local vertex coordinates and material slot assignments. Recreate the renderer after changing a mesh, font body, material assignment or curve geometry. Object transforms, render visibility, camera projection and the studio material nodes update on each frame. Opaque faces receive flat shading. The backdrop is a color image with one planar shadow receiver, so it cannot occlude actors in front of the plane. Use native Cycles for moving surface geometry, transparency, custom materials, scenes that cross the tray rim or the camera move through the screen.

The tray dissolves use object alpha as a common control across the objects of one group. The accelerated pass renders the affected geometry twice, with and without that group, then mixes the result in linear light. In native Blender, the matching effect uses the compositor and two view layers. Keep their duplicate objects out of the accelerated render. Stagger independent fades so only one opacity is in flight at a time. Check both the print and its shadow on a frame inside the fade.

The transition to the plane in Unit 3 uses two complementary passes. The Crossfade node owns the blend weight. The first pass shows the paper and its shadows, the second shows the models and theirs. All other visible objects share the same pose in the two passes.

Each shutter stores one packed RGB exposure. A camera-parallel quad uses the entire picture with its original aspect ratio. The accelerated sampler supports a single print material per scene and a quad with corners ordered from bottom left counterclockwise. The supplied exposure.py builds this geometry. No animated footage is stored on the card.
