# Direction · Unit 8 · The concept sphere

R7 is the standalone Unit 8 cut. It preserves the R6 speech, score, duration, camera and endpoint. The local clock runs 3,294 frames at 30 fps, or 109.80 seconds. Each 1280 × 720 frame spans 1,600 samples per channel in the 48 kHz stereo mix. Frame 1 starts at zero. The two score-only beats last 5.90 and 1.20 seconds.

## Follow the sphere

Select **ATLAS • Concept sphere**. Unit 7 supplies the registered B079 camera, thirteen bearings, eleven names and opening glow. Those names stay with their tips as the field fills. Other names enter in turn, with up to thirteen legible at once. Names dissolve before the memory sequence. The return to a single boat uses the singular name. The original world tips remain registered throughout the change of scale. With Unit 7 R6 at 3,160 frames, the first Unit 8 frame becomes 3,161 at sample 5,056,000. If the preceding cut moves, confirm the outgoing camera and audio clock again.

The memory follows one speedboat. A soft aperture shows the first coordinate [6] on the original two-value plate. It opens for [6, 2] and follows the lift to [6, 2, 4]. The brackets stay in place as the digits appear. The first view isolates size from the earlier tray shot. After the third memory, a moving window samples a deterministic vector. The displayed numbers illustrate the count. They are not measured token coordinates. The width comes from the largest model in [Brown et al., Table 2.1](https://arxiv.org/pdf/2005.14165). The first three decimals return in the same colors at two, three and four tick intervals.

The shafts disappear before the surface point is selected. The eye follows a single curve backward through two local maps to the glowing common origin. The curve ends there. The picture is a projection. Screen distance can change with the view. Keep “Far across the sphere” in the narration. The earlier bends stand for a journey that later lessons can examine in more detail.

The contour pattern changes the ink on a constant-radius surface. The same surface mesh carries the colored arrow tips through the flight. The **Printed tips** property on the concept sphere brings the dots down to the scale of the print during approach. The **Point field** property controls their light. Fifteen centers under lettering stay collapsed for clarity. All the original bearings and colors return when the view widens. Adjust the radius range, intensity and type clearance in `printed_tips` in the map specification. Never hide the point object at the contour transition. The lifted words and their surface print share angular positions. Lora, Fraunces and Oswald distinguish kinds of print. Five local grids rise with their hubs. Eight curved bearings open from each one. Only the spoken pairs have names. The straight segment shows the repeated step from the first word to the second. Arrows, directions and local maps illustrate an analogy. They are not a reconstruction of the learned geometry of GPT-3.

The camera clears the horizon before the field recedes to thirteen points. Shafts trace inward from those tips. A level local grid appears, then the view swings around to the distant origin. The magnifier uses the current render. The boat, house and sport examples return as the question is spoken. The gold mean grows from the distant grid to the centroid of the thirteen tips. The camera holds its final placement for 170 frames.

The 7.54-second turn starts at 86.36 s. The radial distance of the common origin is sampled at every output frame and coupled to the camera distance. This removes the short backward slide at the side view. The standalone clock leaves the two comparisons and the turn a total of 4.40 extra seconds relative to R4. R6 preserves that timing and revises only the sentence about what is hidden beneath the surface.

## Find the controls

| Change | File or group |
| --- | --- |
| Opening and optional cut checks | `filmwork/kit/entrance08.py`, `seam.py`, `pair08.py` |
| Clock conversion and shared profiles | `filmwork/kit/space08.py` |
| Wave fronts, shell and point field | `filmwork/kit/sphere08.py` |
| Camera path, label scale and depth | `filmwork/kit/view08.py` |
| Memory, count and sampled values | `filmwork/kit/memories08.py` |
| Surface material, print and neighborhood angles | `filmwork/kit/cartography08.py`, `map.json` |
| Interior route, two maps and the point field gain | `filmwork/kit/interior08.py` |
| Curve, traveling cone and grid shared at seven hubs | `filmwork/kit/family08.py` |
| Five lifts and paired comparisons | `filmwork/kit/lessons08.py` |
| Number lines, return, magnifier, grid and English | `filmwork/kit/reveal08.py` |
| Placement, angle, range and retiming | `filmwork/unit8-build/spec/camera.json`, `edit.json` |
| Stereo speech, score and optional join | `filmwork/audio/remix.py`, `mix08.py`, `bridge08.py` |
| Motion, trace and arrowhead joins | `movement08.py`, `interiorcheck.py`, `conecheck.py` |
| Surveys and handoff | `camera08.py`, `revealcheck.py`, `storycheck.py`, `continuity.py` |

The Git directory contains the Unit 8 code and selected specifications. The matching private Blender archive supplies all media, text, libraries, fonts, timings, checks and the saved scene. The scene-only archive omits the separate audio sources and contains the listening mix. Preserve relative paths. Only the private production copy includes the individual takes and sound assembly scripts. The two archives contain separate saves. Use their own evidence and hashes.

## Check the supplied copy

Use Blender 4.3.2, Python 3.11+, NumPy, FFmpeg and ffprobe. For the optional voice rebuild, FFmpeg needs libsoxr. From a freshly extracted folder run

```sh
python3 verify.py
python3 run.py audit
python3 run.py handoff
python3 run.py render shots 1 363 415 463 528 768 1155 1595 1920 2145 2210 2378 2436 2546 2709 2856 3042 3294
python3 run.py edit-test disposable
```

The edit test changes one print on a disposable copy and checks the two adjacent frames. The automated surveys complement a viewing pass with sound. The SRT is optional and stays separate from the picture.

## Make a local change

Work on a duplicate. Frame numbers start at one and ranges include both endpoints. The initial design clock in `guide.json` maps through `source-clock.json` and the piecewise timing in `edit.json`. Actual delivery markers, word estimates and precise audio offsets come from `timing.json`. The `film(seconds)` helper accepts R4 listening time. The `r5_timing` anchors translate it to the R6 clock inherited from R5. Use `film(undo_r5_time(seconds))` to author a cue directly in R6 seconds. Keep updated speech and picture copies of the timing file equal. Rebuild after changing media, timing or geometry. The new save has its own digest. Original receipts belong to the supplied review copy.

```sh
python3 run.py build
python3 run.py audit
python3 run.py export
python3 run.py handoff
python3 guide.py
blender -b --factory-startup --disable-autoexec -t 2 filmwork/unit8-final/Picture-08-GEN.blend --python-exit-code 1 -P camera08.py -- new-camera.json
python3 storycheck.py --camera new-camera.json
blender -b --factory-startup --disable-autoexec -t 2 filmwork/unit8-final/Picture-08-GEN.blend --python-exit-code 1 -P revealcheck.py -- new-reveal.json
blender -b --factory-startup --disable-autoexec -t 2 filmwork/unit8-final/Picture-08-GEN.blend --python-exit-code 1 -P seam.py -- filmwork/unit8-build/spec/B079.json
for script in tipcheck interiorcheck conecheck movement08
do
  blender -b --factory-startup --disable-autoexec -t 2 filmwork/unit8-final/Picture-08-GEN.blend --python-exit-code 1 -P "$script.py" -- "new-$script.json"
done
python3 run.py render frames 1:3294
python3 run.py encode frames review.mp4
```

Use a new render directory for a new build. A stopped render resumes in its original directory when the profile matches. Cycles uses four samples for ordinary pictures, twelve at twice the linear resolution for the live side glass, and eight from frame 3,102 through the end. The encoder checks the frame sequence and packages H.264, BT.709 and stereo AAC.

## Start Unit 9

Read `exit.json` and its `shared_scene` block. Start B083 on the held camera in `camera.optical_world`. Reuse the registered language grid, pale boat and `english_mean`. The idea vector is `transfer.idea_offset_world`, measured from that gold tip. The earlier sphere center and the distant common origin are separate anchors. Keep the idea attached on the first frame. The lift, return through the common origin, move along Spanish and arrival of the other languages belong in Unit 9.
