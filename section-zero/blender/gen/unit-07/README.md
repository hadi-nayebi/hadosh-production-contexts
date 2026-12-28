# Direction · Unit 6 R9 and Unit 7 R8 candidates

The earlier [paired Unit 6 R8 and Unit 7 R7 source](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/babe42a21570ed86e40995def6a35e697f2922df/section-zero/blender/gen/unit-07) remains the reference for the private packages. All verified render counts below refer to that version. These candidates require a separate working copy, Blender checks, reviewed audio, new render hashes and a fresh assembly. Never reuse a previous picture or label the old sound as a new performance.

## Changes in the candidates

* In `assembly/lead-in/filmwork`, the camera redistributes the turn between frames 2,085 and 2,150, before the drawings appear. The camera turns more gradually through the original roll. The incoming check measures its full rotation in Blender, projects the gold house tip onto the image for all 282 approach frames and compares the final camera and grid with the next unit’s recorded entrance. The common grid fades first. Only then does the era and size grid open at the actual house tip. The paired handoff remains frame 2,346.
* In `filmwork`, the four wood rays lead into their mean. Keep the other eight dim while the individual marks recede. Stone and brick receive separate marks on their enlarged local steps. The guide at the common hub uses the same linked asset, origin and scale as the earlier comparison. Follow patrol, sport and transport into size, age and speed before returning to the original four families.
* The old 24 beats remain usable for guide work. A new pickup is required before portable delivery. Keep the original scores and linked libraries in place. The two candidate scenes retain the 30 fps clock and 1,600 stereo samples per frame.

## Integrating the recorded pickup

Apply the edited Unit 6 scripts and camera specification to a fresh copy of `six/filmwork`. Apply the Unit 7 changes to a fresh copy of `seven/filmwork`. Preserve the old audio folder separately. Use the original `audio-work` folder with the new `pickup07.py` beside `mix07.py` as the input. The destination below must be new.

```sh
python3 original/seven/audio-work/pickup07.py pickup.wav timing.json work/seven/audio-work
cd work/seven/filmwork
python3 prep.py
```

Use the locally separated, aligned mono 48 kHz integer PCM take starting at “Patrol.” and ending at “its own.” The alignment JSON needs the exact WAV `sha256`, `text`, measured `words_10ms` pairs and `split_tick` in silence before “Size”. In the source beat B074, measure `retain_ticks` through the quiet interval following “origin.” and `insert_tick` at the placement of the new recording. All ticks are 10 ms. The optional `trim_db` applies only to the pickup. Check the splice and level against both neighbors. A recording that cannot fit naturally needs a separate timing edit. Keep the master intact.

During the purpose pickup, each label follows the moving tip early enough to be readable when its word starts. Check the word and the highlight together. The story check records the first frame and accent frame for patrol, sport and transport from the measured take. Inspect each in motion, including its position relative to the cutter and the grid. The three introductory offsets live in `unit7-build/spec/orbit.json`. Keep “transport” closer to the pink tip than to either neighboring bearing. The isolated font test checks this on 108 frames and deliberately tries the old placement. The production story check repeats the measurement in the actual scene.

Use a fresh render folder for this revision. Keep the scene, mix, lettering and quality settings together. Set BLENDER to the 4.3.2 executable. The review script records the source and checks each numbered frame before reuse or encoding. Repeating a render command repairs missing or changed frames for the same scene. If the source or quality changes, choose an empty folder. Keep the earlier render reference for its original cut. Record the candidate's new native hashes separately with `python3 proof07.py frames ../checks/candidate-poses.json --record` before comparing subsequent rebuilds.

Run both builds, then the retained pose checks, `audit.py`, `audit07.py`, `lesson07.py`, `storycheck07.py`, `typeaudit.py` and the continuity exports. Confirm that the first 2,085 inherited frames, both boundary poses and all twelve house tips match. Inspect the moving guide, material handoff and labels at phone size and listen through both joins. Replace the release pins only with hashes of the inspected candidate files. The old audio checks and assembly pins still identify the earlier release and must reject a substituted source.

## Earlier paired release

### Direction · Unit 7 R7 · Which words live in this neighborhood?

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
