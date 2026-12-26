# A step toward house

This 78-second shot continues the last frame of Inside the computer. In Blender 4.3.2 open Direction-06.blend. Its ten markers run from B057 through B065 including B059.1. The START HERE text block lists word frames. The editable letters on the three drums rotate past fixed brass stops. The same thirteen tips regroup once per stop. The cruise ship is a comparison beside the map. The values illustrate a choice of measurements.

The camera moves from the end-on map to the side and in to the small houseboat displacement. The houseboat tip stays in close view during one continuous turn. Only the moving copy opens the view to the distant origin. It grows in transit, maintaining its bearing while the house shafts resolve around it. The last camera looks down the arithmetic mean of twelve house vectors. Local horizontal and vertical offsets represent floor area and age. Pins 00 and 02 are the nearby cabin and cottage.

| Local frame | What to inspect |
|---|---|
| 1 | Incoming fleet |
| 266 | Houseboat and cutter |
| 674 | Three rolling drums |
| 750, 800, 851 | Price, capacity and time aboard lock in turn |
| 1280 | Four directions of use |
| 1550 | Small step from the mean |
| 1685 | Copy in transit |
| 1800 | Growth during the return |
| 1950 | House and houseboat |
| 2320 | Local map of homes |

From the extracted project root, check the scene or render the comparison with sound.

```sh
blender --factory-startup -b -Y unit-06/Direction-06.blend --python-exit-code 1 -P unit-06/check.py
python3 render.py 6 step.mp4 --sound --start 1400 --end 1935
```

The production picture pass reads the actual saved geometry, object colors, alpha and camera. The command below repeats the four render blocks. It needs the shared Unit 5 renderer, fonts and geometry helpers. Keep the complete project together. To recreate a fresh editable scene, set OUT to a new directory and run the builder in a working copy. The builder does not import later hand edits.

```sh
python3 unit-06/film.py unit-06/Direction-06.blend new-picture.mp4
OUT=regenerated blender --factory-startup -b -Y --python-exit-code 1 -P unit-06/build.py
```

The production master supplies the finished stereo track. The pack_sound and assemble utilities are for editors supplying their own isolated audio and the previous cut. No isolated voice is required for a public render. See the main README for credits and licenses.
