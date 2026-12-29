# Production method and acceptance

## Arrowheads in the saved scene

A location marker teaches position before an arrow appears. In Unit 3 each of the first five two-piece markers hands over on the first visible key of its own cone. The later twelve pairs come from a linked Blender collection. Removing those local objects lets Blender rebuild them during library synchronization. Keep the overrides and key both render and viewport visibility off for the whole range. Unit 4 owns its geometry locally, so remove just the two meshes per anchor. Retain the empty anchors, their control children, all shafts, cones, hubs and transformed labels.

Run this rule after motion and before each shutter. Register the shared module in the input graph for units 3 and 4 only. A source change must invalidate both photographs. Both saved-scene checks run after reopening, before a scene enters the verified cache. Also check the conformed film and the two printed photographs. An in-memory preview can pass even when reopening restores the library geometry.

For a new visual baseline, regenerate the impacted scenes and true camera exposures with the old guard movie unavailable. Compare the uncompressed poses and continuous decode separately. Pin the verified baseline movie, decoded frame hashes and input hashes together for the quick reviewer. Exercise an unrelated edit, play through the join and restore the original bytes. Use the Chapter 1 README for current commands. The original R5 reference checks below preserve the earlier tests and are expected to detect the intentional change.

## The editable chain

A chapter owns rate, dimensions, unit order, durations, the continuous audio clock and the approved cadence. At joined frame 4105, for example, scene 3 is on frame 1 and the mix is at sample 6,566,400. Every cue resolves on that timebase. The editable object, affected evaluated frames, scheduled poses, printed image and encoded interval are separate records.

| Unit | Joined frames | Main authored source | Preserved exception |
| --- | --- | --- | --- |
| 1 | 1–1356 | GEN layout, animation, rigs and pencil proofs | Normalized camera controller. Keep the post-cut key at 1357. |
| 2 | 1357–4104 | GEN specs and the B016 label rule | Percent-scale camera rig. Retimed voice starts already applied. Base uses odd poses twice. |
| 3 | 4105–8188 | Map, grouped launches, register and exposure hooks | B033 exposes at 2964 while viewers see 2961. Pose 401 normally holds through 405. |
| 4 | 8189–10150 | Shared meshes, local placement, material slots, native property curves and flight controls | B040 exposes at 697 while viewers see 696. Preserve register alignment, the 1842–1861 shrink and CRT handoff. |

The primary source lineage is GEN #82 at 46f30a0, the common opening #83 at b65cc58, the extra pencil inputs at 20c5f47, and the two map contributions #86 at 266dd42 and #87 at 4a39f85. The later R5 data owns the creative values. Older label connectors were deliberately omitted. Unit 2's speech cue B016 starts at 1450. The visible type starts at 1576. Do not apply the superseded offset again.

`kit/build_unit.py` starts a factory-empty scene and runs settings, set, assets, layout, animation, appearance, camera, sound and evaluation. The scene modules use that contract. Shot-specific actions belong to the shot. A generated scene may be reused after its inputs and bytes have been checked. Historical finished scenes are comparison inputs only. The Unit 4 geometry and surface banks reject object, action, camera, image or scene dependencies. The Unit 3 prop library has an empty print binding before generation.

`inputs/assets.json` records the consumers of each input class. The receipt for each scene expands these rules into exact paths and hashes. Changes to unscoped assets or code conservatively invalidate every declared consumer. Short edit ranges are supported only where the governing control and its dependency interval are known. A new control must include both old and new interpolation spans and account for camera, occlusion, cast shadows, reflected light, visibility, drivers, parenting, shutter rays and downstream state. For uncertain support use the wider dependency until an evaluated comparison has bounded it.

