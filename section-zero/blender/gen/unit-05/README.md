# Direction · What boats share · Unit 5 R3

Open `filmwork/unit5-build/Picture-05-GEN.blend` in Blender 4.3.2. The editable picture spans all 3,236 frames. The review uses recording A and runs for 1 minute 47.87 seconds. The R3 edit ends at 45 seconds. The picture from frame 1351 through frame 3236 and the complete audio track are protected against changes in this revision.

## Opening

The amber dot becomes the first workshop photograph. Twelve colored arrows trace the ink, then the paper recedes and fades beneath them. The 34.46° view of the flat map lowers to 18° as speed gets a vertical axis. The cutter separates from the houseboat during that lift. At about 18 seconds the second photograph briefly appears behind the thirteen arrows at a fixed scale. The names printed in the two photographs stay with the paper. The computer diagram carries no additional names, flags, leaders or vertical projections.

During the change of view the camera comes onto the mean direction. Its three equal absolute components give an elevation of 35.26°. The tails then travel down this sightline while the tips remain readable. The local grid leaves before that transfer. From frame 1085 the camera slowly reveals a 118-pixel gap between the two centers. From frame 1196 a faster withdrawal opens the gap to approximately 712 pixels by frame 1351. The distant grid is viewed from 18.54° above its plane.

The later bends, the boat drawings, the word study and the return to the labeled map continue from R2. The final frame supplies the Unit 6 entrance.

## Editing the shot

- `filmwork/unit5-build/spec/map.json` holds the print landmarks in the original 800 × 450 coordinate system, the frame windows, the grid cues and the later callouts. Change the landmarks when replacing a photograph.
- `filmwork/unit5-build/spec/camera.json` contains the opening radii and reveal distance. The orbit rows give frame, azimuth, elevation, radius and target distance toward the distant origin.
- `filmwork/opening05.py` reconstructs the two projected layouts in 3D. It also controls the two exposures, the lift and the physical camera move. `focus05.py` carries the terminal glow. `build05.py` assembles the fleet and word study. `map05.py` controls the bends and the return lettering. `hubgrid.py` builds the horizontal grids and dashed axes.
- `filmwork/audit.py` checks the reopened scene on every frame. It tests the registration of both sets of tips, fixed photo corners, the absence of added callouts, the two camera speeds, the shaft attachments and the grid timing. The results are in `filmwork/unit5-build/transforms.json`.

## Rebuild this review

Use a fresh extraction, keeping all relative paths intact. Use Blender 4.3.2, FFmpeg with libx264, Python 3.10 or later, NumPy and flock. The two files in `R2` are the prior approved picture and review used to preserve the later footage. Their hashes are checked before encoding.

```bash
sha256sum -c SHA256SUMS
bash filmwork/blenderjob unit5-build/Picture-05-GEN.blend -P relocate.py
bash filmwork/blenderjob -P build05.py
bash filmwork/blenderjob unit5-build/Picture-05-GEN.blend -P audit.py
bash filmwork/render_chunks.sh 5 1 1350
python3 filmwork/preserve.py filmwork handover05 --previous R2 --prefix-only
```

The 1280 × 720 review uses 960 × 540 Cycles renders with four samples and five-frame holds on a 30 fps timeline. It has 270 new poses and 378 preserved poses, with one frame for the final hold. A full-rate render is a separate production step. The finishing script checks every protected decoded frame, the original audio packets and seeks across the join. It also looks for black grid lines in the opening. The render scripts refresh the linked shader at each pose to avoid intermittent dark frames. See `checks/preservation.json`. The two stills under `checks` come from the decoded review.

## Future edits beyond 45 seconds

To render the entire scene from scratch for a later revision, use a clean extraction and run the following after the build and audit. This route includes changes in the second half. For recording B or C, change the variant, filename and verification mix together.

```bash
bash filmwork/render_chunks.sh 5
python3 filmwork/encode_draft.py 5 3236 5
python3 audio-work/mux.py solo --unit 5 --variant A -o Unit-05-review.mp4 filmwork/export/Picture-05.mp4
python3 filmwork/verify.py --frames 3236 --film Unit-05-review.mp4 --picture filmwork/export/Picture-05.mp4 --mix audio-work/Unit-05A.m4a
```
