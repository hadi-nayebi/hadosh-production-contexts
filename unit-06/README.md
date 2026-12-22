# A step toward house

This 74-second shot continues the end of Inside the computer. Open Direction-06.blend in Blender 4.3.2. The twelve timeline markers run from B057 to B065. The text block START HERE lists the local word frames. All twelve homes, the two boats, the cruise ship, pointers, measurement windows and 35 mm camera are editable.

The close tips begin on the same lines as the last picture in Unit 5. The three windows change one at a time. Their illustrative readings suggest what a boat might be used for. The cruise ship is a comparison beside the map. The thirteen boat tips still define the mean. The camera arcs around the mint tip. In the side view, the short ivory step goes from the mean to the houseboat. Its gold copy slides to the common origin, settles, then grows in the same direction. A second camera move reveals twelve homes around their average.

| Local frame | What to inspect |
|---|---|
| 1 | Incoming camera and fleet |
| 266 | Houseboat cabin, cutter and three measurements |
| 685 | Price and the separation of two tips |
| 1150 | A home aboard |
| 1450 | Original step at the tip of boatness |
| 1600 | Two copies of the same displacement |
| 1710 | Length change after arrival |
| 1900 | House and houseboat in the same view |
| 2190 | Twelve individual house directions |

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
