# Direction • Concept Space

Chapter 2    /    R5    /    1280 × 720    /    30 fps    /    13,024 frames

Open `final5/Chapter-2.blend` in Blender 4.3.2. Keep the directories as supplied. The Scene archive includes the master mix, the studio and grid, the camera renderer, text and measurements. The Build archive supplies the source scene, authoring code, prior stem inputs and new recorded takes. The Sound archive contains the separate full-length voice and music stems. Unpack all three into the same directory to rebuild. Work in a fresh copy for experiments.

## Where to start

Use the chapter markers to jump to each spoken cue. The spoken reading is in `final5/Chapter-2.txt`. The exact cue boundaries are in `final5/cues.json`. Read `final5/Comparison.md` separately for what the picture contributes and what the demonstration can establish.

At 03:05, start with the twelve homes. The cabin and villa meet at frame 5731. The dashed measurements are visible at 6250. The group of four is visible at 6840, the material at 7131, and the average at 7630. See the two repeat steps at 7980. Inspect the return to the boat family from 8291. The closing direction is the average of thirteen on the same timeline.

## Preview and render

The optional interactive view uses `blender final5/Chapter-2.blend -P r3/open_camera.py`. Use the supplied production renderer for exact ink, screen-space strokes, plates and light. It projects Blender’s evaluated 3D geometry through the scene camera. Ordinary viewport playback and Blender’s default render engines do not reproduce that finish. No picture strips are present. The single strip contains the complete master sound.

The tested environment uses Linux, Blender 4.3.2, Python 3.12, NumPy, SciPy, Pillow, a C++17 compiler with OpenMP, FFmpeg and FFprobe 7.1. Run these commands from the directory containing this file.

```bash
blender -b -t 1 --factory-startup --disable-autoexec final5/Chapter-2.blend --python-exit-code 1 -P r3/project.py -- --frames 5731 6250 6840 7131 7630 7980 8180 --output preview
blender -b -t 1 --factory-startup --disable-autoexec final5/Chapter-2.blend --python-exit-code 1 -P geometry5.py
blender -b -t 1 --factory-startup --disable-autoexec final5/Chapter-2.blend --python-exit-code 1 -P inspect5.py -- final5/qa/scene.json
```

For a fresh full render, run `bash render_all5.sh`. The render ranges are a cache of the same camera's frames. Each has its own numbered receipt and can be recomputed without rendering any other range. To replace just one range, match its two endpoints in `final5/qa/assembly.json` and run `bash windows5.sh final5/Chapter-2.blend FIRST LAST` using those integers. Recompute any other ranges touched by the edit. Use `python join5.py` to check frame order and write the complete film with one audio encode. Run `python inspect_movie5.py` to recheck the movie and both stems.

For an identical editorial master, keep a copy of the delivered MP4. Differences in FFmpeg versions, window boundaries or math libraries can affect file hashes. The per-frame hashes in `final5/qa/pictures.sha256` are for uncompressed RGB before H.264.

## Source rebuild

In a separate copy with all three archives, run `bash rebuild5.sh`. This rebuilds the voice, music, mix, scene and comparison measurements without network calls. An earlier native scene in `rev` is the editable input to this revision. Its original work range is a short study. All motion remains on that scene's full clock. No earlier MP4 is used as source footage.

Edit the delivery scene directly for local artistic changes. For a repeatable rebuild edit `visual5.py`, `wood5.py`, `timeline5.py` and `score5.py` before running the build. If the inputs or timing change, recheck cue correspondence, revise any affected measurements and render all affected frames. The shipped QA records describe the delivered version only.

The voice, music, working files and film are private review material. Font terms are in `r3/FONTS.md`.
