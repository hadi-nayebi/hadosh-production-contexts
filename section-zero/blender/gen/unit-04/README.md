# Direction · A third dimension

The fourth camera starts on frame 8,189 of the joined film. Subtract 8,188 from a joined frame to find it in the unit. Its 1,962 frames run for 65.4 seconds at 30 fps. Open the extracted editor package in Blender 4.3.2. Use `filmwork/Direction-01-04.blend` to play the synchronized film and `filmwork/unit4-build/Picture-04-GEN.blend` to work on a shot.

## Shot controls

- Frame 1 inherits the previous camera, hub, lettering and twelve visible cone tips. The incoming cones measure from their base. Compare the tips in world coordinates to avoid a jump at the edit.
- The speed axis rises as the camera settles at eight degrees. The shared origin follows the grid off the tray. The number tile grows from two values to three. The speedboat label clears the closing bracket and leaves the model visible.
- At frame 697 the second photograph records the complete map. The shutter enters a frame later. The photograph rests in the scene on frames 708–791. Inspect the hold at 749.
- The cutter model clears the trireme label. Its line connects to the card from 1,019 through 1,281. The small hidden cylinder retains a finite transform including at frame 1,000.
- The last move goes through the terminal to an amber point. At 1,961 and 1,962 the camera and the local hub coincide with the start of the next unit. The workshop vectors stay in their own coordinate system.

## Edit and verify

Use a copy of the editor archive. It supplies the shared kit, preceding specification, linked assets, source scenes, entry reference and mix. This directory contains the generator and checks. The master uses one continuous stereo track and bypasses the first camera scene’s original recording references.

Run from the editor root with Blender, Bash, Python 3, NumPy, FFmpeg and ffprobe available.

```bash
sha256sum -c SHA256SUMS
bash filmwork/blenderjob Direction-01-04.blend -P ../audio-work/inspect_links.py
bash filmwork/blenderjob unit4-build/Picture-04-GEN.blend -P validate04.py
```

Store durable changes in the shot controls under `filmwork/kit/` or the input files. Regenerating a scene replaces manual edits in that scene. Run `bash filmwork/blenderjob -P build04.py` only to rebuild it. The builder uses the stored exposure. If the frame 697 picture changes, move both B040 exposure files into a backup folder before rebuilding. Then run `bash filmwork/blenderjob unit4-build/Picture-04-GEN.blend -P expose04.py`. Validate again.

## Assemble the review

The review holds each pose for five frames with a two-frame final hold. Restore the matching lossless pose archives to avoid rendering unchanged material. When a frame cache is missing, the generator reads the evaluated scene at each sample. Use a new directory if the scene, kit or libraries change.

```bash
bash filmwork/blenderjob unit4-build/Picture-04-GEN.blend -P draft_eval.py -- 4 1 1962 5
python3 filmwork/encode_draft.py 4 1962 5
python3 audio-work/mux.py solo --unit 4 -o 04.mp4 filmwork/export/Picture-04.mp4
python3 audio-work/mux.py joined -o 01-04.mp4 filmwork/export/Picture-03.mp4 filmwork/export/Picture-04.mp4
python3 checkmix/check_cut.py 4 04.mp4 01-04.mp4
```

The joined command requires the clean opening and the Unit 3 picture stream. To assemble from both restored pose archives, run the two encoding commands for Units 3 and 4 and skip Blender's draft pass. The editor guide includes both commands. Check the joined picture across all 10,150 frames and compare the sound with the continuous 48 kHz stereo master.
