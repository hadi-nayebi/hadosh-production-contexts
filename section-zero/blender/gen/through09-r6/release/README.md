# Direction · Unit 9 · Language space

Open `filmwork/unit9-final/Picture-09-GEN.blend` in Blender 4.3.2 with the extracted folder structure intact. Press Numpad 0 for the shot and play from frame 1 with sound. The scene contains the full 79.80 seconds, a single optical camera, a packed 48 kHz stereo mix and relative links to the inherited concepts, wire yacht and grid. The release uses the measured Unit 9 performance. The script is in `Unit-09.srt` for reference only. No captions are burned into the film.

## Direct the sequence

The same pale step leaves the English word for boat and lands in Spanish. Thirteen original English tips remain available through the shot. An orbit reveals language neighborhoods on the far hemisphere. The beams share one origin. Region color carries the language identity. The two brighter arrows are the particular sentence pair under discussion. Faint traces show where they started as the curve between them tightens. At the one-equation example a common movement remains possible. More links at “millions” show how other relationships constrain that freedom.

This is a teaching model of a higher-dimensional space. The three-dimensional bearings, region shapes, color choices and example populations are illustrative. They do not encode speaker counts, countries, measured language distances or model output. A single translation offset is a teaching simplification.

| Task | Edit |
| --- | --- |
| Move the camera or retime a sentence pair | `filmwork/unit9-build/spec/orbit.json` uses seconds from the standalone soundtrack. Camera columns give image position, range, pitch and yaw. |
| Change language colors, coastlines or name windows | `filmwork/unit9-build/spec/map.json` supplies the seed, region widths, bearings, word counts and local labels. These animation windows use the staging clock. |
| Change the rate of convergence or connector curvature | `filmwork/kit/training09.py` owns the pairs, live Bézier endpoints, repeat observations, trails and leader lines. |
| Change word shape | `filmwork/kit/atlas09.py` builds four separately animated mesh groups per language from the linked head and shaft profiles. Each group retains word IDs and direction data. |
| Change the voice or cue mapping | The private takes, separated narration, underscore and measured timing live in `filmwork/audio`. Keep the shot timing in the spec folder in sync. The paired staging and performance clocks are resolved in `kit/clock09.py`. |
| Continue the journey | Use `exit.json` and the separate transition pack. Unit 9 owns joined frames 21,759–24,152. The next shot starts on 24,153. Keep the angle and approach speed. |

## Inspect, render and rebuild

Run these commands from the archive root on Linux with Blender 4.3.2, Python 3.11 or later, FFmpeg, C++17 and OpenMP on the path. The accelerated emission renderer reads the evaluated Blender geometry and camera in each frame. Native Cycles is available for comparison. See `render/README.md` for its shader limitations.

```bash
sha256sum -c SHA256SUMS
python3 -B run.py audit
python3 -B run.py handoff
python3 -B run.py edit-test scratch
python3 -B filmwork/audio/remix.py
python3 -B film.py new-pictures
```

The last command renders 18 independently resumable silent picture intervals. Existing interval records bind each file to the scene and render source. To make a native reference frame, use `python3 -B run.py render native-stills 798 1354`. For a full native sequence, use an empty destination and omit the frame numbers. Then use `python3 -B run.py encode native-stills native-review.mp4`. The separate assembly pack contains the stream-copy workflow for this delivery.

Make a copy before rebuilding. `python3 -B run.py build` regenerates the scene from source and overwrites manual edits to the generated file. After a change use `python3 -B run.py audit`, then `python3 -B run.py export`, then `python3 -B run.py handoff`. The export tests the actual entry and exit transforms, projected lettering, orbital travel, pair separation and curve attachments on the saved scene. A deliberate boundary change requires a coordinated new handoff.

The stored checks record this render. The final correction moved six name fades ahead of the first translation. The only affected intervals were rebuilt. Their provenance and the frame ranges of the changed animation curves are in `checks/label-change.json`.
