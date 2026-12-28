# Direction · Unit 7 R7 · Which words live in this neighborhood?

Open the editable scenes in Blender 4.3.2. Keep the three folders in the private package together. The branch carries scripts, technical scene records and checks. The performances, native scenes, fonts, music and video streams travel in the private package.

| File in the package | Purpose |
| --- | --- |
| `seven/filmwork/unit7-build/Picture-07-GEN.blend` | Unit 7 camera, drawings, curves, individual words, 24 cue markers and packed stereo audio. |
| `pair/Direction-06-07.blend` | Both linked camera scenes with a continuous mix. Frame 2,347 begins Unit 7. |
| `six/filmwork/unit6-build/Picture-06-GEN.blend` | The paired Unit 6 R8 scene. Its final pose supplies the opening references. |
| `seven/Editorial-07.md` | Spoken text, two clocks, source history and a reason for each line. |
| `seven/audio-work/Unit-07.srt` | Optional subtitles on the standalone clock. |
| `seven/Review.md` | Measurements and playback checks for this cut. |

## Find a moment

The standalone edit has 3,160 native frames at 30 fps. Frame numbers begin at one. Add 2,346 to find the same picture in the paired scene. For a direct edit, work in a copy. For an edit that survives regeneration, change the generator or specification too.

| Unit 7 clock | Picture and edit point |
| --- | --- |
| 0:00–0:12 | Keep the twelve incoming drawings. Let the first names emerge where they already sit. The cave is farther out. See `houses07.py` and `localtags.py`. |
| 0:12–0:25 | Read size between hut and mansion, then era between cave and high-rise. The camera stays put. The label `Type \| word cabin` returns at the edge of the map. Edit it once for both appearances. |
| 0:25–0:44 | Wait for the wood answer, then tilt once. Preserve the first two coordinates while the third grows. Inspect the wood guides in `localtags.py` and the score table in `unit7-build/spec/homes.json`. |
| 0:44–0:54 | Keep the wood heights. The same twelve arrowheads travel across the original grid. Stone replaces size, and brick replaces era. Follow cabin and hut as their bearings approach each other. See `comparison07.py` and `unit7-build/spec/material-examples.json`. |
| 0:54–1:12 | Trace the three small steps out from the mean, then the cutter example. The local bend, camera and copied directions live in `bend07.py`, `orbit07.py` and `concepts07.py`. |
| 1:12–1:21 | Add size, age and speed, then water and glass. The latter two match the next unit's existing directions. |
| 1:21–1:40 | Watch the four families accumulate. Each heading, open arc and word remains for the common reading interval. For a family change, inspect `families07.py` and the family table in `orbit.json`. |
| 1:40–1:45 | Let the labels clear before the directions turn. Twenty-eight finer rays enter in sequence. The next camera inherits thirteen anchors, eleven labels and the growing field. |

These are associations a listener might imagine. The 0–10 wood scores are chosen for this example. Era describes a time the word brings to mind. Neither axis measures buildings or a trained model. The separate material grouping is a change of question. A cabin can be made from other materials, just as a cave can be a home in some contexts. The four families are one way to read the same space.

## Keep the map continuous

Follow `Tip | Home 07` for cabin. The same control drives the shaft, cone, and original drawing mount. Its rim, line, detail and gold curves remain linked to the paired drawing library. The camera tips and the original drawings open into the two margins. The cabin label and drawing still belong to the same word. No replacement display is needed. The nearby reading labels identify the two scored tips and then the two orange directions.

In the first reading, `homes.json` defines era, size and wood. During the lift only the coordinate normal to the grid changes. During the material comparison only the two coordinates parallel to the grid change. The original heights stay fixed. Each word stays in the calculation, including cave, cottage and high-rise. In the second reading the axes in array order are brick, stone and wood. Positive stone points toward the near side of the original grid.

For edits to the score table, recompute each column mean over all twelve rows. Multiply each centered row by the three signed scale factors component by component. Multiply that result by the upper-left 3 × 3 basis of `entrance.json → next_entrance → world` to get its world displacement. Save this as `delta`. Group each word by its strongest score. Average the displacements in each group and update `map.json → illustration`. Check the framing again after changing the data. The direction used for the transfer must agree with this mean. The older shared `concept-space.json` retains planning labels. The local lesson uses the entries in `unit7-build/spec`.

## Build in a working copy

Use Blender 4.3.2, Python 3.11, NumPy, FFmpeg and ffprobe 7.1 on Linux. Keep relative paths. The grid and concept scene are linked from the kit. The drawings use the paired dwelling sources. The handoff record is in `unit7-build/spec/pins.json`. The paired scene checks exact revisions in `assembly/pins67.json`. In the branch, `assembly/lead-in` stores the companion changes that appear under `six` in the package.

Start in `seven`. Rebuild the supplied voice edits and continuous underscore from the local sources. See `audio-work/README.md` before changing a take. The audio clock supplies the film length and markers. The retiming table in `unit7-build/spec/revision.json` maps the earlier design times to this cut.

```sh
cd audio-work
python prepare07.py
python mix07.py
python check07.py
sha256sum --check --quiet SHA256SUMS
cd ../filmwork
python prep.py
./blenderjob -P build07.py
./blenderjob unit7-build/Picture-07-GEN.blend -P continuity07.py
```

Regenerating a scene can change its file hash. Keep the distributed scene for checking the pinned edit. Follow [the regression guide](CHECKS.md) to inspect the rebuilt picture and verify its controls.

## Render and assemble

Run from `seven/filmwork`. For a short sample use `./blenderjob unit7-build/Picture-07-GEN.blend -P render07.py -- samples 226 1281 1579 2103 2982 3160`. The full sequence uses the shared Cycles preset at 1280 × 720. Each index receives its own render, including the holds. The linked grid uses its own view layer until it disappears.

```sh
python review07.py render --frames frames
python proof07.py frames ../checks/rendered-poses.json
python review07.py encode --frames frames --out rebuilt.mp4
python ../assembly/join67.py solo rebuilt.mp4 ../audio-work/Unit-07.m4a --frames 3160 -o standalone.mp4
python verify.py --frames 3160 --film standalone.mp4 --picture rebuilt.mp4 --mix ../audio-work/Unit-07.m4a --report remux-check.json
```

The RGB reference tests are strict. A different CPU, Blender version or color configuration can change pixels. For a fast reconstruction, use the supplied `export/Picture-07.mp4` in place of `rebuilt.mp4` in the last two commands. Use fresh output names.

[Pair-67.md](assembly/Pair-67.md) covers the linked edit and both continuity reviews. The optional outgoing review uses the separate Unit 8 R6 materials. Its picture and speech remain independent. The score continues on the same 3,160-frame clock as the R6 comparison.
