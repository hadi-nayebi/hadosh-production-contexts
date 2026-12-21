# Editing Section Zero, Units 1–4

The playable entry is [section-zero-b001-035.final.json](scenes/section-zero-b001-035.final.json). Its historical filename does not cap the film at beat 35. It mounts **four units, 20 scenes and 49 authored beats**. Unit 5 begins at 336.307255 s in the reference edit. The [continuation](scenes/section-zero/continuation.json) retains the existing format for Units 5–14.

The [editing review](EDIT_REVIEW.md) gives the comparison baseline, results and remaining limits.

## Start at the requested moment

Run `node tools/locate.mjs scenes/section-zero-b001-035.final.json 1:09.392`. The [worked example](tools/EDITING.md) changes only the visible galleon in a 0.8-second interval. The same guide covers guarded replacements, simple recording splits and recovery. Nothing in a plan is written until the apply step.

## Make a first edit

Preview changes on a working copy. From the system directory, put the following array in a new file called `plan.json`.

```json
[
  {"op":"hold","kind":"scene","id":"U2-S4","seconds":0.5}
]
```

```sh
film=scenes/section-zero-b001-035.final.json
node tools/edit.mjs "$film" plan.json > preview.json
cat preview.json
```

Check the files, joins, affected dependencies and timing deltas. B020 holds its outgoing picture, B021 starts 0.5 s later, and Unit 5 begins at 336.807255 s. The score keeps playing across the hold. Downstream timestamps update automatically. The [editor instructions](tools/EDITING.md) show how to replace a beat, scene or unit by ID, apply a reviewed revision, recover a failed write and move B043 across scenes. Direct JSON edits also work. Playback needs no preprocessing.

## Choose the owner

| Decision | Where to change it |
| --- | --- |
| Order of units or a pause before the next unit | The manifest's `composition.units` list. Put a boundary pause on the outgoing mount as `hold_after_s`. |
| Order of scenes, unit wash or vignette | The `scenes` list and `unit.visual` in [U01](scenes/section-zero/unit-01.json), [U02](scenes/section-zero/unit-02.json), [U03](scenes/section-zero/unit-03.json) or [U04](scenes/section-zero/unit-04.json). |
| Cast, blocking, camera choice and joins | The [scene file](scenes/section-zero/scenes) orders its beats. Use `visual.nodes` for scene layers, `$joins` for an effect repeated at internal boundaries, and `hold_after_s` to hold the scene. |
| Narration, wording, effect, cue, shot or pause inside a scene | Move the complete beat. A clip owns its voice choices, trims and word offsets. A beat owns its `signals`, `hits`, `visual.shot`, local nodes and `timing.pause_after_s`. |
| A prop changes in one shot | Use `visual.adjust` on that beat or change a local node. Declare a new asset ID if other uses must keep the old artwork. |
| A recurring object's identity or appearance | [Object registry](scenes/objects/_index.json), one JSON file per registered object. Use `object_id` and, where needed, `object_state`. Other drawings can still point directly to a shared asset. |
| A path across several scenes | [Stage plan](scenes/section-zero/stage/plan.json), [camera curves](scenes/section-zero/camera) and [continuous stage](scenes/section-zero/continuous-stage.json). Stage resources retain draw order and remain available if an owning voice or unit is removed. |
| Music, voice modes, ducking, master gain | [Soundtrack](scenes/section-zero/soundtrack.json). New audio, picture and geometry files belong in `scenes/assets/`. |
| Add another unit from scratch | [Direction study](scenes/direction-study.json) mounts a separate [unit](scenes/direction-study/unit.json) with its own two scenes, six beats, speech, camera, highlights and sound. The [insertion test](tests/direction-study.mjs) uses it without changing the main cut. |

All includes are relative to the entry file, including nested includes. Scene files hold a one-element array so the loader can splice them into the ordered list. IDs are durable. Storyboard numbering and runtime grouping can differ. For example U1-S4 opens runtime U02 and U3-S6 lives in U04. Use the lists to determine membership. The historical notes in [production notes](scenes/section-zero/production-notes.json) and older provenance fields do not schedule the film.

## Change timing without repairing downstream timecodes

The compiler expands includes, connects camera poses, resolves the selected narration and folds ordered durations into half-open intervals. A boundary belongs to the incoming beat. The scene, unit and film durations are derived. The top-level duration is an advisory cache.

- A voiced beat can use `timing.follow` with a local clip ID and signed `tail_s`. Moving the default take or changing its trimmed speech end changes the beat length once. A negative tail permits the line to carry over the picture edit. Switching voice modes keeps the common picture clock. The sequential speech policy rejects overlapping spoken intervals independently in each mode.
- `clip.at` places narration onset or an effect's file start in beat seconds. A pause inside a line belongs in that recording or between local clips. A pause between beats, scenes or units belongs on the outgoing container. Independently authored holds add. Silence in music or a still image is a separate decision.
- [Word timing](WORD_TIMING.md) covers 951 tokens. A scene key such as `["@B042",{"word_id":"B042.w04","offset_s":0.1}]` follows the word on the common edit. A pulse can also follow a different reading in the selected voice. Use `clock: "stage"` on an additive signal inside a local overlay when targeting a source-backed pulse. The original B020 overlay holds its sticker steady above a pulsing stage object. Changing that overlay's clock changes the look.
- For a local timing test, change `voice-b042.at` from 0.06 to 0.26 in [U4-S3](scenes/section-zero/scenes/U4-S3.json). Both highlights and B043 move by 0.2 seconds. A late cue outside its source window is rejected. In [U2-S2](scenes/section-zero/scenes/U2-S2.json), B013 and B015 each own one hit on the shared “eight” pulse. Either beat can move or disappear independently.
- Both shutter clips live on beats. The approved effects list accepts a new local name for an existing file only when both its path and digest match. Approve a genuinely new effect in the manifest. Do not strip the voice information from a narration clip.
- The first score fill stays on its own bar grid. A shortened edit can skip it. A longer edit can repeat the declared bars 25–68 with a beat-long equal-power crossfade. The outgoing fade, next cue and gain keys follow the receiving beat. The inherited gain dip 4.978 s after the first join is preserved.

