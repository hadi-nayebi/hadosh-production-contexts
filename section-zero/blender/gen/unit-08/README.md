# Direction · Unit 8 · The concept sphere

R3 runs for 2,805 frames at 30 fps, or 93.50 seconds. The picture is 1280 × 720. Each frame spans 1,600 samples per channel in the 48 kHz stereo mix. The clock starts at local frame 1. The two three-second silences belong to the picture.

## Camera and geometry

The linked concept scene supplies 13 stable directions. The entrance takes its evaluated camera, bearings, eleven labels, faint rays and origin glow from B079. With the 2,560-frame Unit 7 cut, Unit 8 begins on joined frame 2,561 at sample 4,096,000.

Select **ATLAS • Concept sphere**. The mode markers locate the change from bearings to points, surface, print, local directions and depth. The contour field controls color and ink on a constant-radius surface. Lora, Fraunces and Oswald distinguish the primary words and their neighbors. Each lift and its ground print share the same angular address. The paired tips use one three-dimensional displacement per family. The larger comparison arrow scales that step uniformly. This geometry illustrates the lesson.

A two-key lift also drives the first leg of each name. The label check protects the gap to its moving glow and keeps the plurality label clear of the left example. The extra camera depth keys in `tail_clearance_frame_depth` are local frames and sphere radii. They keep the shared tail in view.

When the camera withdraws, the thirteen tips stay registered while the tails move. The side magnifier uses the actual frame. The camera then travels from side-on to an oblique view so the growing gold arrow remains visible. The grid is anchored to the shared tail. The last shot names only English and the common origin. The English tip is the centroid of the 13 concept tips.

| Change | Source |
| --- | --- |
| Opening registration | `filmwork/kit/entrance08.py`, `seam.py` |
| World, shared profiles, timing | `filmwork/kit/space08.py` |
| Direction density, shell, mode controls | `filmwork/kit/sphere08.py` |
| Surface ink, curved baselines, print visibility | `filmwork/kit/cartography08.py` |
| Lens, camera path, type size and canoe | `filmwork/kit/view08.py` |
| Lift, local axes, displacements and comparison holds | `filmwork/kit/lessons08.py` |
| Depth, live inset, linked grid, mean and labels | `filmwork/kit/reveal08.py` |
| Map positions, family steps, camera timing | `filmwork/unit8-build/spec/map.json` and `camera.json` |
| Build, survey and render | `filmwork/build08.py`, `filmwork/check08.py`, `camera08.py`, `filmwork/render08.py` |
| Scene handoff and package tests | `continuity.py`, `storycheck.py`, `edit_test.py`, `verify.py` |

## Reproduce the review

Use a fresh copy of the corresponding R3 archive. This directory in Git contains the Unit 8 logic and picture specifications. The archive supplies the saved scene, linked libraries, shared construction kit, fonts, photographic print, dialogue, timings and measured evidence. Keep the relative paths intact. Use Blender 4.3.2, Python 3.11 or later, FFmpeg and ffprobe. Run these commands from the extracted folder.

```sh
python3 verify.py
python3 run.py audit
python3 run.py handoff
python3 run.py render shots 1 1441 1612 1800 2029 2462 2510 2657 2701 2805
python3 run.py edit-test disposable
```

For a fresh build, duplicate the folder. The build replaces the generated scene and its manifest. Edit the source in this duplicate, then regenerate the scene and its evaluated exit. A rebuild changes the Blender file hash. The supplied checksums and approval evidence describe the original review copy only.

```sh
python3 run.py build
python3 run.py audit
python3 run.py export
python3 guide.py
blender -b --factory-startup --disable-autoexec -t 2 filmwork/unit8-final/Picture-08-GEN.blend --python-exit-code 1 -P camera08.py -- new-camera.json
blender -b --factory-startup --disable-autoexec -t 2 filmwork/unit8-final/Picture-08-GEN.blend --python-exit-code 1 -P seam.py -- filmwork/unit8-build/spec/B079.json
python3 run.py render frames 1:2805
python3 run.py encode frames review.mp4
```

Frame ranges include both endpoints. The design clock in `guide.json` maps to the recorded clock in `timing.json`. Use a fresh render directory for each edit. The renderer checks the build and render profile before resuming. Cycles uses four samples by default, twelve for the live magnifier at twice the linear resolution, and eight from frame 2,616 to the end. The encode step requires complete PNGs. The optional SRT remains separate.

## Opening Unit 9

Read `exit.json` → `shared_scene`. Use `camera.optical_world` for the incoming pose. Reuse the registered grid, pale boat and exact `english_mean`. The idea vector is `transfer.idea_offset_world`, measured from that gold tip. Keep it intact when translating the idea. The original sphere center and the distant common origin are distinct. The camera already holds for 41 frames at the cut.

Begin B083 with the boat still in place. Open the local map around English before lifting the idea. Travel back along English, then reveal Spanish outward from the common origin. The destination word and wider set of languages belong to Unit 9.
