# Direction · Unit 8 · The concept sphere

The same Blender stage carries the opening bearings, sphere, flight over the contour map and the reveal of the common direction. The unit runs for 2,763 pictures at 30 fps. The composition targets 1280 × 720 and the sound has 1,600 stereo sample frames per picture.

## What the code does

| Layer | Where to edit |
| --- | --- |
| Inbound common-space geometry and type | `filmwork/kit/entrance08.py` and `seam.py` |
| World frame, shared meshes, material and clock helpers | `filmwork/kit/space08.py` |
| Staged directions, point field and persistent spherical shell | `filmwork/kit/sphere08.py` |
| Contour bands, ink and curved letterforms | `filmwork/kit/cartography08.py` |
| World-space name cards, camera rails and canoe recollection | `filmwork/kit/view08.py` |
| Rising columns and matching steps | `filmwork/kit/lessons08.py` |
| Fixed tips, depth, perpendicular axes, live inset and language directions | `filmwork/kit/reveal08.py` |
| Editable site positions, word pairs, timing and camera knots | `filmwork/unit8-build/spec/map.json` and `camera.json` |
| Assembly and rendering | `filmwork/build08.py`, `filmwork/render08.py` and `run.py` |
| Geometry, timing and relocation checks | `filmwork/check08.py`, `edit_test.py`, `verify.py` and `continuity.py` |

The chart defines a smooth scalar field in angular coordinates. Its values choose the ink and tint. All contour vertices share a constant radius. Each primary print and its local origin share the same angular coordinates. Branches grow relative to that origin. A step family has one three-dimensional displacement for all its examples. The longer comparison arrows scale that vector uniformly. These are teaching illustrations of a shared direction.

## Using the source

This branch carries the Unit 8 code and editable picture settings. The matching standalone production archive provides the linked Blender library, original opening kit, fonts, photo, scene, measured timing, approved script and audio. Start with a copy of that archive and apply changes at matching paths. Keep the directory layout intact. The source tree by itself cannot reproduce the sound or the linked assets.

Run with Blender 4.3.2, FFmpeg and Python 3.11 or later from the folder containing this file.

```sh
python3 verify.py
python3 run.py audit
python3 run.py handoff
blender -b --factory-startup --disable-autoexec filmwork/unit8-final/Picture-08-GEN.blend --python-exit-code 1 -P seam.py -- filmwork/unit8-build/spec/B079.json
python3 run.py render shots 1 1331 1460 1799 2000 2096 2502 2763
python3 run.py edit-test disposable
```

The archive's saved scene is ready to inspect. To regenerate, work in a separate copy. Building writes the generated scene and its render manifest. Export a new handoff after changes. Keep each edit in a fresh render directory. The renderer rejects a directory whose build fingerprint differs.

```sh
python3 run.py build
python3 run.py audit
python3 run.py export
python3 guide.py
python3 run.py render frames 1:2763
python3 run.py encode frames review.mp4
```

Picture settings use design seconds. `guide.json` holds the design anchors and `timing.json` supplies measured word times. The scene stores the resolved clock and mode frames. The first frame is time zero. Frame numbers in the render command are one-based and ranges include both endpoints.

The entrance uses the evaluated Unit 7 B079 camera, concepts, labels, origin glow and 28 faint rays. The export supplies the evaluated final camera, both origins, thirteen concepts, mean direction, neighboring directions and boat identity for B083. A standalone check cannot certify a joined film.