`timeline.py` separates source, pose and exposure identities. `engine.py` validates bytes, seals completed work and checks the live source before committing generated scenes. `media.py` keeps picture, segment, preview and final-movie caches separate. For the corrected lettering it renders a feathered 832 × 72 border at (224,536) with eight samples. SMALLER, SIZE and LARGER have factors 1, 1.60 and 2.28. Full export reads the freshly encoded two-frame base and re-encodes the closed keyframe interval surrounding the title. Map pictures use the R5 four-sample 960 × 540 path, NLMeans, Lanczos and the original presentation holds. The joined AAC stream is copied unchanged. The release command reuses verified unrelated units and can re-encode an entire changed unit. A short compressed preview has its own GOP context.

## Evidence that can disprove the build

1. Keep the independent R5 film, archived Blender project, restored frames and previous photographs outside the generation directory. Recreate the historical assembly separately. The replay proves the approved inputs can be assembled.
2. Build the chapter from authored inputs on a clean filesystem. For a source-only copy run `python3 tests/acceptance.py /new/workdir --copy-only`. Use a new directory outside this tree. Hide the original workspace while generating and reopening the scenes. The isolated tests used a namespace containing only the copied source, system tools and a fresh temporary directory. A missing nested font, wrong camera length or library outside the package fails the check.
3. Compare both shutter exposures, all lossless poses, the two hold maps and all 10,150 decoded frames. Verify packet ordering, stream metadata, audio priming and decoded PCM. Inspect joins at 1356/1357, 4104/4105 and 8188/8189 and the approved exit. Inspect the three CRT contacts at 4159, 8234 and 9791. A different container digest alone cannot locate a picture difference.
4. Check every edit in a disposable project. Log the planned and actual changed poses, unchanged guards, cache hits, source and movie revisions and time. Restore before testing the next change. A changed decoded neighbor can come from the encoder. Compare the lossless picture first and record the extent of the coded change separately.
5. Before declaring completion, run a fresh full acceptance pass and inspect moving pictures with sound at normal and phone size. The test refuses to start in an existing or nested directory. It preserves its output on failure. For recovery, retain the directory, fix the cause, then use its local studio commands with its original cache.

```sh
python3 tests/acceptance.py /new/full-check --reference /path/to/Direction-01-04-Reference
```

The full suite requires a clean baseline before moving through the seven edit cases. Its logic must not be used as evidence of a successful run. The status report records the tests actually completed.

## Focused tests

| Command from the project root | Evidence |
| --- | --- |
| `python3 tests/plan_check.py` | Clock round trips, all flights, local controls, exposure support, stale receipts and asset scopes |
| `python3 tests/opening_review.py sign dolly size` | Real scoped reviews and undo in a temporary copy |
| `python3 tests/compare_opening.py /path/to/Direction-01-04-R5` | Independent opening compositor replay using the approved base and strip only |
| `python3 tests/color_check.py /path/to/Opening-picture.mp4 /path/to/Picture-03-R5.mp4` | Reject swapped color profiles even when geometry and clocks agree |
| `python3 tests/print_trial.py /new/print-check --reference /path/to/poses.json` | New and incremental B033 windows, independent clean edit and undo |
| `python3 tests/grid_change.py --reference /path/to/poses.json` | Shared width edit in a temporary grid library, both consumers and rollback |
| `python3 fixture/test.py` | Portable two-cue project, edit, recovery and repeat |
| `python3 tests/print_join.py /path/to/replay /path/to/reference /new/check` | Warm joined audit in a separate copy with only print 0.1 applied. Uses independently verified R5 pictures outside the freshly generated keyframe group. |

The opening, map3 and map4 Blender checks in `tests/` include invocation examples. Reference paths are explicit. Use `tests/map3_hold.py` for the local five-frame timing insert. Retain the archive and its independent reference hashes outside candidate generation.

## Reproduce the fast path

Run `python3 tests/warm_review.py` in an unedited copy of the private R2 package. It checks all seven scope forecasts, splits adjacent groups for two independent changes and rejects a modified shared asset, mix, film, frame index and nonlocal camera setting. Add `--edit hold` for a real edit in a temporary project, including a five-second preview, repeat, whole-movie check, independent luma measurement and exact restore. Use `--edit all` to repeat for all seven changes. Set TMPDIR to a writable disk with enough space. Keep the separate clean-generation comparison above.

