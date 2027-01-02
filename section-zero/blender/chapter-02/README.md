# Direction · Chapter 2 · Concept Space

**Revision 2 for Hadi, private review.** Open `Chapter-2.blend` in Blender 4.3.2 after extracting the entire folder. Keep `sound/Chapter2.wav` beside the scene in the sound folder. All artwork and the four used fonts are packed in the scene. Automatic script execution can remain disabled. The saved scene runs from frame 1 to 11,608 at 30 fps. Each picture covers 1,600 stereo sample frames. The first point continues Chapter 1 and the full English hold ends at program frame 21,758. Continue with B083.

Use the viewing film to judge motion and the file with lossless audio for precise sound comparison. For editing, press Numpad 0 in the viewport to look through the camera. Frame 1 is intentionally almost dark. For a more informative first look, jump to 4,189 for the houseboat, 6,442 for the dwelling comparison, 8,640 for the sphere, 9,467 for its two local maps, 9,906 for people, 10,240 for gender, 10,520 for plurality or 11,532 for English. The timeline includes 100 navigation markers. The grid and foreground share the camera and are combined in the compositor. A solid viewport is useful for geometry. Render a frame for the final lighting and labels.

The optional command below opens a flat, object-color camera view in Layout. It changes only the live session. Save interactive work under a new name.

```sh
blender Chapter-2.blend -P open_camera.py
```

## Revision 2

The new narration and music stems cover the full film. The narration follows the existing cues. The score comes from one continuous section of the workshop recording. Early speech was recovered from an existing combined mix and may retain faint traces of it. Use the two new stems for gain edits. The full soundtrack in the source folder preserves exact PCM. The viewing MP4 uses one 320 kbps AAC encode. Both annotated screenshots are in `proof/notes`.

The fleet shares a dashed perpendicular at frame 1,770. Edit `normal.py` for its lettering, dash lengths and arrival. The wood comparison uses larger, brighter scores. Both interior maps draw on the established boats and concepts. Their layouts and score treatment are in `context_maps.py`. The five word families draw the pair plus eleven specific neighbors. Change labels and spatial coordinates in `families.json`, and change the short turn or cue controls in `families.py`. These are native curves and text. Rebuild after changing generator files and run `proof/review_maps.py` on the new scene.

### Opening the smaller Drive copy

`Direction-Chapter-02-Scene-R2.zip` contains the same shot, two design libraries, the layout helper and losslessly compressed sound. The audio is `sound/Continuous.flac` in that package. The full project uses the WAV. The two files decode to the same samples. Changing the sound path makes the compact Blender file a distinct binary. Use the full project for reproducible builds, typed changes and rendering. The respective stage checks are in `proof/stage.json` and `proof/portable-stage.json`.

## Ownership

