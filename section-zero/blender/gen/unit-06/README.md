# Direction · A different three · Unit 6 R6

Unit 6 opens on the local boat map. Three rotating selectors change the displayed dimensions one at a time. The boats regroup by use. One move takes the viewer to the small step at the tip of boatness. A copy grows as it travels to the common origin. The last view looks along the house direction at twelve homes in a flat plane. Floor area increases to the right. Age increases upward. The third dimension stays hidden.

## The return to the common origin

The camera begins to look away from the boat mean at frame 1350, just as the narrator draws attention to the houseboat. The gold boatness shaft emerges at frame 1396. When the narrator says “that little step” at frame 1481, boatness spans 111 pixels and the pale step reaches roughly 154 pixels on the 720p picture. The viewer can see both directions together before the return begins.

At frame 1651, 55 seconds into the unit, a gold copy starts at the exact endpoints of the step. Its base travels along boatness toward the common origin. The original remains visible. The copy grows from 154 to 544 pixels over eight seconds. The common marker fades in between frames 1686 and 1706. Its grid opens over 43 frames starting at 1702. The copy arrives at frame 1892. The house and boat directions appear 57.7° apart. The house arrow sits 12.9° clear of the dashed vertical.

The apparent length of boatness increases continuously through the reveal. The camera changes position, direction and focal length together to keep the bearing of boatness steady. This avoids the earlier overshoot when the camera changed elevation midway. The copy grows in world space as its base approaches the hub, while the framing controls how quickly the projected length changes. The grid keeps its orientation relative to the viewer.

Use `camera06.py` and `unit6-build/spec/camera.json` for the reveal start, the close view of the step and the final framing. The first and last rows of `copy` in `unit6-build/spec/map.json` set the travel interval. Each intermediate row specifies the distance traveled, the lateral offset of zero and the new length. The timeline markers identify spoken cues. Keep the stereo track and the subsequent house sequence in place when adjusting this shot.

At frame 2065 the camera begins to look along the house direction. The guide stays anchored to the common origin. Its orientation and apparent size are held steady relative to the lens as the guide fades. Only this grid has a stabilizer. Both concept arrows retain their world directions. The dashed ruler fades first. The new two-dimensional grid starts opening at frame 2194 while the old grid is still visible. The house map takes over by the time the origins coincide.

## Open the scene

Open `filmwork/unit6-build/Picture-06-GEN.blend` in Blender 4.3.2. Keep the extracted directory together. The picture timeline has 2,346 frames at 30 fps and runs for 78.2 seconds. The companion review film uses the supplied 48 kHz stereo mix. The Blender scene itself is silent.

The timeline markers identify the major cues. Changes made directly in Blender can be saved as a separate version. A rebuild writes a new scene from the local specification. To make a persistent change, edit the following files under `filmwork` before rebuilding.

- `unit6-build/spec/entrance.json` records the incoming camera, lens, two origins, grid and thirteen tips. It is the evaluated final pose of Unit 5. The generator and checks need no external Unit 5 folder.
- `unit6-build/spec/boat-examples.json` contains one example for each boat, with price in US dollars, useful load in kilograms and time aboard in hours. The references give a sense of scale. Each row describes a chosen example, including an estimated modern reconstruction price for historic craft. These figures are teaching estimates. A week on a houseboat and four hours on a patrol cutter illustrate different uses.
- `properties06.py` applies a piecewise logarithmic scale to each column, then subtracts the fleet mean. This compresses the spread between a paddle boat and a cargo ship while preserving the rank of each property. Use determines color. Only the three measurements determine each tip. Change the examples in the table and run `python3 filmwork/refresh06.py --write` to update the expected tip positions and house ray in `map.json` before rebuilding. The audit checks the result and the framing.
- `unit6-build/spec/map.json` sets the reel timing, labels, colors and local grid windows. Price, capacity and time aboard land on X, Y and Z respectively. The camera stays fixed as each reel changes one coordinate.
- `unit6-build/spec/camera.json` controls the optical axis and framing. All thirteen tips stay in place after regrouping. The camera looks along the boat mean during the transfer of the tails to the common origin and turns away gradually to show the difference while still close.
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
python3 filmwork/review06.py render
python3 filmwork/review06.py encode
python3 audio-work/mux.py solo --unit 6 -o Unit-06-review.mp4 filmwork/export/Picture-06.mp4
python3 filmwork/verify.py --frames 2346 --film Unit-06-review.mp4 --picture filmwork/export/Picture-06.mp4 --mix audio-work/Unit-06.m4a
```

The lossless file `filmwork/sources/boat-view-R3.mkv` preserves the first 268 approved Cycles poses through frame 1340. The restore script checks each RGB pixel. Skip the restore step when resuming a render or editing the opening. The renderer checks the scene hash on resume. Start with an empty frame directory when changing the source.

The review uses 914 four-sample Cycles pictures at 960 × 540. The encoder outputs 1280 × 720 at 30 fps. All 555 frames from 1341 through 1895 have their own renders. Elsewhere each pose lasts five frames except the last one. The first 268 and final 55 poses are the original R5 renders. A fresh render can vary slightly along fine lines. See `checks/REVIEW.md` for the exact RGB reference and instructions for the combined playback.

## Checks

The scene audit evaluates all 2,346 frames. During the reveal it measures the bearing and length of boatness, the path of both centers, the motion of the copy and the spacing of its ends on screen. It checks that the gold shaft and head have appeared when the step is shown. It rejects a reversal, premature grid, shrinking copy, excessive growth rate or change in grid orientation. The report records the principal narration cues in `filmwork/unit6-build/transforms.json`.

The same audit checks the incoming camera and all thirteen boat tips, the independent changes to the three coordinates, the comparison angle, the convergence of the house tip and its origin, and the final flat arrangement of twelve houses. `checks/cadence.json` compares each frame of the review with its intended render. `checks/join56.json` records the timing and picture checks for the combined review.
