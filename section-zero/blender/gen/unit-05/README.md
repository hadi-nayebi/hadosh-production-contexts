# Direction · What boats share

This is the portable Unit 5 review project for Blender 4.3.2. The timeline runs from frame 1 through 3236 at 30 fps. The picture scene is silent. Play the accompanying review movie for the original stereo mix. The A wording and the two prints are provisional.

## Open and edit

Open `filmwork/unit5-build/Picture-05-GEN.blend` with the folder intact. The timeline markers identify the teaching beats. The geometry stays in one coordinate system with Z up. The diagram projects the fourth direction equally across the three displayed axes. In the model the fourth coordinate is independent of those three. The diagonal in this illustration is a projection.

To change a shot, edit `filmwork/unit5-build/spec/map.json` for the diagram, labels, prints and timing, or `camera.json` for the orbit. Elevation and azimuth are in degrees. Distances are in scene units. The camera points at a target that travels along the common direction. The two guide tags follow their moving tips during the lift. Their positions are offsets from the local hub in guide_tags. The common tail switches hubs at frame 880 when the camera looks directly along that line. The return aligns the view with the mean, then transfers the tails to the local hub. The word study uses the lettering, boat drawings and timing from the supplied fleet library.

The two files under `filmwork/prints` are the B033 and B040 exposures. Change the file names in the map specification when replacing them. Review the entry, the tray dissolve and the speed photo through frame 710 after a replacement. If an upstream camera changes, compare the two scene transforms again. The shared grid, material and dash node groups link to `filmwork/kit/assets/grid.blend`. The reduced fleet library contains the original art and omits the obsolete baked grids and dashes. The optional extract05.py helper can regenerate that library from the checksum-matched v8 source. A new extraction may serialize differently. Record its SHA-256 in the map specification after checking it.

## Rebuild a review copy

Use a fresh extraction with Blender, FFmpeg, Python 3.10 or later and flock available. The package files can be checked with `sha256sum -c SHA256SUMS`. From the extracted root run the following commands.

```bash
bash filmwork/blenderjob -P build05.py
bash filmwork/blenderjob unit5-build/Picture-05-GEN.blend -P audit.py
bash filmwork/render_chunks.sh 5
python3 filmwork/encode_draft.py 5 3236 5
python3 audio-work/mux.py solo --unit 5 --variant A -o Unit-05-review.mp4 filmwork/export/Picture-05.mp4
python3 filmwork/verify.py --frames 3236 --film Unit-05-review.mp4 --picture filmwork/export/Picture-05.mp4 --mix audio-work/Unit-05A.m4a
```

The renderer resumes interrupted chunks on the original five-frame cadence. It renders 648 Cycles images at 960 × 540, four samples each. Each image holds on the original 30 fps clock before the final 1280 × 720 review encode. Render every frame afresh after picture approval. For alternate wording use B or C in the mux command with a fresh output name and the corresponding mix in verification. No new render is needed for this choice.

## Evidence

The checks folder contains the decoded boundary frames, the review file checksums, timing and packet checks. The unit build directory contains the evaluated camera, hub and tip transforms. Run the audit again after any scene change. This review covers the individual unit. Check the incoming camera and both exposures against the preceding units before accepting the cumulative join.
