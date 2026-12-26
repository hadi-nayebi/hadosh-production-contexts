# Direction · What boats share · Unit 5 R4

Open `filmwork/unit5-build/Picture-05-GEN.blend` in Blender 4.3.2 after extracting the whole archive. Keep the folders together so Blender can find the shared meshes, typefaces and grid. The editable scene spans 3,236 frames at 30 fps. The review runs 1 minute 47.87 seconds and uses recording A.

## The opening and the reveal

The amber dot grows into the first workshop photograph. Twelve arrows rise from their printed positions and the photograph fades away. The view lowers from 34.46° to 18° as speed gains a vertical axis. The cutter separates from the houseboat. At about 18 seconds the second photograph fades in behind the thirteen arrows at a fixed scale. Its opacity peaks at 70% for just under half a second, then eases back to zero. The printed boat names disappear with the photograph. No additional flags or leaders follow the arrows.

The first grid fades out by frame 765, before the camera turns toward the mean direction. The two origins line up in this view at 35.26°. The tails move along the line of sight while the tips remain in place on screen. From frame 1085 the camera slowly opens a 118-pixel gap between the centers. At frame 1196 the camera begins a faster withdrawal. The gap reaches about 712 pixels by frame 1351. The distant grid is viewed from 18.54° above its plane.

From frame 1351 through 3236, every decoded picture matches R2. This preserves the bends, the boat drawings, the word study and the return to the labeled map that leads into Unit 6.

## Narration

Recording A has a replacement at about 1:00–1:06.

> In higher dimensions, they share a direction perpendicular to all three. Here, we magnify their differences.

The existing stereo bed continues underneath. The timing of all 5,058 AAC packets is unchanged. The 283 changed packets are confined to this cue. The previous A mix and both readings are included under `audio-work/voice`. The alternate B and C mixes retain their earlier narration.

The revised A mix is ready to use. To rebuild it offline in a working copy, install NumPy, SciPy and FFmpeg and run `python3 audio-work/voice/revise.py`. The script writes `audio-work/Unit-05A.m4a`. See `audio-work/voice/cue.json` for timing, levels and checksums.

## Editing and continuity

- `filmwork/unit5-build/spec/map.json` contains photograph landmarks in 800 × 450 coordinates, exposure windows, grid cues and callouts. Update the landmarks if a photograph changes. `filmwork/unit5-build/spec/camera.json` holds the camera path.
- `filmwork/opening05.py` controls the exposures, lift and reveal. `filmwork/build05.py` assembles the fleet and word study. `filmwork/map05.py` controls the bends and return lettering. `filmwork/hubgrid.py` draws the grid and dashed axes.
- `filmwork/concept_space.py` links the common origin and arrow meshes from `filmwork/sources/Concepts.blend`. Unit 5 introduces boatness. Unit 6 adds the house direction to this same space. `filmwork/concept-space.json` records the origin, common radius of 1.023 scene units, wide view and thirteen planned directions.
- The linked library is ready to use. `filmwork/library_build.py` extracts its six mesh profiles from the fleet source. Only run this script when deliberately replacing the shared library. Verify the new meshes and update the library digest in `filmwork/concept-space.json` wherever the library is used.
- `filmwork/audit.py` inspects the reopened scene. It checks the alignment of the arrow tips with both photographs, the fixed corners of the second image, the absence of added callouts, camera speeds, shaft attachments and grid timing. The saved results are in `filmwork/unit5-build/transforms.json`.

## Rebuild the review

Run these commands from a fresh extraction on Linux with Blender 4.3.2, Python 3.10 or later, NumPy, FFmpeg with libx264, FFprobe and flock. The two reference movies under `R2` supply the protected footage. The finishing script verifies their hashes.

```bash
sha256sum -c SHA256SUMS
bash filmwork/blenderjob unit5-build/Picture-05-GEN.blend -P relocate.py
bash filmwork/blenderjob -P build05.py
bash filmwork/blenderjob unit5-build/Picture-05-GEN.blend -P audit.py
bash filmwork/render_chunks.sh 5 1 1350
python3 filmwork/preserve.py filmwork handover05 --previous R2 --prefix-only
```

The result is `handover05/Unit-05-review.mp4`. This 1280 × 720 preview uses 960 × 540 Cycles renders with four samples and six poses per second. Each pose occupies five frames except for the one-frame final hold. The opening contributes 270 poses and the protected section contributes 378. A full-rate render is a separate production step.

The `checks` folder contains the decoded first and last pictures, cadence measurements, audio and video checks, and the preservation report. The report covers all 1,886 protected pictures, audio packet changes, random access across the join and a check for dark grid artifacts.

## Future picture edits beyond 45 seconds

To include changes to the later footage, start with a clean extraction and run the build and audit above. Then use these commands for a fresh render of the entire unit.

```bash
bash filmwork/render_chunks.sh 5
python3 filmwork/encode_draft.py 5 3236 5
python3 audio-work/mux.py solo --unit 5 --variant A -o Unit-05-review.mp4 filmwork/export/Picture-05.mp4
python3 filmwork/verify.py --frames 3236 --film Unit-05-review.mp4 --picture filmwork/export/Picture-05.mp4 --mix audio-work/Unit-05A.m4a
```
