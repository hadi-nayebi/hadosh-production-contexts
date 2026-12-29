# Call and response

This silent 24-frame Blender exercise is a separate project. It tests whether the studio can generate an unfamiliar set, change one jump and rebuild only its affected poses. The project has no Direction assets, saved scenes, reference pictures or audio inputs.

## Run the proof

From the folder containing `studio.py`, run the following command with Blender 4.3.2, FFmpeg, Python 3.11+ and Pillow available.

```sh
python3 fixture/test.py
```

The script copies the example sources into an empty temporary folder, sets its own cache directory, and calls the same CLI used for production. It prints timings and hash receipts as JSON. It removes the disposable project on exit. Keep the supplied control defaults for this test.

| Check | Expected evidence |
| --- | --- |
| Build from source | 8 Cycles renders produce 24 frames. The linked editing master and movie reopen successfully. |
| Repeat | All 8 poses are cache hits. |
| Raise the amber ball | A fresh encode has a different decoded frame 7. Only PNG poses 4, 7 and 10 change. |
| Undo | No frames are rendered. The original PNG hashes, movie bytes and all decoded frames return. |
| Damage one cached picture | Flipping one byte leaves the file size intact. Resume regenerates only pose 16 and restores its RGB pixels. |
| Repeat and verify | No further renders are scheduled. The linked master and scene pass the normal checks. |

Compare unaffected artwork at the lossless pose stage. In the first proof, the edit changed three lossless pictures. Re-encoding the sequence changed the decoded YUV hashes of all 24 H.264 frames, including the second cue. A compressed delivery comparison therefore needs its own check. The recovery check compares decoded RGB because a new Blender PNG may carry different timestamps.

## Try the edit directly

These commands operate on the example in place. Use an independent cache for this project.

```sh
(
export CHAPTER_CACHE="$PWD/fixture/cache"
python3 studio.py --project fixture --threads 2 build
python3 studio.py --project fixture inspect call
python3 studio.py --project fixture edit call 2.1 --apply
python3 studio.py --project fixture --threads 2 build
python3 studio.py --project fixture restore
python3 studio.py --project fixture --threads 2 build
)
```

The current movie is `fixture/out/Chapter-1.mp4` and the editing master is `fixture/Chapter-1.blend`. The generated beat scene is `fixture/out/beats.blend`.

## Adapt the example

`chapter.json` sets the clock and points at `fixture_scene.py`. The project supplies its own set, assets, layout, camera and evaluation checks. GEN builds the scene from empty. Its standard animation stage writes the two native Bézier curves from the authored jump spans. The camera sees a small procedural stage at 480 × 270. Each sampled pose holds for three frames.

The amber jump has fixed contacts on frames 1 and 13. Its height control changes the curve between them, covering evaluated frames 2–12. The active poses are 4, 7 and 10, covering presentation frames 4–12. The mint jump begins on frame 13. Its images must remain unchanged. When adding controls, update the influence intervals in `inputs/controls.json` and include the generating files in `inputs/assets.json`. Check the evaluated animation and the decoded pixels separately.
