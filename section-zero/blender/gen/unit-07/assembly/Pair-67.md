# Direction • Unit 6 R7 into Unit 7 R4

Keep the three folders `six`, `seven` and `pair` together. Open `pair/Direction-06-07.blend` in Blender 4.3.2. The Video Editing workspace has two linked camera scenes on channel 2 and one packed stereo recording on channel 1. The source scenes retain their own cameras, drawings, timing and materials. The strips can be edited in the paired file. Save changes to a separate copy.

| Pictures at 30 fps | What to check |
| --- | --- |
| 1–2,346 | The boat map gives way to the house map. |
| 2,346 → 2,347 | The map holds its position. The score continues through the 78.200 s cut. |
| 2,347–4,906 | The opening words land over the same houses. Unit 7 runs for 2,560 frames. |

Linked camera scenes can play slowly. Use the paired movie for real-time review and the Blender file for detailed inspection. Move all three folders together to preserve relative links.

## Check or rebuild the Blender edit

From the directory containing the three folders, with Blender, Python 3.10 or later, NumPy, FFmpeg and ffprobe 7.1 on the command path, run either command. Set `BLENDER` to the Blender executable if needed.

```sh
python3 seven/assembly/pair67.py check pair/Direction-06-07.blend --render-join
python3 seven/assembly/pair67.py build six seven check/Direction-06-07.blend --render-join
```

Build needs a fresh output path outside both unit folders. It writes a companion `.checks.json` only after the saved edit reopens and passes verification. Check prints the measurements without resaving. Omit `--render-join` to skip the four control renders.

The scripts read the shared asset identities in Unit 7's original handoff record and the exact R7 and R4 source identities in `pins67.json`. The R7 scene, house movement script and continuity file have their own entries. Both maps must agree on the camera, lens, grid, map plane, twelve drawing transforms and twelve tip positions at the cut. The optional render check compares both timeline frames against separate 1280 × 720 renders of the source scenes. It disables dither for this comparison.

## Reproduce the soundtrack and review movie

The individual movies keep their own fades. The paired mix uses the existing score in `seven/audio-work/music07.flac`. A sustained passage crosses the cut at its original speed, blended into the opening music before the first word. Only the interval from 76.950 to 78.690 seconds can change in the PCM mix. The stereo waveform before and after that interval is checked sample by sample against the decoded Unit 6 mix and Unit 7 WAV.

To create a new pair from the two standalone movies, substitute their actual filenames below. Use fresh output paths. The final command also requires ImageMagick's `montage` and DejaVu Sans Mono.

```sh
python3 seven/assembly/bridge67.py six seven check/pair.wav --report check/bridge.json
python3 seven/assembly/join67.py join Unit-06-R7.mp4 Unit-07-R4.mp4 --frames 2560 --pair-wav check/pair.wav -o check/Direction-06-07.mp4
python3 seven/assembly/seam.py Unit-07-R4.mp4 --before Unit-06-R7.mp4 --join check/Direction-06-07.mp4 --pair-wav check/pair.wav -o check/seam
```

The packed WAV and Blender's fresh PCM mixdown are checked over all 7,849,600 stereo sample frames at 48 kHz. Blender may append a silent block to the temporary export. Verification measures it separately. The movie assembly copies every video packet, preserves 3,606 opening AAC packets and encodes the remaining sound on the same sample clock. The decoded movie is checked against its five source frames around the cut and the planned stereo bridge, including each channel and a mono fold-down. The seam report records the standalone fades separately from the continuous paired result.
