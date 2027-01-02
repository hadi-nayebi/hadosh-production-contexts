# Direction  ·  Chapter 2  ·  Concept Space

R6   /   1,280 × 720   /   30 fps   /   13,024 frames   /   48 kHz stereo

## Open and review

Unpack Scene and open `final6/Chapter-2.blend` in Blender 4.3.2. The active scene has one camera and a single sound strip. The master mix, studio, grid, packed fonts, packed images and production renderer travel with the scene. Keep the folder structure. For a listening script use `final6/Chapter-2.txt`. `final6/Comparison.md` is a separate guide to the illustration and its limits. The chapter markers follow the 90 entries in `final6/cues.json`.

Try frames 5437, 5986, 6317, 6517, 6921, 7255, 7564 and 7977. The local comparison starts with the houseboat. The words appear among twelve chosen homes. Watch the two centers and the direction between them before the map returns to boats.

The viewport is useful for editing. The production renderer evaluates Blender’s scene and projects its 3D geometry through the scene camera with the chapter’s custom ink, grid and light treatment. Blender’s standard viewport and F12 engines differ from the film. For a matching sample, use the command below from this folder on Linux with Blender 4.3.2, Python 3.12, NumPy, Pillow, FFmpeg, FFprobe, g++ with OpenMP, and the FFTW3 single-precision runtime.

```bash
blender -b -t 1 --factory-startup --disable-autoexec final6/Chapter-2.blend --python-exit-code 1 -P r3/project.py -- --frames 5437 5986 6317 6517 6921 7255 7564 7977 --output preview
```

## Edit the passage

Unpack Build and Sound next to Scene in a fresh directory. Sound contains the two separate lossless stems. Build carries the preceding scene and the inputs for this revision, including the recorded takes and the earlier master. No voice service call is needed. R5 and R6 are distinct revisions. The previous R5 source kit remains in the earlier private folder.

Run `bash rebuild6.sh` to apply the edit to the base scene, rebuild the sound from the unmodified music and revised voice, and exercise the camera and geometry checks. Save personal changes separately before rebuilding. The script overwrites the generated R6 scene. The unselected comparison takes are retained as production history. Only the takes in `voice6.py` enter the recording. The new script covers 03:05 through 04:26 and leaves the surrounding audio on its original clock.

Use `stage6.py` for the camera and bearings, `illustrate6.py` for teaching cues, `wall6.py` for the twelve samples and `map6.py` for coordinates. `r4data.py` retains the original example table. R6 computes new features from that table. `proof6.py` checks group membership independently. The three feature scales and the orientation preserve the outgoing group centers. They calibrate the picture and do not establish a learned language relationship.

## Render and verify

Run `bash render_all6.sh` after unpacking all three archives for a full render with the recorded frame schedule. After that, the only ranges that need rendering again are those touched by an edit. Use the matching first and last frames from `final6/qa/assembly.json` with `bash windows6.sh final6/Chapter-2.blend FIRST LAST`, then run `python join6.py` and `python inspect_movie6.py`. These ranges are caches of consecutive frames from the same camera. The sound is encoded once over the complete chapter.

For a comparison to the prior film, place the two original full movies under `out5` and `out6` using the supplied titles. The additional test `python isolate6.py --strict-audio` uses those files and the archived QA manifests. The recorded RGB hashes precede compression. Encoder or math library changes may change exact file hashes.

`final6/qa/bed.json` documents the inherited music master. The isolation report compares the full music stem, both finished mixes, the narration and the exterior pictures. The evidence in this kit concerns the delivered edit. It cannot measure how every listener will understand it.
