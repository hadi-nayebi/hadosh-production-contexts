# Unit 7 R6 · Recheck an edit

Use a working copy of the complete package. Run the following from `seven/filmwork`. The scripts write their own reports in `../checks`. Keep the supplied records for comparison.

```sh
set -eu
scene=unit7-build/Picture-07-GEN.blend
./blenderjob "$scene" -P portability07.py -- ../checks/portable.json
./blenderjob "$scene" -P reverse07.py
./blenderjob "$scene" -P lesson07.py
./blenderjob "$scene" -P balance07.py
./blenderjob "$scene" -P audit07.py
./blenderjob "$scene" -P storycheck07.py
./blenderjob "$scene" -P typeaudit.py -- ../checks/labels.json --step 1
./blenderjob "$scene" -P test_edit07.py
```

| Failure to catch | How to reproduce the check |
| --- | --- |
| The join matches briefly and then replays the earlier lesson | `reverse07.py` checks the inherited view, drawings, grid and visible arrowheads through frame 974. It also rejects dormant replay geometry. Keep this check independent of the generator. |
| Production instructions slip into the spoken text | From here, give `python revision07.py` the absolute path to the separate R5 `seven` directory. The comparison verifies the cue sets, specific restored lines, cut duration, score, inherited house positions and exact outgoing registration. Read the quoted lines in the editorial record alongside the actual mix to check delivery. |
| A hidden control is right but its rendered cone moves sideways | `lesson07.py` measures the visible geometry in the local basis, including era, size, wood and the centered origin. `balance07.py` measures endpoint spacing and camera motion. Inspect the held figures at 1,281. |
| Materials imply a universal rule | Keep illustrative associations identifiable as choices. Hold the original plane during the wood lift. Clear the scales before changing the comparison. Verify the example words against the three highlighted drawings. |
| A copy changes the idea as it travels | `audit07.py` checks each transfer against the local source and common origin. Inspect the three small material steps plus the purposes in the boat neighborhood. |
| A family is mentioned but its members never read together | `storycheck07.py` checks all thirteen tip assignments, the headings, the arcs, the common reading interval and the last wave of finer directions. A color match alone is insufficient. |
| Words collide in transit | Review `labels.json`, especially the frames between the scored comparison and the regrouping and between the family hold and the last pose. Check the decoded images at full size and phone width. |
| A single change leaks into another beat | `test_edit07.py` changes the cabin label in memory, renders the opening, the active label and the exit, then verifies the original pixels after restoration. |
| A move breaks a link | `portability07.py` checks relative sources, packed stereo identity and marker count. Extract both the lightweight scene and complete package to new directories before the final check. |

## Verify the actual playback

Follow [the picture recipe](README.md) to compare every native RGB frame, then run the encoded-file checks from `seven/filmwork` with the resulting standalone movie.

```sh
python scan.py standalone.mp4 -o scan-output --sheet 21 --expect 3160
```

Inspect any changes flagged by the scan alongside the timings. Compare the decoded cut to its component pictures and listen across it. Use the [assembly instructions](assembly/Pair-67.md) for the continuous music, the linked timeline and the optional outgoing review. Keep the last camera, anchor colors, seed rays and scale registered with the next unit. A camera match alone does not test music continuity.
