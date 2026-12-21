# Section Zero editing guide for Units 1–4

The reference is Muse’s 3e59ba8 cut. The entry point stays at [section-zero-b001-035.final.json](scenes/section-zero-b001-035.final.json) for compatibility with the existing player. Its historical filename does not limit the film to beat 35.

## Where to edit

| Change | Owner |
| --- | --- |
| Order a unit or hold before the next one | The manifest’s `composition.units` list and each mount’s `hold_after_s` |
| Order, move or add a scene | The `scenes` list in [unit-01](scenes/section-zero/unit-01.json), [unit-02](scenes/section-zero/unit-02.json), [unit-03](scenes/section-zero/unit-03.json) or [unit-04](scenes/section-zero/unit-04.json) |
| Change a beat, its narration, local art, effects or pause | The containing [scene file](scenes/section-zero/scenes). A scene file holds a one-element array so a list include can splice it into place. |
| Move a spoken highlight | A marker in the voice clip, referenced by its stable word ID. A pulse with one beat lives on that beat. A pulse spanning two beats lives on their scene. |
| Change a shared camera, prop or backdrop | [Continuous stage](scenes/section-zero/continuous-stage.json), its [picture and asset declarations](scenes/section-zero/stage), and unit-owned node groups mounted at named slots |
| Change the music bed, voice choice or master mix | [Soundtrack](scenes/section-zero/soundtrack.json) |
| Inspect the remaining film | [Continuation](scenes/section-zero/continuation.json) retains the existing Units 5–14 representation. |
| Inspect source provenance and intent | [Production notes](scenes/section-zero/production-notes.json) |

All include paths are relative to the entry file. The unit list controls playback order. Scene IDs follow the original storyboard and may differ from the number of the hosting unit. Keep those IDs stable. For example, U1-S4 opens runtime Unit 2. Moving a whole beat means moving its full record between arrays. Changing an object's box moves only that object.

## Timing and continuity

The loader expands the ordered tree, validates ownership and derives parent IDs and ranges. It sums durations once, then rounds the resulting boundaries to microseconds. Each beat ends where the next begins. The manifest duration is a cache. Playback derives it again on every load.

- `timing.src` selects a window on the original picture clock. It lets one camera and its objects continue across multiple beats. The source clock holds on its last frame when a beat is longer. A beat with no source needs its own visible content or an intentional blank. For a still, use equal source endpoints and positive `dur_s`.
- A voiced beat can use `timing.follow` with a clip ID and a signed `tail_s`. The default take’s speech end after trimming sets the duration before any pause. A negative tail lets a clip continue across the join. Switching the playback voice preserves the common timeline. Recheck every available take when replacing speech.
- `at` places speech onset for narration and file start for effects, both in beat seconds. Word offsets are relative to the clip’s speech onset. A scene key such as `["@B042", {"word_id":"B042.w04","offset_s":0.1}]` follows that word. A clip ID can replace the word ID. Twenty-one of these 49 beats have no active word table. Measure those cues before binding new effects.
- A beat’s `pause_after_s`, a scene’s `hold_after_s` and a unit mount’s `hold_after_s` extend the outgoing picture. They sum if all are supplied. Audio tails and continuous music can remain audible. An internal spoken pause belongs in the recording or between its local clips.
- `@scene_end` and `@unit_end` follow the last child. `["@scene_last","beat_end",-0.5]` begins half a second before the scene ends. `$joins` repeats a key pattern at each internal beat boundary. A voice cue, a scene edge and the camera’s source time serve different purposes.
- The score starts on its own grid. The first fill and its level changes stay together. A short edit can bypass the fill if the receiving cue would interrupt it. The fade into Unit 5 follows that cue. Extending the cut beyond available music requires a new fill. The inherited first gain reduction occurs 4.978 s after the grid join. The reference mix is preserved.
- The stage can use an optional slot for a removed unit. An optional modifier declares `requires_beat` or `requires_scene` when its target can outlive its trigger. Removing a trigger then leaves the underlying art intact. Update any required shared references at both joins. A dependency such as the B036 to B037 lighting transition may need explicit restaging when reordered.

## Try a small change

1. In [U4-S3](scenes/section-zero/scenes/U4-S3.json), change the `at` of `voice-b042` from 0.06 to 0.26. Both highlights and B043 move 0.2 seconds later. Other beats retain their local choreography.
2. To test a hold, add `"hold_after_s": 2` to the first unit mount. Unit 2 starts at 41.828 seconds. The score keeps playing. Revert the example after checking.
3. For a split, divide the source window, text and any affected clip and marker spans. Give the second beat and its clips fresh IDs. Trim each selected voice explicitly. B047’s WAV starts 0.430 s into the beat, so a 1.490 s file split falls at beat time 1.920 s. The [edit test](tests/editing.mjs) demonstrates the two source slices and an optional 1.77 s pause.
4. To add a unit, mount a new JSON file with an unused unit ID, ordered scenes and the assets it owns. An unshared image replacement gets a new asset ID and changes only the intended consumer. Preserve the old ID for other uses. Keep new content in JSON and media.

## Verify before review

Run these commands from this directory with Node and Python 3. They use disposable data. The optional fourth command compares the unchanged migration against the system directory from the reference checkout.

```sh
node tests/editing.mjs
node tests/preview.cjs
python3 capture/test_composition.py
node tests/editing.mjs /path/to/reference/system
```

For playback, use the branch link in the review PR. The default preview extends past Unit 4. Unit 5 begins at 5:36.307255. Inspect the camera and props just before and after both changed joins. Seek back and play through them again in both voice modes. Listen for speech overlap and score gaps. A valid timeline cannot decide whether a new camera move or spoken performance works artistically.

The test fixtures use this reference cut’s IDs and timings. Update expected values only after reviewing an intentional change. Keep the video-specific examples in tests and JSON. The HTML loads the generic JavaScript compiler. No media regeneration, preprocessing or MP4 editing is required for playback.