The two clocks serve different purposes. At the Blender layer, a held pose is reused until a control splits its support. At the compressed layer, changing one picture can recode neighbors. `review_cut.py` selects closed H.264 groups. It replaces only those groups, verifies the new segments against continuous playback, checks the rest of the chapter against the independent frame index, and compares audio packet contents and timestamps. An experimental lossless encode passed a seek test and failed on continuous decode. Both checks are necessary. The separate `tests/visible.py` compares a changed subject against its generated PNG and the approved picture. Its signal thresholds are specific to the trial changes. They never modify the exact R5 comparison.

Use `python3 tests/listen_check.py --full` for sample and stale-output tests, and `python3 tests/audio_audit.py --movie out/Joined-review.mp4 --require-movie` for the joined review. Repeat with the actual source conform when available. The optional `--blender` probe is deliberately strict about arbitrary range seeks and can fail even when continuous audio passes. Keep the continuous mix as the sound authority. Use `studio.py listen` for exact excerpts.

Unit 3 checks have a separate regression in `tests/map3_subframes.py` with its Blender command at the top. The independent Unit 4 test runs with `python3 tests/arc_review.py /new/arc-test --reference /path/to/poses.json`. It renders a five-second baseline without the approved frames, then changes the crest and restores it. It compares decoded windows, the lossless source images, audio, the unmodified photograph and the real Blender work across restarts.

## How to reuse the method

Copy the small `fixture/` project and its scene module as the template. The fixture has two cues, a different stage and one reusable animated primitive. Its sparse motion runs through the same generator, planning, rendering, encoding, linked master and verification commands. Corrupting one byte in a picture while keeping its length unchanged invalidates the receipt. The fixture regenerates only that pose. This catches a file-existence shortcut that would let a stale image through.

For another chapter, keep the clock, resource graph, ownership rules, output receipts, rollback and comparisons. Keep the tray, workshop props, register and CRT choreography in the workshop. Model a shared grid as one library with occurrence-specific placement. Store a local origin as an animated transform with explicit dependents. Define a camera handoff using evaluated world matrix, lens, projection, view and outgoing frame. Recheck both adjacent boundaries after any change. Give a highlighted boat one stable path ID with per-shot label, visibility and color bindings. Include a photograph or a reflected highlight as a dependent when rays can see it. These are future design applications. No later production branches are inputs to this chapter.

The expensive part of local opening changes was usually evaluating a complete generated scene. Preserve the full verification for release. A future optimization can separate reusable rig verification from the changed interval only after proving the same camera and visibility results at every evaluated frame. Do not quietly disable those checks to improve the benchmark.

## Lessons from the second pass

- The first map pose and the ten-frame SIZE flight disagreed with the approved pictures even when the inherited scene opened correctly. A common source history cannot establish identical pixels. The authored visibility and material keys now have checks at both boundaries and on the evaluated graph. The preflight renders those frames.
- A private material on one object prevents a short ink cue from changing every user of the shared ink. Distinct photograph and display clocks preserve an off-cadence shutter. The exposure test must follow the image onto its printed surface.
- Keep the encode preset in the movie identity. Changing it alone must preserve every pose and shutter signature. The planner tests that separation. A verified finished review also survives the deletion of intermediate pictures. Its saved receipt records the original work. Reuse reports the work done now. The temporary edit suite discards a pose and repeats the review to test this.
- An artist proposal can contain an invalid property type. Validate it before creating an undo record. Verify that a numeric change can survive the precision of its target. A changed coded group still needs an independent check of the intended subject.
- A source-based command may trigger a scene rebuild even for one picture. Include that time and every new exposure in the preview forecast. Exclude other loads and separate failed jobs when calibrating normal runtime. Retain interruption costs separately for planning.
- A continuous mix can be correct even if an editor rounds a range start. Use the exact sample extraction path to evaluate a local sound change. Retain one sample clock and the original compressed stream for picture-only work.
