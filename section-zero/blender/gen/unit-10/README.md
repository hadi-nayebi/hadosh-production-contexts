# Direction · Unit 10 · Inside the sphere

This is an editable Blender picture review, 154.5 seconds long. It continues the English return in the 90-second Unit 9 working cut. It ends before the definition sequence in Unit 11. The timing guide uses a temporary narrator.

## Open the scene

Extract the whole directory, then open `filmwork/unit10-final/Picture-10-GEN.blend` in Blender 4.3.2. Keep the sibling folders in place. The view starts at the active 35 mm camera. Rendered shading or an F12 render shows the original emission colors. Use the B markers to find the individual cues. Blender’s sequence editor carries the packed review soundtrack. Enable your audio output and frame dropping for real-time navigation on a slower workstation.

One camera follows the boat. The brief approach and long shaft use the same coordinate frame. The little step travels toward a single common center along the axis of the boat. In the wider projection the four local planes are spread apart. Their original axial coordinates and the two endpoints are retained. The straight reference illustrates the original direction. The count of visible tips is a direction count.

## Make a focused change

Open a fresh copy before editing. Live labels, camera curves, materials and arrow objects remain editable in Blender. Save a new file to retain manual edits. For reproducible edits change the matching generator and rebuild in a separate copy.

- **Before 35 seconds** use `filmwork/kit/approach10.py`. The incoming optical pose, word placement, yacht, surface, neighborhood lift and construction are registered to the inherited tip. The previous camera data is preserved in the spec directory.
- **35 to 97 seconds** use `filmwork/kit/ride10.py` and `filmwork/unit10-build/spec/route.json`. Family distances, passing times and counts live in the route. The suffix length drives the close construction, examples and comparison. The visible noun example is in the collection named “The five steps”.
- **From 97 seconds** use `filmwork/kit/widen10.py`. Change lateral offsets and controls in the projection without moving the original tip. Check any change to the visible heads from the actual camera. Keep the small word sphere under its live label at the end.
- The common rig in `filmwork/kit/space10.py` uses the Unit 1 build convention and the shared profiles from the later units, with the R7 atlas, grid and camera-aware lettering. The linked geometry, grid, wire yacht, font and code dependencies ship in the offline package.
- The voice guide and the camera track remain separate. Never record directions for the camera as dialogue. Use the numbered markers, timing windows and the optional separate captions in the package. The working soundtrack has 1,600 stereo sample frames per picture.

## Verify and rebuild

The Git checkpoint contains unit-specific source and checks. For offline use start from the matching editable archive, which includes the shared libraries, font files and the audio needed by its build. The production archive also includes the private sound inputs and preparation tools. Python 3.12 with NumPy, FFmpeg with ffprobe and Blender 4.3.2 on PATH are needed. All example paths are relative to the extracted directory.

```sh
python3 checks/clock.py
python3 verify.py
python3 run.py audit
python3 run.py handoff
python3 run.py render stills 1 t6.2 t20.7 t53 t81 t90 t107 t141 4635
python3 run.py edit-test trial
```

To regenerate, use an independent working copy. The build opens a clean Blender scene and replaces that copy’s generated picture. The checks compare the actual camera continuation, the four passages, the visible step, the common endpoint, the local planes, the 50 distinct terminal tips, lettering, time windows and packed mix. `run.py handoff` checks the last poses and the continuing sample in `exit.json`. The edit test changes one label for a visual comparison, verifies the neighboring shots and restores it in memory.

```sh
python3 run.py build
python3 run.py audit
python3 batch10.py intervals 1 1050
python3 batch10.py intervals 1051 2910
python3 batch10.py intervals 2911 4635
python3 assemble10.py intervals review
python3 verify.py --film review/Direction-Unit-10-R1.mp4
```

The picture is Cycles CPU, 1280 × 720 at 30 fps. The review renderer uses eight samples on the first eight frames and three elsewhere. The interval renderer resumes verified frame ranges and keeps each encoded interval. Use a new output directory after a source edit. The separate single-range renderer and encoder also support a complete numbered PNG sequence. The final delivery identity refers to the supplied movie. Fresh codec or Blender versions can change binary hashes.

## Continuity

Use the outgoing export from the matching revision of Unit 9. Its frame 2701 is the first pose here. The entry check tests the optical transform and the visible objects in that next sample. The 48 kHz guide music starts at sample 26,427,462. The next unused score sample is 33,843,462. The boundary sound tool in the production archive restores the uninterrupted music across the standalone fades. It requires the preceding audio folder from the matching cut. Do not concatenate independently faded mixes. The end holds the wide map and word symbol with a small residual motion. The next shot owns the move to the left.

Retain the accompanying font credits. Access to the private production files does not grant redistribution rights to the performances, source recordings or score.
