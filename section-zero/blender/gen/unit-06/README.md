# Direction · A different three · Unit 6 R5

Unit 6 opens on the local boat map. Three rotating selectors change the displayed dimensions one at a time. The boats regroup by use. One move takes the viewer to the small step at the tip of boatness. A copy grows as it travels to the common origin. The last view looks along the house direction at twelve homes in a flat plane. Floor area increases to the right. Age increases upward. The third dimension stays hidden.

## The return to the common origin

At “look at the houseboat,” the camera stays aligned with boatness. The distant and local centers coincide in the picture. A gentle push toward the local map brings the step from boatness to houseboat into focus. The step spans roughly 180 pixels at 720p through “where does that direction come from?” The common grid and its label remain hidden.

The camera and the copy leave together on “copy” at frame 1651 (55 seconds). As the narration says “back,” the original step shrinks in the widening view. Its gold copy grows as its base travels along boatness. The common origin and grid appear during the words “common origin.” The view reaches 18° and then eases into the 35° comparison. The copy arrives at frame 1892. The house and boat directions appear 57.7° apart. The house arrow sits 12.9° clear of the dashed vertical.

The camera follows the moving copy in `camera06.py`. The first and last rows of `copy` in `unit6-build/spec/map.json` control both the travel and camera timing. The intermediate rows give the position and length on each frame. The camera settings in `unit6-build/spec/camera.json` set the framing, including the size of the step while the camera is still looking along boatness. The timeline markers identify the spoken cues. Keep the stereo track and the subsequent house sequence in place when adjusting this shot.

At frame 2065 the camera begins to look along the house direction. The guide stays anchored to the common origin. Its orientation and apparent size are held steady relative to the lens as the guide fades. Only this grid has a stabilizer. Both concept arrows retain their world directions. The dashed ruler fades first. The new two-dimensional grid starts opening at frame 2194 while the old grid is still visible. The house map takes over by the time the origins coincide.

## Open the scene

Open `filmwork/unit6-build/Picture-06-GEN.blend` in Blender 4.3.2. Keep the extracted directory together. The picture timeline has 2,346 frames at 30 fps and runs for 78.2 seconds. The companion review film uses the supplied 48 kHz stereo mix. The Blender scene itself is silent.

The timeline markers identify the major cues. Changes made directly in Blender can be saved as a separate version. A rebuild writes a new scene from the local specification. To make a persistent change, edit the following files under `filmwork` before rebuilding.

- `unit6-build/spec/entrance.json` records the incoming camera, lens, two origins, grid and thirteen tips. It is the evaluated final pose of Unit 5. The generator and checks need no external Unit 5 folder.
- `unit6-build/spec/boat-examples.json` contains one example for each boat, with price in US dollars, useful load in kilograms and time aboard in hours. The references give a sense of scale. Each row describes a chosen example, including an estimated modern reconstruction price for historic craft. These figures are teaching estimates. A week on a houseboat and four hours on a patrol cutter illustrate different uses.
- `properties06.py` applies a piecewise logarithmic scale to each column, then subtracts the fleet mean. This compresses the spread between a paddle boat and a cargo ship while preserving the rank of each property. Use determines color. Only the three measurements determine each tip. Change the examples in the table and run `python3 filmwork/refresh06.py --write` to update the expected tip positions and house ray in `map.json` before rebuilding. The audit checks the result and the framing.
- `unit6-build/spec/map.json` sets the reel timing, labels, colors and local grid windows. Price, capacity and time aboard land on X, Y and Z respectively. The camera stays fixed as each reel changes one coordinate.
- `unit6-build/spec/camera.json` controls the optical axis and framing. All thirteen tips stay in place after regrouping. The camera looks along the boat mean during the transfer of the tails to the common origin and stays aligned for the close view of the difference. It turns away as the copy starts moving.
- `build06.py` uses the houseboat tip minus the boat mean for the house direction. A copy travels down the boat mean while growing to a radius of 1.023. Both concept arrows occupy the shared scene. The largest angle between a settled boat example and the boat mean is under 4° in world space. The **house concept** and boatness are about 58° apart in the comparison shot.
- `drums06.py` builds the three rotating selectors. `titles06.py` places the labels, leaders and wire boats. `homes06.py` builds the final two-axis plane at the average tip. `home_spread` contains twelve pairs of floor-area and age offsets. Keep their mean at zero and the first and third examples close. Their materials can differ in the next lesson.
- The linked boat grid uses the scene XY basis. The final grid uses the house map’s own local XY basis. Its normal follows the house mean, so the final camera sees the plane squarely. The grid and tips share the same center and no Z axis appears.