## Keep the camera and props together

A shot selects a named performance, an offset and length **within that performance**, and two poses. Each of the 20 named rigs defines its own source origin and span. The four traveling rigs own reusable paths. The three-dimensional view includes eye, target, lens and projection center. A motion curve has local keys and one binding in the stage plan. Timing edits never rewrite those keys.

For the original art, the player lowers a shot into a source window on the shared animated stage. That stage still contains original prop animations and time maps. It is editable source, and it has dependencies. Each beat can reuse a range of the same performance. New shots can use entirely local nodes like the direction study. A source-backed hold freezes the end of its performance. Cutting off a mandatory camera path is rejected.

To move the shared galleon only in B014, merge this example into that beat's `visual` object.

```json
{
  "adjust": {
    "comparison-galleon-print": {"x": [[0,0],[1,50]], "opacity": 0.8}
  }
}
```

The horizontal offset reaches 50 pixels after one second. A declared contact shadow follows the image. The opacity multiplies the original. The adjustment resets on exit and on a backward seek. The same mechanism supports vertical offset, angle, scale and replacement of a single-image node's asset. A new image still needs an asset declaration. Use the locator to choose an active instance. Check that both the object and its shadow move in a rendered frame, then confirm nearby frames are unchanged. A style check alone can pass for a hidden element. A missing or ambiguous target rejects the edit. An internal 3D primitive belongs in its space definition.

When nonadjacent windows meet, a short dissolve uses one interpolated camera in the configured spaces. The named coordinate labels leave before the other set arrives. When poses differ, the compiler finds the shortest route by number of declared moves. It inserts silent travel and reports the extra duration. A path can run backward only when declared reversible. An unreachable pose stops the edit. A unit wash can follow a named motion, including an automatically inserted one. Deleting U4-S5 removes B048's voice while preserving the 4.039125-second screen entry into B049. Moving B043 after B046 changes three joins but adds no film time.

For a single shared take with a stationary view, [generate a split](tools/EDITING.md#split-one-recorded-line) from the WAV cut. For more complex splits, supply two complete records. Partition the shot, text, local effects, marker IDs and every selected audio source. The [B047 example](tests/edit-cli.mjs) splits 1.49 seconds into the WAV, 1.92 seconds into the shot. If the new cut is inside a traveling move, first declare the intermediate pose and the two paths. A new viewpoint or prop arrangement still needs an editorial decision.

## Reproduce the checks

Use Node 18+ and Python 3.10+ in this directory. The browser checks need Playwright, aiohttp, Chromium and the media. Set `CHROMIUM` to the browser executable if necessary. Use a clean checkout for the fixed-cut regression tests.

```sh
node tests/editing.mjs
node tests/edit-cli.mjs
node tests/locate.mjs
node tests/at.mjs
node tests/split.mjs
node tests/stress-edits.mjs
node tests/voice-pulses.mjs
node tests/preview.cjs
node tests/direction-study.mjs
python3 -B -m unittest discover -s capture -p 'test_*.py'
python3 tests/score-seek.py
python3 tests/joins.py
python3 tests/moment.py
python3 tests/seek.py --all-joins
python3 tests/seek.py --phone --all-joins
```

For a reference comparison, run `node tests/editing.mjs /path/to/reference/system` against Muse's 3e59ba8 cut or its 42fbe55 object reorganization. The comparison preserves timings, original editorial markers, assets, signals, score, rendered layer definitions and camera curves. New word tables and the removal of two unreachable animation keys are tested explicitly. The CLI writes only when given an apply command. Its tests use temporary copies.

To compare actual images and stereo sound, point the following commands to the unmodified reference system directory. Use the same Chromium build on both sides. The first command refreshes only the reference to avoid stale pixels after a jump. The candidate uses its normal paint path.

```sh
python3 tests/motion.py --reference /path/to/reference/system --repaint-reference-only
python3 tests/mix.py --reference /path/to/reference/system
```

Run `python3 tests/motion.py --reference /path/to/reference/system --starts --repaint-reference-only` separately for a strict boundary comparison. It reports the single double-exposure difference at B034 described in the [review](EDIT_REVIEW.md). Keep this check strict. The two neighboring control samples distinguish a rounding defect from a changed shot.

The browser tests accept `--assets` for an offline media subset and verify the files used at sampled instants. Use `--out` on the picture tests to retain screenshots. Inspect both sides of every changed join, hear both voice modes, and seek back to the same instant. A clean schedule cannot judge whether a new story order makes sense.
