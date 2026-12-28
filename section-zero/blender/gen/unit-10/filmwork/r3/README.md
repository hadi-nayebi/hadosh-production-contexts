# Direction 10 · Inside the word tree

Open **Word-Sphere-R3.blend** to edit the map. The **Word Sphere** collection can also be appended to another scene. Open **Inside-Out-R3.blend** in Blender 4.3.2 to scrub the independent, silent camera test. The inside shot uses the same camera survey and graph as the complete scene. Its 480-frame clock is for inspecting the turn and pullback alone.

## What the map represents

Five hundred word endpoints occupy one sphere. Every word follows a path from the common origin through its grammatical group and smaller families. The boat and house paths share the noun, idea and invention segments. Their local views pull the two paths apart. For a later word calculation select the complete word path once. Do not add the 3D drawing coordinates to calculate meaning.

The hand-built sample has nine grammatical groups. Five dominate the entrance into grammar space. The 313 main tips and 187 quieter ones share the same address system. The 775 trimmed arcs have no word identifiers. A branch can turn toward the center, divide again and stop short of the shell. Of the 647 full segments, 184 turn inward on the way to a more distant point.

Every one of the 13 incoming English arrows and all 13 boats has a named endpoint in the wide shot. In the complete scene, select an earlier shaft and follow the `d10_word_tip` custom property to its Blender object. These are native object references and survive relocation. Twelve background words were exchanged to complete the sample. The remaining 488 words and all 147 origins kept their coordinates. The boat and house labels sit outside the turn of the route.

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

The last step needs FFmpeg. It checks the complete decoded duration. An empty sequencer is allowed. A sound datablock or a strip in any scene stops the export. A short encode test sets `DIRECTION_CAMERA_TEST=1` for that command only and samples 15 pictures from across the motion. The two passes keep every other frame if the first takes longer than the available time budget. The editable camera retains all 480 frames. To revise the sample, change the word data or preferred directions in `tree_r3.cjs`, regenerate with `node tree_r3.cjs --write`, then repeat the checks. The seating rows assign locations. `linkExamples` wires the four reassigned slots to the actual word families. Update the verified `TREE_BLOB` in `stage_local.py` after reviewing a new atlas. Reopen an appended rig with `tree_r3.Tree.from_root`. Each joint stores the same semantic identifier in the graph and scene.

## Complete scene

### Set up a local copy

Use the original Word-Sphere Blender ZIP for the linked assets. It predates the revised opening. The archive lists 45 dependencies but contains 44. Staging reads the missing `filmwork/hubgrid.py` from this checkout only when its SHA-256 matches the original manifest. `Stage.json` records its source. A mismatched helper or any other missing asset stops the build. The checkout supplies both `filmwork/r2` and `filmwork/r3`. The second folder depends on the first for the English camera. The standalone tree ZIP and a portable scene ZIP cannot supply these inputs.

From the checkout's `filmwork/r3` directory on Linux, set `ARCHIVE` to the original ZIP and `STAGE` to a fresh path outside the checkout. Use Python 3.11 or newer, Node 18+ and Blender 4.3.2. The build also needs NumPy, FFmpeg and ffprobe. Put Blender 4.3.2 first on PATH and confirm it with `blender --version`. Use a local Linux filesystem with hard-link support for the cache.

```sh
set -eu
umask 077
unset DIRECTION_TEST_MIX DIRECTION_TEST_CLOCK
python3 stage_local.py "$ARCHIVE" "$STAGE"
cd "$STAGE/filmwork/r3"
```

Check `Stage.json` in the staging directory for the original hash, 45 verified dependencies, the geometry result, available disk space and missing tools. If Node was unavailable, run the four Node commands above after installing it. The older top-level project scripts represent an earlier cut. Run the current tools from the staged `filmwork/r3` directory. Use a fresh stage for each revision.

Run `node motion.cjs` and the tests first. For the silent layout, run `blender -b --factory-startup --python-exit-code 1 -P build_r3.py -- --survey`. This creates a 5,700-frame spatial survey at 30 fps. The release clock comes from the voice. Do not put a recording directly on the survey timeline.

