# Direction · Through Unit 9 · R7

This is the source change from the through-nine R6 production on #93. The film follows a single moving camera. In the translation lesson, follow the two moving arrow tips toward each other. Their brighter curve holds one sentence on either side, and color identifies the two languages. The sphere keeps turning through the exchange. The remaining observations stay visible at varied faint intensities.

## Reproduce the edit

The release directory here is an overlay for the matching R6 Blender archive. It contains the files changed for R7. The R7 Blender archive already has the complete tree, including the saved scene, shared profiles, fonts, audio and teaching data. Keep the folder structure. The [editing guide](release/README.md) describes the standalone package. Work in a fresh copy.

For a source rebuild, copy the release files onto an extracted R6 Blender package. Use Blender 4.3.2. Run `python3 -B run.py build`, then `python3 -B run.py audit`, `python3 -B run.py export` and `python3 -B run.py handoff` from that directory. The exported receipt binds to the newly saved file. For an existing R7 Blender archive, use audit and handoff directly.

The first and last knots are on the two evaluated arrow tips. The inner knots support the text at constant screen scale. The two original language bearings remain in the map as the featured directions converge. The illustration shows constraints between meanings. Distances, populations and relative positions are illustrative.

## Check the result

- [Every-frame checks](release/checks/visual-story.json) cover the full path, including all 692 frames containing a featured pair. A single curve carries two matching language names and two lines of type. The check measures both the flat span and the curved ends against projected letter bounds. No double exposure at a change of pair is allowed.
- [Native comparisons](release/checks/cycles.json) give the per-channel difference between the evaluated emission renderer and six Blender Cycles reference images.
- The separate picture archive supplies 18 silent intervals and a matching stereo track. Run `restore.py` beside its manifest to reproduce the standalone movie. The assembly package uses [assembly.py](post/assembly.py) to replace only the affected section of the full film and [joins.py](post/joins.py) to recheck the joins. Its [volume utility](post/volumes09.py) restores the full-quality master from ten numbered archives with SHA-256 verification.
- The 2,394 decoded standalone frames match the full-quality film from frame 21,759 through frame 24,152. Sound, all 13 outgoing English endpoints, the moving yacht and the continuation camera carry forward. The next frame is 24,153.
