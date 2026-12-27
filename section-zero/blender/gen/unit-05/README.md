# Direction · What boats share · Unit 5 R5

Open `filmwork/unit5-build/Picture-05-GEN.blend` in Blender 4.3.2 after extracting the whole archive. Keep the folders together so Blender can find the shared meshes, typefaces and grid. The editable scene spans 3,156 frames at 30 fps. The review runs 1 minute 45.20 seconds and uses recording A.

## The opening and the reveal

The amber dot grows into the first workshop photograph. Twelve arrows rise from their printed positions and the photograph fades away. As the first photograph fades, the view lowers from 34.46° to 18° between frames 220 and 266. The speed axis grows from frame 270 as the narration introduces speed. The cutter separates from the houseboat. At 15 seconds the second photograph fades in behind the thirteen arrows at a fixed scale. Its opacity peaks at 70% for just under half a second, then eases back to zero. The printed boat names disappear with the photograph. No additional flags or leaders follow the arrows.

The first grid fades out by frame 685, before the camera turns toward the mean direction. The two origins line up in this view at 35.26°. The tails move along the line of sight while the tips remain in place on screen. From frame 1005 the camera slowly opens a 118-pixel gap between the centers. At frame 1116 the camera begins a faster withdrawal. The gap reaches about 712 pixels by frame 1271. The distant grid is viewed from 18.54° above its plane.

The R5 edit removes 80 frames from the pause before speed. The first 215 pictures are identical to R4. From frame 386 onward the pictures match R4 starting at its frame 466. This preserves the second photograph, the distant origin reveal, the bends, the word study and the return to the labeled map that leads into Unit 6.

## Narration

Recording A retains this line at about 0:58–1:03.

> In higher dimensions, they share a direction perpendicular to all three. Here, we magnify their differences.

The pause between “direction” and “Then we gave speed” lasts about 1.1 seconds. The music crossfades over the edit. A total of 128,000 stereo sample frames have been removed, exactly 80 frames on the picture clock. The R5 mix retains 4,906 of its 4,933 AAC packets from the earlier mix. The alternative B and C mixes have the same duration as A.

The supplied R5 mixes are ready to use. To rebuild all three from the previous mixes in `audio-work/R4`, run `python3 audio-work/shorten.py`. Only if you also need to regenerate the earlier A mix, install SciPy and run `python3 audio-work/voice/revise.py` first. The voice cue file refers to that earlier timeline.

## Editing and continuity

- `filmwork/unit5-build/spec/map.json` contains photograph landmarks in 800 × 450 coordinates, exposure windows, grid cues and callouts. Update the landmarks if a photograph changes. `filmwork/unit5-build/spec/camera.json` holds the camera path.
- The source rig in the map and camera files retains R4 key times. The `timing_edit` record and `tighten_opening()` in `build05.py` convert that rig to the shorter editorial timeline. Keys after the camera lowers move 80 frames earlier. The Blender file, markers in `render.json`, exported transforms and film all use the final R5 clock.
- `filmwork/opening05.py` controls the exposures, lift and reveal. `filmwork/build05.py` assembles the fleet and word study. `filmwork/map05.py` controls the bends and return lettering. `filmwork/hubgrid.py` draws the grid and dashed axes.
- `filmwork/concept_space.py` links the common origin and arrow meshes from `filmwork/sources/Concepts.blend`. Unit 5 introduces boatness. Unit 6 adds the house direction to this same space. `filmwork/concept-space.json` records the origin, common radius of 1.023 scene units, wide view and thirteen planned directions.
- The linked library is ready to use. `filmwork/library_build.py` extracts its six mesh profiles from the fleet source. Only run this script when deliberately replacing the shared library. Verify the new meshes and update the library digest in `filmwork/concept-space.json` wherever the library is used.
- `filmwork/audit.py` inspects the reopened scene. It checks the alignment of the arrow tips with both photographs, the fixed corners of the second image, the absence of added callouts, camera speeds, shaft attachments and grid timing. The saved results are in `filmwork/unit5-build/transforms.json`.

## Rebuild the review

Run these commands from a fresh extraction on Linux with Blender 4.3.2, Python 3.10 or later, NumPy, FFmpeg with libx264, FFprobe and flock. The two reference movies under `R4` supply the protected footage. The finishing script verifies their hashes.

```bash
sha256sum -c SHA256SUMS
bash filmwork/blenderjob unit5-build/Picture-05-GEN.blend -P relocate.py
bash filmwork/blenderjob -P build05.py
bash filmwork/blenderjob unit5-build/Picture-05-GEN.blend -P audit.py
bash filmwork/render_chunks.sh 5 216 385
python3 filmwork/preserve.py filmwork handover05 --previous R4
```

The result is `handover05/Unit-05-review.mp4`. This 1280 × 720 preview uses 960 × 540 Cycles renders with four samples and six poses per second. Each pose occupies five frames except for the one-frame final hold. The revised interval contributes 34 poses and the protected sections contribute 598. A full-rate render is a separate production step.

The `checks` folder contains the decoded first and last pictures, cadence measurements, audio and video checks, and the preservation report. The report covers all 2,986 protected pictures, audio packet changes, random access across the join and a check for dark grid artifacts.

## Future picture edits outside the opening pause

To include changes to the later footage, start with a clean extraction and run the build and audit above. Then use these commands for a fresh render of the entire unit.

```bash
bash filmwork/render_chunks.sh 5
python3 filmwork/encode_draft.py 5 3156 5
python3 audio-work/mux.py solo --unit 5 --variant A -o Unit-05-review.mp4 filmwork/export/Picture-05.mp4
python3 filmwork/verify.py --frames 3156 --film Unit-05-review.mp4 --picture filmwork/export/Picture-05.mp4 --mix audio-work/Unit-05A.m4a
```
