# Direction 10 · Inside the word tree

Open **Word-Sphere-R3.blend** to edit the map. The **Word Sphere** collection can also be appended to another scene. Open **Inside-Out-R3.blend** in Blender 4.3.2 to scrub the independent, silent camera test. The inside shot uses the same camera survey and graph as the complete scene. Its 480-frame clock is for inspecting the turn and pullback alone.

## What the map represents

Five hundred word endpoints occupy one sphere. Every word follows a path from the common origin through its grammatical group and smaller families. The boat and house paths share the noun, idea and invention segments. Their local views pull the two paths apart. For a later word calculation select the complete word path once. Do not add the 3D drawing coordinates to calculate meaning.

The hand-built sample has nine grammatical groups. Five dominate the entrance into grammar space. The 313 main tips and 187 quieter ones share the same address system. The 775 trimmed arcs have no word identifiers. A branch can turn toward the center, divide again and stop short of the shell. Of the 647 full segments, 182 turn inward on the way to a more distant point.

The separate chart example displays 17 sets of three axes. Its word-by-axis matrix has rank 51. This is an illustrative map. No model weights were sampled. Local origins are copies used to change the scale and axes of the drawing. They leave the true shared origin in place. The straight chord and the bent route have identical endpoints.

## Build the editable tree and camera test

From this directory in a fresh checkout, use Node 18 or newer and Blender 4.3.2. The standalone paths also use the adjacent kit and camera spec folders.

```sh
node tree_r3.cjs --check
node tree_tests.cjs
node motion.cjs
node motion_test.cjs
blender -b --factory-startup --python-exit-code 1 -P tree_r3.py -- --save Word-Sphere-R3.blend --still Boat.png
blender -b --factory-startup --python-exit-code 1 -P outward.py -- --save Inside-Out-R3.blend --samples Camera
blender -b Inside-Out-R3.blend --python-exit-code 1 -P proof_movie.py -- PNG Inside-Out.mp4
```

The last step needs FFmpeg. It checks the complete decoded duration. An empty sequencer is allowed. A sound datablock or a strip in any scene stops the export. A short encode test sets `DIRECTION_CAMERA_TEST=1` for that command only and samples 15 pictures from across the motion. The two passes keep every other frame if the first takes longer than the available time budget. The editable camera retains all 480 frames. To revise the sample, change the word data or preferred directions in `tree_r3.cjs`, regenerate with `node tree_r3.cjs --write`, then repeat the checks. Reopen an appended rig with `tree_r3.Tree.from_root`. Each joint stores the same semantic identifier in the graph and scene.

## Complete scene

Work on a fresh copy of the private Unit 10 package. Keep the linked assets in their original relative locations. Add this folder as `filmwork/r3` and retain the sibling `filmwork/r2`, particularly `english.cjs`. Use separate output directories for every cut.

Run `node motion.cjs` and the tests first. For the silent layout, run `blender -b --factory-startup --python-exit-code 1 -P build_r3.py -- --survey`. This creates a 5,700-frame spatial survey at 30 fps. The release clock comes from the voice. Do not put a recording directly on the survey timeline.

The CI staging helper `stage_check.py` creates disposable copies from the earlier Unit 5 scene, the existing GEN grid generator and the original fonts. It uses the earlier yacht extraction and a test implementation of the two depth rulers. Its provenance record lists the exact differences. Do not distribute the CI copy as the final scene.

## Conform to the performance

Keep all recording inputs and generated review files outside the checkout. Use the approved 83-paragraph lock, nine original WAV files numbered 01 through 09 and their verified word timings. The audio tools require Python 3.10+, NumPy, FFmpeg and ffprobe. Local transcription can produce draft marks with `--model MODEL_DIR NEW_MARKS_DIR` in place of `--marks MARKS_DIR`. Inspect the actual performance for the invented words before signing off.

```sh
python3 -m unittest -v sound_r3_test test_prior
python3 sound_r3.py "$LOCK" "$TAKES" "$AUDIO" --marks "$MARKS"
node clock.cjs "$AUDIO/speech.json"
blender -b --factory-startup --python-exit-code 1 -P build_r3.py -- "$AUDIO"
blender -b Direction-10-R3.blend --python-exit-code 1 -P ../render10.py -- "$PICTURES" 1:
python3 review_r3.py "$PRIOR" "$PICTURES" "$AUDIO" "$REVIEW"
```

The unpacked mix and packed stereo strip use 48 kHz, with 1,600 sample frames per picture. For the scored review, use the authorized local score with the audio tool’s `--score` option. A short excerpt fails instead of looping. The joined review uses the actual five-second tail of the previous movie. A replacement previous cut requires its own trusted digest and matching entrance rail via `--prior-sha256` and `--prior-camera`. If that performance changes the duration, also pass `--prior-timing` with the matching measured `timing.json`. The assembly checks the decoded frame count and audio length, then takes the last 150 frames. Check the contact at the actual join before accepting the cut.

The silent survey checks the native lettering and frame boundaries. The recorded version additionally evaluates the five family contacts at their retimed subframes and checks the surrounding displayed pictures. The 17 numerical labels switch on exclusive frame boundaries so that stretching the last lines never stacks two counts.

## Review in motion

Inspect the English average collapsing to a point, the familiar grid and surface, the first lift and the return through that exact neighborhood. Check kayak, canoe and houseboat against the recorded word starts. Follow those same name objects back to the grid on the return. Keep the original white shaft and its accumulating labels visible until the origin. Check that only the house step joins before the grammar space. Three adjective steps come from the other side. The five steps share one displacement at the center. Then check the distant highlights, the continuous outward turn, the split at invention, the moving copies of the origin and the subtle radial comparison. Reopen the isolated saved file before testing a local edit. Check the joined review with sound at normal speed and again at phone size.