The CI staging helper `stage_check.py` builds a disposable copy using the earlier Unit 5 scene, the GEN grid generator and the original fonts. The workflow supplies `D10_RULER` from the archived FA-J32 implementation at commit `574d099f0c80793a8a020815979237fd72937711` and verifies its hash. Running the helper without this environment variable uses a development substitute. All 109 yacht coordinates are compared to the original outlines. Two source versions still differ from the delivery manifest, the yacht extractor and the ruler. For the finished edit, keep the package's own links. Do not distribute a survey as the final scene.

## First listening copy

Use a fresh working copy. Set absolute paths for the original script JSON in `LOCK`, the folder of mono WAVs numbered 01 through 09 in `TAKES`, the model cache in `CACHE` and a fresh private output folder in `WORK`. Keep the recordings and all results outside version control. The alignment tool uses Python 3.12 with NumPy, FFmpeg, ffprobe and the CPU builds of torch and torchaudio 2.7.1. Only the checkpoint fetch needs network access.

```sh
set -eu
node tree_r3.cjs --check
node tree_tests.cjs
node motion.cjs
node motion_test.cjs
python3 auto_marks.py fetch "$CACHE"
python3 auto_marks.py align "$LOCK" "$TAKES" "$WORK/marks" --cache "$CACHE"
python3 preview_sound.py "$WORK/audio" --lock "$LOCK" --takes "$TAKES" --marks "$WORK/marks"
node clock.cjs "$WORK/audio/speech.json"
blender -b --factory-startup --python-exit-code 1 -P build_r3.py -- "$WORK/audio"
blender -b Direction-10-R3-Voice-Review.blend --python-exit-code 1 -P preview_movie.py -- "$WORK/audio" "$WORK/first-look" --cache "$WORK/review-cache" --landmarks
blender -b Direction-10-R3-Voice-Review.blend --python-exit-code 1 -P preview_movie.py -- "$WORK/audio" "$WORK/playback" --cache "$WORK/review-cache"
```

The first render command stops after sampling 24 moments on the recorded clock. Inspect `first-look/Camera.png` at phone width per image, then open the numbered originals from the cache. `Camera.json` gives the exact source frame, playback time, check values and storage estimate for this pass. Use the same device and settings for the next command to reuse all 24 frames. For 1280 × 720 at 30 camera samples per second, specify `--step 1 --size 100 --samples 4` on both invocations with a separate cache. The movie output is `playback/Direction-10-R3-Review.mp4`. The default preview samples the camera 15 times per second at 768 × 432 and delivers 30 fps with the full 48 kHz voice. There is no extra lead-in from the previous unit. Assess the turn, widen and family contacts. Listen to the uncertain words and take edges in `marks/review.json`. Check `audio/sources.json` for continuous phrases kept together because there was no safe place to insert a hold. Automatic suggestions remain separate from verified mark files. Rebuild in a fresh copy once they have been checked.

The alignment pass checks all nine WAV headers and declared audio lengths before loading its model. The cache binds its pictures to the Blender file, packed mix, libraries, fonts, clock, renderer and device. Add `--limit 30` to stop after 30 new pictures. Repeat the same command without the limit to continue. Use a fresh cache for a changed edit or device. The default is CPU. On a compatible NVIDIA system choose `--device OPTIX` or `--device CUDA` from the first launch. These settings apply to the current process only. Keep the cache and output on the same disk when possible.

Tests with a synthetic signal use disposable, unretained scenes. The short turn and bend tests examine different sections of the same saved performance.

## Conform to the performance

Keep all recording inputs and generated review files outside the checkout. Use the approved 83-paragraph lock, nine original WAV files numbered 01 through 09 and their verified word timings. The audio tools require Python 3.11+, NumPy, FFmpeg and ffprobe. Local transcription can produce draft marks with `--model MODEL_DIR NEW_MARKS_DIR` in place of `--marks MARKS_DIR`. Inspect the actual performance for the invented words before signing off.

