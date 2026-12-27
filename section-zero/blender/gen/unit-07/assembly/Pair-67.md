# Direction • Unit 6 R8 into Unit 7 R5

Keep the three folders `six`, `seven` and `pair` together. Open `pair/Direction-06-07.blend` in Blender 4.3.2. The Video Editing workspace has two linked camera scenes on channel 2 and one packed stereo recording on channel 1. The source scenes retain their own cameras, drawings, timing and materials. The strips can be edited in the paired file. Save changes to a separate copy.

| Pictures at 30 fps | What to check |
| --- | --- |
| 1–2,346 | The boat map leads to the neighborhood around the house direction. |
| 2,346 → 2,347 | The map holds its position. The score continues through the 78.200 s cut. |
| 2,347–5,686 | The same twelve illustrations open a comparison of boatness and houseness. Unit 7 runs for 3,340 frames. |

Linked camera scenes can play slowly. Use the paired movie for real-time review and the Blender file for detailed inspection. Move all three folders together to preserve relative links.

## Check or rebuild the Blender edit

From the directory containing the three folders, with Blender, Python 3.10 or later, NumPy, FFmpeg and ffprobe 7.1 on the command path, run either command. Set `BLENDER` to the Blender executable if needed.

```sh
python3 seven/assembly/pair67.py check pair/Direction-06-07.blend --render-join
python3 seven/assembly/pair67.py build six seven check/Direction-06-07.blend --render-join
```

Build needs a fresh output path outside both unit folders. It writes a companion `.checks.json` only after the saved edit reopens and passes verification. Check prints the measurements without resaving. Omit `--render-join` to skip the four control renders.

The scripts read the shared asset identities in Unit 7's original handoff record and the exact R8 and R5 source identities in `pins67.json`. The R8 scene, house movement script and continuity file have their own entries. Each word has a named drawing. The test checks all four parts of each drawing in both scenes against the headword, then compares every spline point, line width and cap with the shared drawing bank. This catches an altered drawing even if the label and its location stay unchanged. The castle and palace start together on era and size. Their defense ratings differ in this example. Both maps must agree on the camera, lens, grid, map plane, twelve drawing transforms and twelve tip positions at the cut. The optional render check compares both timeline frames against separate 1280 × 720 renders of the source scenes. It disables dither for this comparison.

## Reproduce the soundtrack and review movie

The individual movies keep their own fades. The paired mix uses the existing score in `seven/audio-work/music07.flac`. The same source passage continues for the longer Unit 7. Its first 4,864,000 stereo samples match the earlier excerpt. A sustained passage crosses the cut at its original speed, blended into the opening music before the first word. Only the interval from 76.950 to 78.690 seconds can change in the PCM mix. The stereo waveform before and after that interval is checked sample by sample against the decoded Unit 6 mix and Unit 7 WAV.

The edit checks all 22 Unit 7 cue markers on both timelines. Each marker goes on the frame containing the first audible sample. For example, the second cue starts halfway through frame 230 of Unit 7, frame 2,576 of the paired edit. The edit also checks the packed recording in the Unit 7 scene against the current WAV and cue sheet. A new take with unchanged timing still requires the updated recording in both files.

Use these markers to inspect the material comparison and the pullback.

| Cue | Unit 7 frame | Paired frame | Narration |
| --- | ---: | ---: | --- |
| B070 | 1,800 | 4,146 | Let's try another question. What might each place be built from? |
| B076 | 1,936 | 4,282 | A cabin might suggest wood. A castle, stone. A townhouse, brick. |
| B071 | 2,100 | 4,446 | Pull back, and there's that shared direction again. Houseness. |
| B071.1 | 2,225 | 4,571 | Those smaller steps give us directions for wood, stone, and brick. |
| B073 | 2,375 | 4,721 | And where does the little step from boatness to cutter point? |

To rebuild `Direction-Units-06-07-R8-R5.mp4` from the source package, use a fresh `check` folder outside the two source directories. The first two commands restore the individual movies from their picture and sound tracks. If you already have `Direction-Unit-07-R5.mp4`, copy it into `check` and skip the second command. The final command also requires ImageMagick's `montage` and DejaVu Sans Mono.

```sh
python3 six/audio-work/mux.py solo --unit 6 -o check/Unit-06-R8.mp4 pair/Picture-06.mp4
python3 seven/assembly/join67.py solo seven/filmwork/export/Picture-07.mp4 seven/audio-work/Unit-07.m4a --frames 3340 -o check/Direction-Unit-07-R5.mp4
python3 seven/assembly/bridge67.py six seven check/pair.wav --report check/bridge.json
python3 seven/assembly/join67.py join check/Unit-06-R8.mp4 check/Direction-Unit-07-R5.mp4 --frames 3340 --pair-wav check/pair.wav -o check/Direction-Units-06-07-R8-R5.mp4
python3 seven/assembly/seam.py check/Direction-Unit-07-R5.mp4 --before check/Unit-06-R8.mp4 --join check/Direction-Units-06-07-R8-R5.mp4 --pair-wav check/pair.wav -o check/seam
```

At 30 fps the film lasts 189.53 seconds. The packed WAV and Blender's fresh PCM mixdown are checked over all 9,097,600 stereo sample frames at 48 kHz. Blender may append a silent block to the temporary export. Verification measures it separately. The movie assembly copies every video packet, preserves 3,606 opening AAC packets and encodes the remaining sound on the same sample clock. The decoded movie is checked against its five source frames around the cut and the planned stereo bridge, including each channel and a mono fold-down. The seam report records the standalone fades separately from the continuous paired result.