The editable fleet library is `sources/fleet06.blend`. It contains the retained original artwork. The optional `extract06.py` can regenerate that library from the checksum-matched v6 scene. A new library can serialize differently. Check the regenerated artwork and update the library digest in `map.json` before use.

## Continue the same scene

The two units use identical copies of `filmwork/sources/Concepts.blend`, `filmwork/concept_space.py`, `filmwork/concept-space.json` and the linked grid. The thirteen individual boats form one local group. The separate list of thirteen concept slots starts with boatness and house.

`filmwork/unit6-build/continuity.json` records the common origin, the two equal-length directions, the fleet, the camera and the grid at frame 1961. Its second record contains the actual exit camera, the two-axis grid and all twelve house transforms at frame 2346. Start the next shot with that pose. Keep floor area and age fixed when material first separates the houses. Return to the same common origin to add further concepts. The eleven remaining slots have names and no invented coordinates.

## Rebuild the review

Use a clean extraction with Blender 4.3.2, Python 3.10 or later, FFmpeg, ffprobe and flock available. From its top directory, run the following.

```bash
sha256sum -c SHA256SUMS
python3 filmwork/refresh06.py
bash filmwork/blenderjob -P build06.py
bash filmwork/blenderjob unit6-build/Picture-06-GEN.blend -P audit.py
bash filmwork/blenderjob unit6-build/Picture-06-GEN.blend -P continuity06.py
python3 filmwork/restore06.py
bash filmwork/render_chunks.sh 6 1341 2346
python3 filmwork/encode_draft.py 6 2346 5
python3 audio-work/mux.py solo --unit 6 -o Unit-06-review.mp4 filmwork/export/Picture-06.mp4
python3 filmwork/verify.py --frames 2346 --film Unit-06-review.mp4 --picture filmwork/export/Picture-06.mp4 --mix audio-work/Unit-06.m4a
```

The lossless RGB file `filmwork/sources/boat-view-R3.mkv` preserves the first 268 Cycles poses through frame 1340. The restore script checks every RGB pixel. Skip the restore step on a resumed render. To edit that part, skip restoration and run `bash filmwork/render_chunks.sh 6` in a fresh render folder. A fresh render can have small differences in line widths around the transition to the revised arrows.

The R5 review uses 111 new Cycles poses from frame 1341 through 1891. The first 268 and last 91 poses come from the previous review. The closing shot from frame 1896 uses the same camera, artwork and scene coordinates. A rebuild can also render that shot from the supplied scene.

The renderer resumes an interrupted build using the same scene hash. Use an empty render directory for a changed source. There are 470 four-sample Cycles pictures at 960 × 540. The encoder holds them at six poses per second on a 30 fps timeline, trims the last hold and exports a 1280 × 720 review. Full production frames must be rendered separately after review.

## Checks

The audit reopens the scene and checks every frame. It tests the local alignment and visible step on the narration cue. It also checks for a premature grid or label, a delay between camera and arrow departure, a reversal in the projected travel and any shrinkage of the moving copy. It compares the cut against the recorded entrance, checks attachment to each hub, tests the fixed camera and independent coordinate updates, and checks that the house tip and its origin converge on screen. It measures the copy’s distance from the boatness shaft and checks the true and projected angles separately. It also checks the end camera, flatness of all twelve house tips, shared center and two-dimensional spread. Results are in `filmwork/unit6-build/transforms.json`. The cumulative edit needs a separate playback check.
