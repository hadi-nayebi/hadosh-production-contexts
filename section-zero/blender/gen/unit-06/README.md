# Direction · A different three

Unit 6 opens on the local boat map. Three rotating selectors change the displayed dimensions one at a time. The boats regroup by use. One move takes the viewer to the small step at the tip of boatness. A copy grows as it travels to the common origin. The last view looks along the house direction at twelve homes in a flat plane. Floor area increases to the right. Age increases upward. The third dimension stays hidden.

## Open the scene

Open `filmwork/unit6-build/Picture-06-GEN.blend` in Blender 4.3.2. Keep the extracted directory together. The picture timeline has 2,346 frames at 30 fps and runs for 78.2 seconds. The companion review film uses the supplied 48 kHz stereo mix. The Blender scene itself is silent.

The timeline markers identify the major cues. Changes made directly in Blender can be saved as a separate version. A rebuild writes a new scene from the local specification. To make a persistent change, edit the following files under `filmwork` before rebuilding.

- `unit6-build/spec/entrance.json` records the incoming camera, lens, two origins, grid and thirteen tips. It is the evaluated final pose of Unit 5. The generator and checks need no external Unit 5 folder.
- `unit6-build/spec/map.json` sets the reel timing, group colors, labels, arrow positions and both grid windows. The price, capacity and time aboard reels sit above the positive X, Y and Z ends. Each reel changes only its own coordinate. The camera holds still during the changes. The cutter and houseboat separate as they take on different combinations of these three properties.
- `unit6-build/spec/camera.json` controls the optical axis, shot size and framing. `camera06.py` maps the magnified local step onto its global direction during one approach. The camera stays on the same side of the origin, with a fixed viewing direction during the return. The two directions are 4.35° apart in the scene and appear 60° apart on screen at the common origin.
- `build06.py` reads each `copy` row as frame, travel from the boat center, perpendicular lift and length. Keep the lift at zero. The tail rides the full boatness line while the arrow grows. The camera uses the same eased fraction of the return. A change to the travel curve should also update `path()` in `camera06.py`.
- `drums06.py` builds the three rotating selectors. `titles06.py` places the labels, leaders and wire boats. `homes06.py` builds the final two-axis plane at the average tip. `home_spread` contains twelve pairs of floor-area and age offsets. Keep their mean at zero and the first and third examples close. Their materials can differ in the next lesson.
- The linked boat grid uses the scene XY basis. The final grid uses the house map’s own local XY basis. Its normal follows the house mean, so the final camera sees the plane squarely. The grid and tips share the same center and no Z axis appears.

The editable fleet library is `sources/fleet06.blend`. It contains the retained original artwork. The optional `extract06.py` can regenerate that library from the checksum-matched v6 scene. A new library can serialize differently. Check the regenerated artwork and update the library digest in `map.json` before use.

## Rebuild the review

Use a clean extraction with Blender 4.3.2, Python 3.10 or later, FFmpeg, ffprobe and flock available. From its top directory, run the following.

```bash
sha256sum -c SHA256SUMS
bash filmwork/blenderjob -P build06.py
bash filmwork/blenderjob unit6-build/Picture-06-GEN.blend -P audit.py
bash filmwork/render_chunks.sh 6
python3 filmwork/encode_draft.py 6 2346 5
python3 audio-work/mux.py solo --unit 6 -o Unit-06-review.mp4 filmwork/export/Picture-06.mp4
python3 filmwork/verify.py --frames 2346 --film Unit-06-review.mp4 --picture filmwork/export/Picture-06.mp4 --mix audio-work/Unit-06.m4a
```

The renderer resumes an interrupted build using the same scene hash. Use an empty render directory for a changed source. There are 470 four-sample Cycles pictures at 960 × 540. The encoder holds them at six poses per second on a 30 fps timeline, trims the last hold and exports a 1280 × 720 review. Full production frames must be rendered separately after review.

## Checks

The audit reopens the scene and checks every frame. It compares the cut against the recorded entrance, checks attachment to each hub, tests the fixed camera and independent coordinate updates, and verifies that the close approach never retreats. It measures the copy’s distance from the boatness shaft and checks the true and projected angles separately. It also checks the end camera, flatness of all twelve house tips, shared center and two-dimensional spread. Results are in `filmwork/unit6-build/transforms.json`. The cumulative edit needs a separate playback check.
