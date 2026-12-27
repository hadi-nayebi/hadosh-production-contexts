# Direction · Unit 7 R5 · Boatness, houseness and the neighborhood

Unpack the private production archive. Keep `six`, `seven` and `pair` together. The code branch carries the production scripts, tests and technical scene records. The native scenes, source performances, music and movie streams stay in the private packages.

| Open this file | Purpose |
| --- | --- |
| `seven/filmwork/unit7-build/Picture-07-GEN.blend` | Edit Unit 7 in Blender 4.3.2. Its stereo mix is packed and the timeline is synchronized. |
| `pair/Direction-06-07.blend` | Inspect the two linked camera scenes and the continuous soundtrack. The first Unit 7 frame is 2,347 on the paired timeline. |
| `six/filmwork/unit6-build/Picture-06-GEN.blend` | Inspect the paired lead-in, including the matching typography and the approach to the same house map. |
| `seven/Editorial-07.md` | Read the recording in full, with its timing, purpose, and all four earlier Blender readings. |
| `seven/audio-work/Unit-07.srt` | Optional subtitles on the standalone clock. There are no baked subtitles. |
| `seven/CHECKS.md` | Identify the test responsible for each recurring issue. |



## Editorial and animation controls

The recording runs 3,340 frames at 30 fps with a 48 kHz stereo mix. The cue file gives both clocks, with one-based picture frames and zero-based sample positions. Timing below starts in Unit 7. Add 78.20 seconds to find the paired shot.

| Time | What the viewer should see | Main files in filmwork |
| --- | --- | --- |
| 0:00–0:08 | Land on the same drawings as Unit 6. Start with canoe and kayak, fill in the fleet, then reveal the average. | `houses07.py`, `reverse07.py` |
| 0:08–0:15 | Copy the little step from the tip of boatness to houseboat and name the estimate houseness. | `reverse07.py` |
| 0:15–0:31 | Add cabin, cottage, mansion and cave from the same distant origin. Turn onto the shared direction. | `reverse07.py`, `unit7-build/spec/entrance.json` |
| 0:31–0:50 | The full local vocabulary appears. Size and era leave the illustrated palace and castle at one point. | `dwellings05.py`, `houses07.py`, `localtags.py` |
| 0:50–1:00 | Tilt, stop, then lift by strength of association with defense. | `build07.py`, `localtags.py`, `unit7-build/spec/homes.json` |
| 1:00–1:10 | Hold the local origin for a different reading. Show nine examples grouped by three possible materials. | `comparison07.py`, `unit7-build/spec/material-examples.json` |
| 1:10–1:19 | Follow houseness back, then copy the small local steps to the common origin with their bearings intact. | `bend07.py`, `orbit07.py`, `concepts07.py` |
| 1:19–1:28 | Follow the cutter and copy its step. | `concepts07.py`, `unit7-build/spec/orbit.json` |
| 1:28–1:46 | Track brick across the first two questions and separate the actions into a third question. | `families07.py`, `accents07.py` |
| 1:46–1:51.33 | Finish on the registered entrance to Unit 8 with new directions still growing. | `families07.py`, `continuity07.py` |

The `homes.json` axes describe imagined associations. The figures are display inputs, chosen for teaching. Resolve any changes to the two base coordinates in the companion Unit 6 landing as well. The third score may change only height. Only after the three axis names clear does a new material question rearrange the arrows. Keep `material-examples.json` in agreement with the three displacements in `map.json`. The mean of each triplet must be its material direction and the three mean displacements must balance about the local origin.

Use `audio-work/cues07.json` for the speech clock. Word times are estimates. `clock07.py` maps the design clock to film time through `unit7-build/spec/revision.json`. Most keyframes use design seconds. `comparison07.py` works in film seconds after the time mapping, during the ten-second camera hold. Set the timing of individual material appearances there. The Bézier approach is solved after the new tip keys are in place.

Use the camera view for the final composition. The lettering, world camera, curves, stages of the turn and visible arrowheads are editable in Blender. For a quick edit, save a copy beside the original and edit that copy. To preserve an edit across complete regeneration, edit the generator too. A new table must keep the incoming Unit 6 drawing positions consistent. The paired edit has its own pinned sources and must be rebuilt after a change.

## Reproduce the recorded inputs in a working copy

Use Blender 4.3.2, Python 3.11+, NumPy, SciPy, FFmpeg, ffprobe and the additional audio dependencies listed in `audio-work/README.md`. The linked kit and original selected takes are included in the private production copy. No online generation is involved in a local rebuild. The following commands start in the `seven` folder **of a copy**. Building overwrites its generated scene and regenerates the cue and exit files.

```sh
cd audio-work
python prepare07.py
python mix07.py
python check07.py
cd ../filmwork
python prep.py
./blenderjob -P build07.py
scene=unit7-build/Picture-07-GEN.blend
./blenderjob "$scene" -P continuity07.py
./blenderjob "$scene" -P portability07.py
./blenderjob "$scene" -P lesson07.py
./blenderjob "$scene" -P balance07.py
./blenderjob "$scene" -P audit07.py
./blenderjob "$scene" -P storycheck07.py
./blenderjob "$scene" -P typeaudit.py -- ../checks/labels.json --step 1
./blenderjob "$scene" -P test_edit07.py
```

The edit test is reversible. It changes the castle label at frame 1390 and requires the opening and a frame after the label has disappeared to remain unchanged. To compare the historical cuts, run `python revision07.py /path/to/extracted/R4` with a previous production root containing its own `audio-work` and `filmwork` directories.

## Render or reconstruct

To sample a pose, run `./blenderjob unit7-build/Picture-07-GEN.blend -P render07.py -- frames 775 1390 2083 2338 3340` from `filmwork`. For the full film render each frame with the studio Cycles preset at 1280 × 720. The linked grid uses its own view layer until it disappears. Then a single view layer suffices. Each output frame is rendered by Blender. Preview files are never stretched to the master resolution.

```sh
python review07.py render --frames frames
python proof07.py frames ../checks/rendered-poses.json
python review07.py encode --frames frames --out rebuilt.mp4
python ../assembly/join67.py solo rebuilt.mp4 ../audio-work/Unit-07.m4a --frames 3340 -o standalone.mp4
python verify.py --frames 3340 --film standalone.mp4 --picture rebuilt.mp4 --mix ../audio-work/Unit-07.m4a --report remux-check.json
```

The lossless RGB digest test is strict. The distributed hashes were produced on the build machine. A different Blender version, CPU or color configuration may change pixels. For the shortest playback check, substitute the supplied `export/Picture-07.mp4` for `rebuilt.mp4` in the last two commands. Use a fresh output name. See [Pair-67.md](assembly/Pair-67.md) for the two-scene check and continuous music. `assembly/validate78.py` compares the last pose with the incoming Unit 8 specifications and rendered first picture. No Unit 8 edit is included in this package. For a future joined 7–8 mix, extend the same music source on the new clock. A matching picture does not establish audio continuity.

## Companion changes

In the source repository, `assembly/lead-in` contains only the companion changes relative to the previous Unit 6 source. Their paths correspond to `six` in the private kit. The kit has the complete assembled copy. The original Unit 6 branch is preserved. The paired source identities are stored in `assembly/pins67.json`. The earlier inheritance record stays in `filmwork/unit7-build/spec/pins.json` so the shared grid, concept scene and fleet can be checked against their originals.
