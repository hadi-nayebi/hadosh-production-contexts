# Direction · Unit 10 R5

The editable source is the packed Unit 10 R5 Blender scene. This directory contains the projection renderer, edit checks and the full-quality join utility. The scene holds the camera, native geometry, actions, linked libraries, lettering and sound. Start there for future edits. The R5 generator uses a read-only copy of R4 and its four shared dependencies. The full source archive supplies that input.

## How the scene works

The opening continues the R6 exit from Unit 9. One camera follows the thirteen English directions as the viewer recalls the average that gave *boatness* its name. The local grid separates from the curved surface. A navigation instrument follows the noun branch into the interior. A suitcase opens into a boat, the same word *sail* takes two grammatical roles, and a leak separates cleverness from usefulness. After the suffix steps meet, the word tree opens out. A canoe definition brings the argument back to the question of whether meaning can be recovered from the words of a definition.

The illustrated paths and bends are teaching geometry. They show a sequence of local views. The example is illustrative. Use the picture to show spatial relationships. Listen to the script separately for a coherent argument and watch the picture silently for legible movement before checking the two together.

| Task | Place to edit or test |
| --- | --- |
| Revisit the thirteen bearings and the lifted origin | The first calculation |
| Reuse the moving guide | The navigation instrument |
| Adjust the suitcase, sail or leak | A boat you can carry, Raise the sail, What the word does |
| Revise the final definition and retracing | Inside a definition |
| Test the English approach | `check_entrance.py` |
| Measure projected lettering and safe edges | `check_labels.py` |
| Identify affected intervals when geometry is unchanged | `fast/impact.py` |

## Generate an editable revision

The private inputs are the inherited scene in `r4/filmwork` and the rebuilt audio in `sound`. Use a fresh output directory each time. The following commands build a relocated copy and check its geometry against the render. The archive's Blender audit also verifies the score, shared dependencies, edit isolation and incoming optical sample.

```sh
./generate revised sound
SEPARATE_NATIVE_CHECK=1 blender -b --factory-startup --disable-autoexec revised/filmwork/r3/Direction-10-R5.blend -t 1 --python-exit-code 1 -P fast/bake.py -- revised-check --compare-render
```

Use `gen5.py` for common transforms and animation curves, `prologue.py` for the entrance, `instrument.py` for the moving navigation instrument, `folding.py` for the hull rig, `course.py` for its journey and `coda.py` for the dictionary study. `generator.py` combines these layers, preserves the late tree, and maps the design clock to the spoken performance. The first marker retains the inherited R5 reference. The delivered R6 exit matches that pose, all thirteen tips and the next predicted velocity.

## Open and reproduce

Use Blender 4.3.2, Python 3.12 with NumPy, Linux, a C++17 compiler and FFmpeg 7.1.6 with libx264. Keep the shared grid, font, yacht and concepts beside the scene at their supplied relative paths. The inherited r3 folder is part of that layout. Extract the matching Blender archive into a directory named `project` here. Use new working directories for every revision.

```sh
export OPENBLAS_NUM_THREADS=1
SCENE=project/filmwork/r3/Direction-10-R5.blend
blender -b --factory-startup --disable-autoexec "$SCENE" -t 1 --python-exit-code 1 -P project/audit.py -- project/exit.json audit.json
blender -b --factory-startup --disable-autoexec "$SCENE" -t 1 --python-exit-code 1 -P fast/bake.py -- comparison --compare-render
blender -b --factory-startup --disable-autoexec "$SCENE" -t 1 --python-exit-code 1 -P fast/bake.py -- bake
python3 check_entrance.py bake
python3 check_labels.py bake --json labels.json
g++ -std=c++17 -O3 -ffast-math -march=native -o fast/film fast/render.cpp
PARALLEL=3 python3 fast/encode.py bake renders
```

Use the comparison command only on the unchanged project. It compares all exported geometry, camera data and animation against the reference projection. The reference compiler target and CPU can affect the renderer executable. The frame table comes from Blender’s scene duration. The output is the silent picture. The separate audio archive supplies the recorded takes, score, sample clock, cue sheet and offline rebuild. To attach its rebuilt stereo master, run from this directory using the path to the rebuilt mix.

```sh
ffmpeg -n -i renders/picture.mp4 -i sound/mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -threads:a 1 -b:a 320k -video_track_timescale 90000 -movie_timescale 48000 -movflags +faststart solo.mp4
```

The projection and audio use 7,578 pictures and 12,124,800 stereo samples. Inspect the actual rendered motion around each changed interval. The Blender viewport is for editing and uses different line shading. Avoid changing the relative paths or flattening the scene to a backing video.

## Rebuild the full-quality picture

Use the full R6 through-nine master, the standalone R5 Unit 10 and the continuous viewing cut in that order. The latter supplies only the continuous soundtrack. The timing advances the first question over the outgoing camera move. The bridge review has its own 225-frame lead. Using the bridge as a source would repeat part of Unit 9.

```sh
python3 assembly/native.py through-09.mp4 solo.mp4 viewing-01-10.mp4 master.mp4
```

Use the private production archive for the assembly scripts. The output must use a new path. Unit 10 is encoded losslessly with the same AVC profile and colour description as the R6 master. A mixed-profile stream changed decoded samples despite preserving coded slices. The utility compares the unified stream with both original decoded films, and checks presentation times and the joined AAC packets. Allow 3 GB of free space for the 1.775 GB output and temporary files. The combined picture clock starts Unit 10 at frame 24,153 and ends at frame 31,730.

## Verification scope

The production run reopened the relocated scene, compared the emitted bytes, tested the label and shadow edit, and compared native transforms at twenty samples. Both short movies and the ten-unit viewing copy passed the decoded picture tests. Recheck the picture clocks and sound packets after any new assembly.

