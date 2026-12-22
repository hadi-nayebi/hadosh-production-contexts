# Unit 1 • Motion checks and timings

[Revision 3](Unit-01-v3-times.csv) records ten changes. The first nine timers start before editing and end after the final Blender build and targeted camera previews. Earlier attempts count in the edit column. The last timer covers the opening music, alternate lead lengths and levels, and audio verification. Audio work overlapped the picture work. These rows are individual elapsed times, so their sum is not the full production time. The shared film render, packaging and delivery are separate. [Revision 2](Unit-01-times.csv) retains the 20 earlier edits.

The opening now has 26 frames of music before the first voice strip. Keep the first strip on frame 27 and preserve the same offset for every word, marker and animation key. The first audible voice crosses −36 dBFS at 0.906 seconds. To verify that the labels settle cleanly, check the parent locations at every impact, decreasing arc heights and the absence of lateral drift. The contact schedule appears in the [editing guide](../README.md#revision-3).

The following checks belong to this version of the shot. Run them from the Unit 1 source directory.

- Run `blender -b Atelier.blend --python-exit-code 1 -P qa/clearance.py` to check the distance from the book and keyboard and the tray’s starting position.
- Run `blender -b Section-Zero-Unit-01-v3.blend --python-exit-code 1 -P verify.py` with the private master to reopen all packed media, check sound placement, render frame 145 and mix down the audio. The check also evaluates the animation on all 1,290 frames.
- The base of the book stays registered throughout. Only the hinged upper block closes. It cannot rebound or drag the bottom cover across the bench.
- The prompt card stays above the desk. The pencil follows the line from “begin” to “stop” and must park clear of both endpoints.
- The tray stays above the set until the close is finished and descends once. Its position holds after landing. The camera starts from rest and is still moving at the cut.