```sh
python3 -m unittest -v sound_r3_test test_scoreclock test_prior test_auto_marks
python3 sound_r3.py "$LOCK" "$TAKES" "$AUDIO" --marks "$MARKS"
node clock.cjs "$AUDIO/speech.json"
blender -b --factory-startup --python-exit-code 1 -P build_r3.py -- "$AUDIO"
blender -b Direction-10-R3.blend --python-exit-code 1 -P preview_movie.py -- "$AUDIO" "$WORK/full-check" --cache "$WORK/master-cache" --step 1 --size 100 --samples 4
python3 review_r3.py "$PRIOR" "$WORK/master-cache/pictures" "$AUDIO" "$REVIEW"
```

Use the full-size PNGs for the verified standalone and joined assembly. When using the workstation cache, the assembler checks the audio, timing, camera cadence, resolution and each picture digest against its render record. The intermediate MP4 under `full-check` is a timing check. To sample individual frames separately, use `../render10.py` with a fresh folder and explicit frame numbers. Never place trial renders in an existing checked sequence.

The unpacked mix and packed stereo strip use 48 kHz, with 1,600 sample frames per picture. For the scored review, use the authorized local score with the audio tool’s `--score` option. A short excerpt fails instead of looping. The joined review uses the actual five-second tail of the previous movie. A replacement previous cut requires its own trusted digest and matching entrance rail via `--prior-sha256` and `--prior-camera`. If that performance changes the duration, also pass `--prior-timing` with the matching measured `timing.json`. For every scored replacement give both `sound_r3.py` and `review_r3.py` the same `--prior-timing "$TIMING09" --prior-exit "$EXIT09"` files. Pass the replacement `exit.json` as `--prior-exit "$EXIT09"` after the argument to `build_r3.py` for a registered replacement. The build compares the next optical matrix, 35 mm lens, sensor fit, stepped position on screen, common origin and 13 English endpoints against picture one. A changed final rail requires re-registering the entrance before rendering. The assembly checks the decoded frame count and audio length, then takes the last 150 frames. Check the contact at the actual join before accepting the cut.

The five contact poses, the design, plan and story group, the three noun examples, the three adjectives and their new endings use the printed word positions in the approved text. This keeps their reveals tied to pronunciation when the reading speeds up. During the comparison with the straight chord, the original amber markers indicate the bends in order from the center out.

The silent survey checks the native lettering and frame boundaries. The recorded version additionally evaluates the five family contacts at their retimed subframes and checks the surrounding displayed pictures. The 17 numerical labels switch on exclusive frame boundaries so that stretching the last lines never stacks two counts.

## Portable edit

After building the checked full scene, keep the editable file, linked libraries, fonts and packed stereo together. This command requires the original 45 dependencies to match their production hashes. It verifies a relocated copy of the ZIP before accepting it. Extract to a fresh folder and open the scene named in `Edit.json`. The archive contains the Blender edit and its linked assets. Keep the matching source revision and input masters separately for rebuilding.

```sh
blender -b Direction-10-R3.blend --python-exit-code 1 -P portable_scene.py -- "$WORK/Direction-10-R3-Edit.zip"
```

## Review in motion

Inspect the English average collapsing to a point, the familiar grid and surface, the first lift and the return through that exact neighborhood. Check kayak, canoe and houseboat against the recorded word starts. Follow those same name objects back to the grid on the return. Keep the original white shaft and its accumulating labels visible until the origin. Check that only the house step joins before the grammar space. Three adjective steps come from the other side. The five steps share one displacement at the center. During the widening, the white cylinder, local markers and tree pivots must touch at all four joints. Check the distant highlights, the continuous outward turn, the split at invention, the moving copies of the origin and the subtle radial comparison. Reopen the isolated saved file before testing a local edit. Check the joined review with sound at normal speed and again at phone size. The wide camera is checked throughout the final orbit and again at 13 saved poses, including the closest pass.
