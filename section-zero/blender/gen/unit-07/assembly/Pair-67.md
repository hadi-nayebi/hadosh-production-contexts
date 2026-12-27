# Direction • Unit 6 R8 into Unit 7 R6

Keep the three folders `six`, `seven` and `pair` together. Open `pair/Direction-06-07.blend` in Blender 4.3.2. The Video Editing workspace has two linked camera scenes on channel 2 and one packed stereo recording on channel 1. The source scenes retain their own cameras, drawings, timing and materials. The strips can be edited in the paired file. Save changes to a separate copy.

| Pictures at 30 fps | What to check |
| --- | --- |
| 1–2,346 | The boat map leads to the neighborhood around the house direction. |
| 2,346 → 2,347 | The map holds its position. The score continues through the 78.200 s cut. |
| 2,347–5,506 | The twelve drawings stay on the same map. A question about the materials these words suggest motivates the tilt. Unit 7 runs for 3,160 frames. |

Linked camera scenes can play slowly. Use the paired movie for real-time review and the Blender file for detailed inspection. Move all three folders together to preserve relative links.

## Check or rebuild the Blender edit

From the directory containing the three folders, with Blender, Python 3.10 or later, NumPy, FFmpeg and ffprobe 7.1 on the command path, run either command. Set `BLENDER` to the Blender executable if needed.

```sh
python3 seven/assembly/pair67.py check pair/Direction-06-07.blend --render-join
python3 seven/assembly/pair67.py build six seven check/Direction-06-07.blend --render-join
```

Build needs a fresh output path outside both unit folders. It writes a companion `.checks.json` only after the saved edit reopens and passes verification. Check prints the measurements without resaving. Omit `--render-join` to skip the four control renders.

The scripts read the shared asset identities in Unit 7's original handoff record and the exact R8 and R6 source identities in `pins67.json`. The R8 scene, house movement script and continuity file have their own entries. Each word has a named drawing. The test checks all four parts of each drawing in both scenes against the headword, then compares every spline point, line width and cap with the shared drawing bank. This catches an altered drawing even if the label and its location stay unchanged. Castle and palace share an initial position. The check reads only era and size from the outgoing data and verifies both coordinates again in Unit 7. The third local coordinate is the strength of the association with wood. Both maps must agree on the camera, lens, grid, map plane, twelve drawing transforms and twelve tip positions at the cut. Matching the two frames at the cut does not guarantee the scene stays intact. The inspection also evaluates the camera, lens, grid, local map, twelve tip positions and visibility of all twelve drawings and arrowheads through frame 974. It rejects a replay of the earlier directions. The optional render check compares both timeline frames against separate 1280 × 720 renders of the source scenes. It disables dither for this comparison.

## Reproduce the soundtrack and review movie

The individual movies keep their own fades. The paired mix uses the existing score in `seven/audio-work/music07.flac`. All 5,056,000 stereo sample frames used by Unit 7 come from the same earlier score excerpt, in their original order. A sustained passage crosses the cut at its original speed, blended into the opening music before the first word. Only the interval from 76.950 to 78.690 seconds can change in the PCM mix. The stereo waveform before and after that interval is checked sample by sample against the decoded Unit 6 mix and Unit 7 WAV.

The edit checks all 24 Unit 7 cues in both timelines. Each marker goes on the frame containing its first audible sample, including a cue starting partway through the frame. A new take must replace the recording in both files, even if the timing stays the same.

Use these markers to inspect the neighborhood, the new measurement and the return to concept space.

| Cue | Unit 7 frame | Paired frame | Purpose |
| --- | ---: | ---: | --- |
| B066 | 16 | 2,362 | First question within the existing neighborhood |
| B066.1 | 182 | 2,528 | Cave as a farther neighbor |
| B067 | 388 | 2,734 | The local differences between words |
| B068 | 773 | 3,119 | The material question |
| B068.1 | 959 | 3,305 | Consider wood |
| B070 | 1,320 | 3,666 | Compare stone and brick |
| B076 | 1,456 | 3,802 | Regroup the local words |
| B071 | 1,620 | 3,966 | Centers of those groups |
| B071.1 | 1,745 | 4,091 | Three material directions |
| B078.1 | 2,293 | 4,639 | Water and glass |
| B079 | 3,000 | 5,346 | More directions continue into Unit 8 |

To rebuild `Direction-Units-06-07-R8-R6.mp4` from the source package, use a fresh `check` folder outside the two source directories. The first two commands restore the individual movies from their picture and sound tracks. If you already have `Direction-Unit-07-R6.mp4`, copy it into `check` and skip the second command. The final command also requires ImageMagick's `montage` and DejaVu Sans Mono.

```sh
python3 six/audio-work/mux.py solo --unit 6 -o check/Unit-06-R8.mp4 pair/Picture-06.mp4
python3 seven/assembly/join67.py solo seven/filmwork/export/Picture-07.mp4 seven/audio-work/Unit-07.m4a --frames 3160 -o check/Direction-Unit-07-R6.mp4
python3 seven/assembly/bridge67.py six seven check/pair.wav --report check/bridge.json
python3 seven/assembly/join67.py join check/Unit-06-R8.mp4 check/Direction-Unit-07-R6.mp4 --frames 3160 --pair-wav check/pair.wav -o check/Direction-Units-06-07-R8-R6.mp4
python3 seven/assembly/seam.py check/Direction-Unit-07-R6.mp4 --before check/Unit-06-R8.mp4 --join check/Direction-Units-06-07-R8-R6.mp4 --pair-wav check/pair.wav -o check/seam
```

At 30 fps the film lasts 183.53 seconds. The packed WAV and Blender's fresh PCM mixdown are checked over all 8,809,600 stereo sample frames at 48 kHz. Blender may append a silent block to the temporary export. Verification measures it separately. The movie assembly copies every video packet, preserves 3,606 opening AAC packets and encodes the remaining sound on the same sample clock. The decoded movie is checked against its five source frames around the cut and the planned stereo bridge, including each channel and a mono fold-down. The seam report records the standalone fades separately from the continuous paired result.

## Continue into the unmodified Unit 8 R5 picture

The optional 7–8 comparison preserves the two independent source edits. The earlier arrival at Unit 8 moves its music start six seconds earlier in the original recording. The dialogue, pictures, speed and cue times stay fixed. The comparison has 6,454 pictures and 10,326,400 stereo sample frames. Unit 8 starts on picture 3,161 at sample 5,056,000.

Place the separately extracted `Direction-Unit-08-R5-Blender` folder and its standalone movie next to `seven`. Use a new destination. The supplied `pair78.py` verifies the exact Unit 8 helpers and source media before reading them. The first command below auditions the continuous audio. The second reconstructs the matching review from the standalone movies. Both require Python 3.11 or later. Use the Unit 7 movie from the preceding reconstruction.

```sh
python3 seven/assembly/pair78.py seven Direction-Unit-08-R5-Blender check/bridge78.wav
python3 seven/assembly/pair78.py seven Direction-Unit-08-R5-Blender check/Direction-Units-07-08-R6-R5.mp4 --movies check/Direction-Unit-07-R6.mp4 Direction-Unit-08-R5.mp4
```

The short `continuation78.flac` comes from the same private recording. The comparison verifies two seconds of shared stereo samples at each end of this excerpt and uses each sample once. A check against the original Unit 7 R5 PCM passage verifies the interior as well. The last syllable of Unit 7 stays untouched. Unit 8 uses the same gain algorithm and voice stem with the earlier music. The script confirms the 24-bit dialogue after removing that bed and checks every decoded picture against the standalone sources.
