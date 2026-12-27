# Direction · Unit 7 R2 · What separates two homes?

Extract the archive and keep its folders together. Open `filmwork/unit7-build/Picture-07-GEN.blend` in Blender 4.3.2. Frame 1 is time zero. The last frame is 2,560. Playback lasts 85⅓ seconds at 30 fps. One continuous camera follows the lesson. The packed stereo track covers exactly 4,096,000 samples per channel at 48 kHz. Each of the 13 timeline markers selects a narration cue.

Use the private source archive with these instructions. The code branch contains the generators, tests, technical specifications and handoff. The author archive supplies the matched scene, assets, audio, picture and checks. The separate scene ZIP opens independently for local edits. Keep the recordings, music, packed audio and production media private.

## Watch and edit

| Time in Unit 7 | What changes on screen | Where to edit in filmwork |
| --- | --- | --- |
| 0–8 s | The camera starts on the house map from Unit 6 R6. The floor area and age measurements light up in turn. | `unit7-build/spec/entrance.json`, `houses07.py` |
| 8–16 s | Two tips land close together. Compare the cabin’s horizontal timbers with the joints of the stone cottage. The two short marks show the small remaining offsets. | `build07.py`, `light07.py`, `localtags.py` |
| 16–21 s | The camera turns around the existing map. A third ruler rises. The homes acquire their material colors before they move. | `houses07.py`, `unit7-build/spec/map.json` |
| 21–28 s | The two selected homes separate along the ruler. Four arrows of each material gather into a small fan. | `houses07.py`, `bend07.py` |
| 28–34 s | One pullback reveals the common origin. The individual shafts bend close to the house tip. | `bend07.py`, `orbit07.py`, `unit7-build/spec/orbit.json` |
| 34–43 s | Three material steps remain at the house. Their moving copies grow as their tails return to the origin. | `concepts07.py` |
| 43–52 s | The original houseboat and cutter drawings return. The houseboat copy meets the existing house direction. The other purpose steps follow. | `concepts07.py` |
| 52–57 s | All six material and purpose names remain readable in one still composition. | `concepts07.py`, `unit7-build/spec/orbit.json` |
| 57–65 s | Two traces meet at the same origin. Size, age and speed grow from it. | `concepts07.py` |
| 65–78 s | Nature, things people make, descriptions and actions gather in sequence. A short arc stays beside each family. | `families07.py`, `accents07.py` |
| 78–85⅓ s | Six names introduce concept space. Five more arrive as 28 fine rays grow. The view settles for the last 12 frames. Growth continues to the cut. | `families07.py`, `continuity07.py` |

The entrance takes its camera, grid, drawings and twelve positions from Unit 6 R6 frame 2,346. The common origin and bearings come from its frame 1,961. The grid and concept library stay linked by relative path. The builder imports the selected fleet geometry from `sources/fleet06.blend`. Only the unit that owns a drawing controls when it appears. Old pin and tie actions are excluded at import.

The third coordinate codes a category. The three levels are −0.031, zero and +0.031 in this local map. There is no implied ranking. Each `Tip | Home` retains its original area and age. Each `Bundle | Home` is a separate display position that gathers after the split. The centers use all three coordinates of the measured positions, before the drawing gathers. That keeps the middle material visible. These sample offsets also reflect area and age, so they cannot establish an isolated material effect.

The authoring scripts use the R1 timeline to preserve edit locations. `clock07.py` contracts the short reading interval between the third name and the separation. Everything after that interval plays two seconds earlier. Scene markers, captions, audio and the times in this guide already use the R2 clock.

## Reproduce the review

Run in a clean copy using Blender 4.3.2, Bash, Python 3.12, NumPy, SciPy, FFmpeg and FFprobe. Run `sha256sum -c SHA256SUMS` before changing anything. The encoded camera picture and stereo mix can be combined without re-rendering. From `filmwork` use a new output filename.

```sh
python join67.py solo export/Picture-07.mp4 ../audio-work/Unit-07.m4a --frames 2560 -o review.mp4
python verify.py --film review.mp4 --picture export/Picture-07.mp4 --mix ../audio-work/Unit-07.m4a --frames 2560 --report review-check.json
```

For direct work, save the scene as a copy in the same folder. At frame 355 select `Type | Cabin`, enter Edit Mode, edit the letters, and render. To make a change reproducible, edit the corresponding source and rebuild. Rebuilding replaces the generated scene, including direct edits. The audio guide in `audio-work/README.md` describes how to rebuild the voice and mix from selected takes. After audio changes, regenerate cue markers and the packed track.

```sh
python prep.py
bash blenderjob -P build07.py
scene=unit7-build/Picture-07-GEN.blend
bash blenderjob "$scene" -P continuity07.py -P storycheck07.py -P audit07.py
bash blenderjob "$scene" -P typeaudit.py -- ../checks/labels.json
bash blenderjob "$scene" -P test_edit07.py
bash blenderjob "$scene" -P portability07.py
```

The review uses the common native 1280 × 720 Cycles preset with three samples per pixel, 30 fps and the Standard view transform. Every frame has its own render. After the last grid frame the renderer switches to a single view layer because no grid remains. Use the production renderer to reproduce the recorded frames. Work in a new cache. The third command can be used on its own to render a changed section after the cache exists.

```sh
python review07.py render --frames work
python proof07.py work ../checks/rendered-poses.json
python review07.py render --frames work --start 250 --end 500
python review07.py encode --frames work --out revised-picture.mp4
python join67.py solo revised-picture.mp4 ../audio-work/Unit-07.m4a --frames 2560 -o revised.mp4
```

`proof07.py` compares any requested subset of native RGB pictures to the registered frames. The full encode refuses missing or undersized pictures. `state07.py` records visible scene inputs per frame. The recorded hashes are specific to the checked build and environment. A changed revision needs its own checks.

## Neighboring units

For the linked two-scene edit, follow `assembly/Pair-67.md`. The recipe keeps the two full source directories separate. The combined timeline has 4,906 frames. Unit 7 begins on frame 2,347 at 78.2 seconds. A frame-preserving movie join is also available.

```sh
python join67.py join /path/to/Unit-06-R6-review.mp4 review.mp4 --frames 2560 -o joined.mp4
```

The evaluated handoff in `unit7-build/continuity.json` contains the camera, origin, radius, 13 primary arrows, 11 names, 28 secondary rays and background lights. Glass and water remain unnamed. `assembly/validate78.py` compares this to the prior registration and the Unit 8 R2 files. `assembly/opening78.py` prepares the opening from the registered Unit 8 R2 frame cache and its original soundtrack. `assembly/join78.py` appends those first 315 frames, through the first mention of the hypersphere. That excerpt is for reviewing the transition. Unit 8 owns its surface and flight.

The review is an editorial alternate. R1, the approved text and the adjacent unit sources remain intact.
