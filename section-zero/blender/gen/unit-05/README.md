# Direction · What boats share · R2

The standalone review uses the supplied A recording. The 3,236 frames run at 30 fps. Open `filmwork/unit5-build/Picture-05-GEN.blend` in Blender 4.3.2 to edit the picture. Use the accompanying review MP4 to hear the mix. This revision preserves all the narration and the frame count.

## How the shots connect

The first shot matches the camera inside the terminal. Both photographs have a perforated edge. The first print covers the change from the terminal angle to the teaching map. The camera views the local grid at 33° and settles at 18° for the lift. The vertical line appears as speed is introduced. The two anchors are speedboat and houseboat.

The second print defines where each boat should appear when we look along the mean. The thirteen points have independent depths. The builder projects the photograph’s landmarks back into 3D. Looking along the mean reproduces their bearings, while a move to the side reveals their differences. The long arrows meet at the distant origin. In this view the camera looks at the distant hub from about 18.5° above its horizontal plane.

The bend is one continuous curve per boat. Each starts on the distant hub and turns toward its own tip near the local origin. The local grid appears with the bends and leaves as they straighten. The camera holds while the wire drawings and word study play. On the return, the distant origin stays in frame and moves behind the local center. Once they coincide, the common direction reads as a point and the local map takes over. The last frame supplies the Unit 6 entrance.

## Local edits

- In `filmwork/unit5-build/spec/camera.json`, each row specifies the frame, azimuth, elevation, camera radius and distance of the target from the local center toward the distant one. A camera aimed between the centers has a different elevation at each hub. Use the audit’s sightline results to inspect those angles.
- In `filmwork/unit5-build/spec/map.json`, edit the print filenames, landmark coordinates, leader positions, grid windows and bend times. The coordinate reference for the second print is 800 × 450. Preserve the relation between the projected pins and the exposure when changing the print.
- `filmwork/build05.py` assembles the scene. `map05.py` shapes the curves and labels. `focus05.py` carries the opening glow and two tracking tags. `hubgrid.py` creates the grids and dashed guides using the linked kit. The reduced source library provides the original lettering, fleet and artwork.
- To change the approach, inspect the frames on both sides of the handoff. The camera must keep both origins on one line during the tail transfer. A change to the landing also calls for a fresh entrance check on Unit 6.

## Rebuild and verify

Use a new extraction with Blender 4.3.2, FFmpeg, Python 3.10 or later and flock. Keep the relative folders intact. Run these commands from the package root.

```bash
sha256sum -c SHA256SUMS
bash filmwork/blenderjob -P build05.py
bash filmwork/blenderjob unit5-build/Picture-05-GEN.blend -P audit.py
bash filmwork/render_chunks.sh 5
python3 filmwork/encode_draft.py 5 3236 5
python3 audio-work/mux.py solo --unit 5 --variant A -o Unit-05-review.mp4 filmwork/export/Picture-05.mp4
python3 filmwork/verify.py --frames 3236 --film Unit-05-review.mp4 --picture filmwork/export/Picture-05.mp4 --mix audio-work/Unit-05A.m4a
```

A review uses 960 × 540 Cycles poses, four samples each and five-frame holds on a 30 fps timeline. The 1280 × 720 review has 648 poses. The final pose has a one-frame hold. A full-rate render is a separate production step. To compare the supplied B and C recordings, change the variant, output filename and verification mix. The picture stays the same.

The audit reads a reopened scene and measures the hubs, grid windows, print bearings, shafts, curve tangency and sightlines. Its full results are in `filmwork/unit5-build/transforms.json`. The checks folder contains the two boundary frames and media reports.
