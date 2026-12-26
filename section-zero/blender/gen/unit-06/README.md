# Direction · A different three

Unit 6 opens on the local boat map. Three rotating selectors change the displayed dimensions one at a time. The boats regroup by use. One move takes the viewer to the small step at the tip of boatness. A copy grows as it travels to the common origin. The last view looks along the house direction toward twelve examples.

## Open the scene

Open `filmwork/unit6-build/Picture-06-GEN.blend` in Blender 4.3.2. Keep the extracted directory together. The picture timeline has 2,346 frames at 30 fps and runs for 78.2 seconds. The companion review film uses the supplied 48 kHz stereo mix. The Blender scene itself is silent.

The timeline markers identify the major cues. Changes made directly in Blender can be saved as a separate version. A rebuild writes a new scene from the local specification. To make a persistent change, edit the following files under `filmwork` before rebuilding.

- `unit6-build/spec/entrance.json` records the incoming camera, lens, two origins, grid and thirteen tips. It is the evaluated final pose of Unit 5. The generator and checks need no external Unit 5 folder.
- `unit6-build/spec/map.json` sets the starting frame of each reel, the regrouping positions, colors, teaching accents, step, growth path and final spread. Each row of `copy` gives the frame, distance along the return path, perpendicular lift and length of the copy. `home_spread` contains twelve pairs of offsets in the plane perpendicular to the house direction. Keep their average at zero.
- `unit6-build/spec/camera.json` controls the orbit, target offset and lens. The first view is matched to the record above. The camera approaches the houseboat from frames 1317 to 1470. On the later pullback, a longer lens reduces the apparent difference between parallel arrows. The third coordinate of the camera is driven by the viewing distance and lens. The two directions differ by 4.35° in the model.
- `drums06.py`, `titles06.py` and `homes06.py` contain the rotating words, wire illustrations, leaders and house layout. `build06.py` joins these parts to the shared rig, linked grid and screen-space dashes. The boat grid leaves after frame 1348. A house grid belongs in the next unit.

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

The audit evaluates the reopened scene on every frame. It compares the entrance, checks shaft and cone attachments, verifies the drum sequence, tests for a reversal on the approach, and measures the projected lengths and angle during the comparison. It also checks that the house direction points up and right in the wide shot and that the final cluster is centered on the house direction. Results are in `filmwork/unit6-build/transforms.json`. The `checks` directory contains the decoded boundary frames and media verification records. The cumulative edit needs a separate playback check.
