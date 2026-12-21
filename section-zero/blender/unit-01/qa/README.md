# Unit 1 • Motion checks and timings

The timing file records 20 individual edits against the original Blender cut. Each timer started before changing source and ended after a full Blender scene build and targeted 1280 × 720 review frames. The edit column includes earlier attempts, any intervening troubleshooting and earlier preview builds. The preview column records the last accepted build and selected renders. The tray row also includes a follow-up to keep its early shadow outside the set. Raw totals use wall-clock seconds before rounding.

The median was 17.7 seconds. These are observations from one CPU environment running Blender 4.3.2, with some background rendering in progress. They exclude the initial review, time between the edit windows, shared full-film rendering, packaging and delivery. Individual edits are cumulative and can affect the same frames. The times do not predict how long a completely new scene will take.

The following checks belong to this version of the shot. Run them from the Unit 1 source directory.

- Run `blender -b Atelier.blend --python-exit-code 1 -P qa/clearance.py` to check the distance from the book and keyboard and the tray’s starting position.
- Run `blender -b Section-Zero-Unit-01-v2.blend --python-exit-code 1 -P verify.py` with the private master to reopen all packed media, check sound placement, render frame 119 and mix down the audio. The check also evaluates the animation on all 1,264 frames.
- The base of the book stays registered throughout. Only the hinged upper block closes. It cannot rebound or drag the bottom cover across the bench.
- The prompt card stays above the desk. The pencil follows the line from “begin” to “stop” and must park clear of both endpoints.
- The tray stays above the set until the close is finished and descends once. Its position holds after landing. The camera starts from rest and is still moving at the cut.
