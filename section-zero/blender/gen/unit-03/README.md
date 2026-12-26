# Direction · Plane and direction

Unit 3 uses the shared GEN workshop. The 4,084 local frames occupy frames 4,105–8,188 of the three-unit edit. The camera strips in the Blender master all start at local frame 1. One stereo track carries the mix through both cuts.

## Open the project

Use Blender 4.3.2. Extract the matching editor archive and keep its directories together. Open `filmwork/Direction-01-03.blend` to review the timeline or `filmwork/unit3-build/Picture-03-GEN.blend` to adjust the new picture. The archive supplies the unit data, linked libraries, fonts and stereo mix. This code directory mirrors the generator and checks. It contains no voice recordings, rendered pictures or private storage links.

Use a separate working copy for edits. Keep permanent changes in the unit specification or generator. Regenerating the scene replaces local edits to its Blender file. The opening camera files are unchanged. The master bypasses external recording strips in the first scene and uses the continuous mix.

## Find a moment

- The first picture inherits the three word sizes from the end of the one-dimensional comparison. The grid uses the existing tray hub.
- The galleon label flies across the tray before its line fades in on frames 219–225. Rebind both ends to their local shot objects after resolving library overrides.
- The twelve map arrows share one origin. The nearby pairs keep their individual lengths. The map names and their lines follow the pins as the positions change.
- The clean exposure is local frame 2,964. If the map changes, move the old exposure aside, regenerate the shot, and run the exposure script. The paper rests against the book's binding and the tray. Inspect its hold at 3,011.
- The speedboat head reads the shaft length through frames 3,704–3,849. Its two original curves agreed at the keyed poses but drifted in between.

## Rebuild and check

Run from the root of an extracted editor archive with Blender, Python 3 and FFmpeg on the path.

```bash
sha256sum -c SHA256SUMS
bash filmwork/blenderjob -P build03.py
bash filmwork/blenderjob unit3-build/Picture-03-GEN.blend -P validate03.py
bash filmwork/blenderjob unit3-build/Picture-03-GEN.blend -P draft_eval.py -- 3 1 4084 5
python3 filmwork/encode_draft.py 3 4084 5
python3 audio-work/mux.py solo --unit 3 -o 03.mp4 filmwork/export/Picture-03.mp4
python3 audio-work/mux.py joined -o 01-03.mp4 filmwork/export/Picture-03.mp4
python3 checkmix/check_cut.py 3 03.mp4 01-03.mp4
```

The saved exposure is already included. For a changed map, use `bash filmwork/blenderjob unit3-build/Picture-03-GEN.blend -P expose03.py` immediately after the build, with the earlier exposure safely moved aside before the build. Use a fresh frame directory after changing any scene, kit or asset. Resume an interrupted pass only with matching inputs. Hold each sampled picture for five frames, truncating the last hold to the local duration. The joined edit uses the clean 4,104-frame picture track and the continuous audio master. The earlier two-unit preview contains an ending fade.
