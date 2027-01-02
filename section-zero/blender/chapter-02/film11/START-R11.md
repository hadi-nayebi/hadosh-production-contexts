# Direction · Chapter 2 · Concept Space

**6 min 55.667 s** · 1,280 × 720 · 30 fps · 12,470 frames · stereo 48 kHz

## Open the film and scene

Play `Direction-Chapter-02-Concept-Space-R11.mp4` for the finished film. Unpack the **Scene** archive and open **final11/Chapter-2.blend** in Blender 4.3.2. The camera, all the geometry and the full mix are in one timeline. Leave the folders alongside the scene in place. The single sound strip reads `final11/sound/Chapter.flac`. The two studio assets use relative paths under `r2/art`. The fonts and five images are packed.

For reading, use **final11/Spoken.txt**. For timing, use **final11/cues.json**. Its 91 cues correspond to the timeline markers. To find the house passage, go to frame 5170. At 6156 all three example walls have appeared. At 6760 the arrow runs between two averages. At 7100 the answer is still hidden. At 7221 the fourth example has joined. At 7503 watch the copies travel. At 8270 a single size axis begins a second comparison. By 8985 the wooden canoe connects four concepts. English closes the chapter at frame 12470.

## Edit the production

Unzip **Build** and **Sound** into the same root as Scene. No file paths overlap. Check the files before editing, from that directory.

```bash
for list in SHA256-*-R11.txt; do sha256sum --quiet -c "$list" || exit 1; done
blender final11/Chapter-2.blend -P r3/open_camera.py
```

The second command opens an optional uncluttered camera view. Use Blender’s native keys and curves for direct edits. Save a copy before rebuilding. The renderer reads the saved scene. The studio’s line weights, grid, camera glass and glow come from the supplied renderer. The standard viewport and F12 render differ from the finished picture. There is no movie under the graphics.

For repeatable source edits, use `chapter11.py` with `clock11.py` for timing, `house11.py` for the arrival, samples and estimate, and `close11.py` for the boats, axis and canoe. These files edit the original camera and the same library of Blender objects. The two reference screenshots and the limits of the teaching example are in `notes`. The original R6 production scene in Build is a rebuild input. It is never placed on the timeline as a film strip.

## Rebuild and check

The Linux tools used here are Blender 4.3.2, Python 3.12, NumPy, SciPy, Pillow, FFmpeg and FFprobe with libx264, g++ with OpenMP, and the FFTW3 single-precision runtime. No service account or voice generation call is needed. Run from the unpacked root. Use a working copy. These commands replace the derived takes, the generated scene and verification reports.

```bash
python voice11/assemble.py
python audio11/verify.py --rebuild
bash build11.sh
bash verify_scene11.sh
bash render11.sh final11/Chapter-2.blend --frames 1716 6156 7100 7221 7503 8985 10761 12470 --output preview
```

The Sound archive includes the original continuous music, voice sources, 22 selected performances, editing instructions and the separate lossless stems. See `voice11/README.md` and `audio11/README.md`. To change levels, create a new mix in a separate directory first. If making a production replacement, retain the sample length and update the master, mixer receipt and scene together. For a timing edit, adjust the clock, cue sheet, affected keys and frame count together. The checks intentionally reject a different edition until the matching reference data are updated.

## Render a local change

The following example reuses only unchanged pictures. Put the delivered MP4 at the root alongside this file. The recovery command verifies the chapter hash, frame table and every recovered video packet. Use a fresh directory for the first recovery. No audio from the movie is used. After saving your local scene changes, cover the full affected range, including fade and camera handles.

```bash
python recover11.py Direction-Chapter-02-Concept-Space-R11.mp4
python render_all11.py --jobs 2 --range 7000 7210
python join11.py
python inspect_movie11.py
```

Each intersecting cache window is replaced. Other windows remain available. For a voice or music level change alone, update the master and run the join again. The join checks the complete picture clock, copies H.264 packets intact, and encodes one stereo track for the full chapter. The result is in `out11`. Keep the delivered master and its QA records separately. The join replaces assembly records in the working directory.

## Render every frame from scratch

No prior film or frame cache is required. Use a clean working copy or remove old cache files from the working copy after backing them up. Start with one worker on a low-memory machine.

```bash
python render_all11.py --jobs 2
python join11.py
python inspect_movie11.py
python audio11/verify.py --movie out11/Direction-Chapter-02-Concept-Space-R11.mp4 --out final11/qa/audio.json
```

Use `--resume` only after an interrupted render of the same saved scene. The checks inspect the native scene, measured camera path, family counts, estimate, actual presented samples, cue coverage, and the decoded film. The assembly receipt and raw picture hashes are under `final11/qa`. The delivered chapter reuses verified native pictures for frames 1–4970 and 9657–12470. The latter range moved earlier by 554 frames. Frames 4971–9656 were newly rendered through the updated scene camera. The ending pose in `scene.json` is in world coordinates for downstream continuity. No other chapter is changed.