The top-level directory here is the chapter source root. The private code review is [production pull request 97](https://github.com/hadi-nayebi/hadosh-production-contexts/pull/97). This package also supplies the media, native scene, control records, proofs and checksums. The code review by itself lacks the larger resources.

- `chapter.json` defines the clock, output and baseline controls. `release.json` pins the scene, inputs and revision mix. `SHA256SUMS` covers each shipped file except itself.
- `build.py` starts with empty Blender data. The drawing library in `art/Studio.blend` has no scene, object, action or camera. `art/grid.blend` supplies the reusable grid collection, materials and node groups. `studio.py` assembles named native objects, parents, drivers, per-face assignments, constraints and keyframes from the compressed JSON records. There are no runtime links to the former unit files.
- `art/registry.json.gz` identifies the designs. `stage.json.gz`, `look.json.gz` and `phrases.json.gz` in that folder describe the additional artwork, local motion, exposure intervals, and animation of materials and shape keys. For an isolated change to a shared channel, create a new record ID and repoint just that consumer. The files contain UTF-8 JSON compressed with gzip.
- `arrows.py` constructs the bearings. A common radial profile supports both tip and base conventions. `motion/measurements.json` owns measured locations, scores for the dwelling examples and the directions on the sphere. `motion/events.json` sets the gestures. See [motion controls](motion/README.md) for the full model. Each bearing keeps its identity while its shape, appearance or context changes.
- `camera/rail.json` and `camera/path.py` define the perspective move. The fixed 36 mm sensor, changing focal length, target and free rotation are editable curves on one rig. See [camera editing](camera/README.md). `light.py` drives composition and the live magnifier.
- [Sound editing](sound/README.md) explains the sample clock, mix, gain changes, available separate recordings and approximate timing entries. There is a single sound strip. Picture exports use the evaluated scene.
- [Rendering](Rendering.md) describes the qualified CPU path. [Verification](proof/REPORT.md) records tests, departures from the baseline and remaining review limits. Files under `proof/records` are comparison data only. `proof/exit.json` records the new scene’s evaluated final state.

Trace the cutter, houseboat and boat from the index. Times returned are conservative visibility ranges. The cutter supplies a step toward patrol. The houseboat displacement gives rise to house. The boat concept contributes to the mean called English. It remains separate from the thirteen individual boat names.

```sh
python3 index.py identity/cutter
python3 index.py identity/houseboat
python3 index.py arrow/concept.boat
```

## Reproduce the shot

The verified Linux toolchain used Python 3.11 or newer, NumPy, Blender 4.3.2, GNU C++17 with OpenMP, the single-precision FFTW runtime and FFmpeg with ffprobe and libx264. Run commands in the extracted folder. Keep Python assertions enabled. Choose a fresh output location for every experiment. First check the package.

```sh
python3 verify_packet.py
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PAINT_THREADS=2
blender -b -t 1 --factory-startup --disable-autoexec Chapter-2.blend --python-exit-code 1 -P inspect_scene.py -- ../scene-check.json
```

To rebuild in a new copy, move the generated scene aside in that copy. The builder refuses an existing filename. The WAV can be regenerated from the supplied lossless media. The generated scene contains editable native objects, and no callback is required for scrubbing. Blender’s internal identifiers may vary between saves. Verify poses, resources and renders before freezing a new revision. Keep the review edition intact.

```sh
python3 sound/mix.py
blender -b -t 1 --factory-startup --disable-autoexec --python-exit-code 1 -P build.py -- --out Fresh.blend
blender -b -t 1 --factory-startup --disable-autoexec Fresh.blend --python-exit-code 1 -P project.py -- --range 2780 2840 --film ../passage.mp4 --receipt ../passage.json
```

To render all pictures from scratch, start with the supplied scene or install a tested new baseline as `Chapter-2.blend` in a separate project copy. Run `python3 index.py --freeze` only when deliberately promoting a tested new baseline. This updates the lock and index. Regenerate the release evidence before calling that copy verified. The revision exporter below is specific to this delivered edition.

```sh
python3 export.py ../cache ../view.mp4 --workers 2 --threads 2
python3 export.py ../cache ../exact.mp4 --finish-only --lossless
```

The full exporter verifies 49 independent encoding windows from the same scene. Boundaries start every 240 frames and the last contains 88. Use one worker if memory is limited. Rerun the first command after an interruption, using the same cache and a fresh destination. A file that is incomplete, corrupt or from another scene or renderer fails the cache check. Changing software versions, shader code or fixed rendering parameters calls for a new cache and fresh qualification.

## Precise revisions

These examples use the release unchanged. For a 24-pixel lift of the houseboat caption for half a second, the supplied override is `proof/edits/lift.json`. The unmodified override is `proof/edits/base.json`. Preview retains verified PNGs across changes. The following commands leave the saved Blender file and all audio untouched.

```sh
blender -b -t 1 --factory-startup --disable-autoexec Chapter-2.blend --python-exit-code 1 -P preview.py -- --change proof/edits/lift.json --plan
blender -b -t 1 --factory-startup --disable-autoexec Chapter-2.blend --python-exit-code 1 -P preview.py -- --change proof/edits/lift.json --range 4181 4197 --cache ../preview-cache --out ../houseboat
```

For a complete revised film, place the original viewing MP4 beside the extracted folder. The command accepts only the exact fresh viewing version with the recorded checksum. It validates the scene, renders affected ranges, checks raw frames outside the forecast within regenerated windows, and verifies unchanged video packets outside those windows. The unchanged picture stream comes from this chapter's own render. For unrestricted scene changes or a new baseline, use the full exporter.

```sh
python3 revise.py ../Direction-Chapter-02-Concept-Space-R2.mp4 proof/edits/lift.json ../lifted.mp4 ../edit-cache
python3 revise.py ../Direction-Chapter-02-Concept-Space-R2.mp4 proof/edits/base.json ../restored.mp4 ../edit-cache
```

Add `--plan` for a forecast. For an audio-only change, follow the sound instructions, rebuild the WAV, and use the empty override with `--lossless`. Use a fresh project copy for changed sound. Keep the source film for undo. The revision command is designed for small changes. For a global profile change, a complete build and render is more efficient.

Typed examples are also recorded in `proof/edits/tests.json`. Each settings object is a standalone override. The caption is scoped to the destination cue. The `profile.width` multiplier is shared globally. `copy_scale` changes house’s trip while preserving the landing. `grid_width` affects the shared adjustable grids. `retract` controls the sphere transition. `hold` freezes picture exposure for an inclusive interval while the underlying scene and audio clock continue. Use preview or revise for that temporary hold. `markers` controls navigation. `rail` contains supported optical adjustments.

To bring a Graph Editor change back into the source, save a separate working scene, then capture the supported optical channels. Compare the result with the baseline before using it as an override.

```sh
blender -b -t 1 --factory-startup --disable-autoexec Working.blend --python-exit-code 1 -P preview.py -- --capture-camera ../camera-change.json
```

To retain a typed change in a native scene, merge the override into a copy of the complete chapter settings and run the builder with `--settings my-settings.json --out MyRevision.blend`. Keep temporary exposure holds in the revision request. Geometry, font or material changes outside the supported controls belong in the owning asset and source records. Arbitrary viewport edits do not round-trip automatically.

## Check the two delivered movies

With both movies in the directory immediately above the extracted source folder, this command checks their presentation times, shared video stream and separate audio payloads against the project. The full package includes the two original screenshot annotations in the proof folder.

```sh
python3 proof/inspect_delivery.py ../Direction-Chapter-02-Concept-Space-R2.mp4 ../Direction-Chapter-02-Lossless-Audio-R2.mp4
```

To check the new maps after a change, run both Blender scripts with a fresh output location for the receipts. The labels test checks bounds across the complete active intervals.

```sh
blender -b -t 1 --factory-startup --disable-autoexec Chapter-2.blend --python-exit-code 1 -P proof/review_maps.py -- ../maps-check.json
blender -b -t 1 --factory-startup --disable-autoexec Chapter-2.blend --python-exit-code 1 -P proof/labels.py -- ../labels-check.json
```
