# Direction · Unit 7 R4 · From house measurements to concept space

Unpack the private production archive. Keep `six`, `seven` and `pair` together. The code branch carries the production scripts, tests and technical scene records. The native scenes, source performances, music and movie streams stay in the private packages.

| Open this file | Purpose |
| --- | --- |
| `seven/filmwork/unit7-build/Picture-07-GEN.blend` | Edit Unit 7 in Blender 4.3.2. Its stereo mix is packed and the timeline is synchronized. |
| `pair/Direction-06-07.blend` | Inspect the two linked camera scenes and the continuous soundtrack. The first Unit 7 frame is 2,347 on the paired timeline. |
| `six/filmwork/unit6-build/Picture-06-GEN.blend` | Inspect the paired lead-in, including the matching typography and the approach to the same house map. |
| `seven/Editorial-07.md` | Read the recording in full, with its timing, purpose, and the three earlier Blender readings. |
| `seven/audio-work/Unit-07.srt` | Optional subtitles on the standalone clock. There are no baked subtitles. |
| `seven/CHECKS.md` | Identify the test responsible for each recurring issue. |

The 85⅓-second scene is 2,560 frames at 30 frames per second. One frame spans 1,600 stereo sample frames at 48 kHz. Each house has its own visible cone. Both the cabin and cottage have 48 m² of floor area and are 75 years old. They occupy one spot until the third coordinate moves them apart. The estimates describe building materials per square meter of floor area in a teaching example. They are not market quotes.

## Editorial and animation controls

| Time in Unit 7 | Story | Control under filmwork |
| --- | --- | --- |
| 0:00–0:08 | Retain the full head-on map and the two axis names. | `unit7-build/spec/entrance.json`, `houses07.py` |
| 0:08–0:22 | Guide both homes to the shared reading and let the viewer answer the speed question. | `localtags.py`, `Type \| reading 0` in the scene |
| 0:22–0:36 | Tilt the grid, show material colors and read the two estimates from height. | `unit7-build/spec/homes.json`, `houses07.py`, `localtags.py`, `build07.py` |
| 0:36–0:44 | Follow the house arrow to the common origin. | `orbit07.py`, `bend07.py` |
| 0:44–0:51 | Contrast a second wood dwelling with the stone cottage at $680/m². Copy each concept direction. | `comparison07.py`, `concepts07.py` |
| 0:51–1:03 | Recall the houseboat and invite a prediction about the cutter. Bring the step back to reveal patrol. | `concepts07.py`, `unit7-build/spec/orbit.json` |
| 1:03–1:20 | Recall size, age and speed. Follow brick through two questions. Gather the three actions. | `families07.py`, `accents07.py` |
| 1:20–1:25 | Add directions into the next unit's opening pose. | `families07.py`, `continuity07.py` |

The frame counter starts at 1. Use the timeline markers to find the recorded phrases. `audio-work/cues07.json` gives word timings in film time. In the generator, `clock07.py` maps design seconds into film time using the knots in `unit7-build/spec/revision.json`. The table stores each estimate, its mean and its scale. Centering keeps the local origin fixed. Negative offsets simply mean below the example average. The material concept directions in `map.json` are a separate teaching diagram. A price cannot recover the material.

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

The edit test is reversible. It changes the displayed age at frame 387 and requires the opening and a frame after the label has disappeared to remain unchanged. To compare the historical cuts, run `python revision07.py /path/to/extracted/R3` with a previous production root containing its own `audio-work` and `filmwork` directories.

## Render or reconstruct

To sample a pose, run `./blenderjob unit7-build/Picture-07-GEN.blend -P render07.py -- frames 398 1030 2137` from `filmwork`. For the full film render each frame with the studio Cycles preset at 1280 × 720. The linked grid uses its own view layer until it disappears. Then a single view layer suffices. Each output frame is rendered by Blender. Preview files are never stretched to the master resolution.

```sh
python review07.py render --frames frames
python proof07.py frames ../checks/rendered-poses.json
python review07.py encode --frames frames --out rebuilt.mp4
python ../assembly/join67.py solo rebuilt.mp4 ../audio-work/Unit-07.m4a --frames 2560 -o standalone.mp4
python verify.py --frames 2560 --film standalone.mp4 --picture rebuilt.mp4 --mix ../audio-work/Unit-07.m4a --report remux-check.json
```

The lossless RGB digest test is strict. The distributed hashes were produced on the build machine. A different Blender version, CPU or color configuration may change pixels. For the shortest playback check, substitute the supplied `export/Picture-07.mp4` for `rebuilt.mp4` in the last two commands. Use a fresh output name. See [Pair-67.md](assembly/Pair-67.md) for the two-scene check and continuous music. `assembly/validate78.py` compares the last pose with the incoming Unit 8 specifications and rendered first picture. No Unit 8 edit is included in this package.

## Companion changes

In the source repository, `assembly/lead-in` contains only the companion changes relative to the previous Unit 6 source. Their paths correspond to `six` in the private kit. The kit has the complete assembled copy. The original Unit 6 branch is preserved. The paired source identities are stored in `assembly/pins67.json`. The earlier inheritance record stays in `filmwork/unit7-build/spec/pins.json` so the shared grid, concept scene and fleet can be checked against their originals.
