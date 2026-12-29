# Chapter 1 · First production checkpoint

Historical record. See [READINESS.md](READINESS.md) for the subsequent checkpoints and current review scope.

28 December 2026 · Direction workshop · Units 1–4

**Use R5 as the approved film.** The four linked scenes are generated and editable. The creative lock, sound recordings and later production branches remain as received. This checkpoint does not certify a newly generated full film. A release would require the unchanged build and edit suite in METHOD.md to pass.

Extract the entire package and open `Chapter-1.blend` for editing. Its four live cameras move continuously until the release cadence is applied on export. The master carries the approved mix. For the shortest test, follow the seven control examples in README.md. For an immediate side-by-side check, compare `evidence/B033-original.mp4` with `evidence/B033-edited.mp4`. The trial edit is absent from the delivered source.

## What works now

**Historical replay passed.** Restoring the two map caches, re-encoding them with the old recipe and assembling them with the approved opening and AAC reproduced the exact R5 file. Its SHA-256 is `3b863ffd991ef39dfe863a0d825605bc072f6cb4d57d6c60b28cb0b831397647`. The independent comparison found zero different frames across all 10,150, with matching packet timing, metadata and decoded stereo PCM. This verifies the rollback path.

**One edited full-length assembly passed its containment test.** The B033 test used 50 newly generated poses across joined 7080–7329 and the verified replay outside that encoding group. Of those poses, 36 matched R5 and 14 differed as predicted. The changed poses occupy 70 displayed frames at 7085–7154. Compression changed all 250 decoded frames in the group. The remaining 9,900 matched and the AAC payload and clock stayed identical. The test assembled a warm edit from known pictures. It did not regenerate the rest of the film.

I inspected small-screen stills on both sides of the three joins, the three CRT contacts, the test edit and the last frame. The tray, map, labels and final orange point match the expected sequence in those samples. The full film still needs a normal-speed device review with sound.

| Test | Observation |
| --- | --- |
| Isolated generation | Two builds began with an empty output tree, no image cache, no previous master and no access to the original workspace. The second linked four generated scenes and 13 libraries with one mix across 10,150 frames. Both shutter images were generated anew. |
| Opening | The sign at local 995 and base at local 1 match the supplied original scenes rendered on this machine. B016 crops at 1594 and 1933 match the R5 strip. Replaying the label recipe with historical inputs reproduced all 4,104 coded pictures. Its container digest differs. |
| Unit 3 | The rebuilt map matched 2,404 common motion channels at integer frames. Nine curve definitions differ. Subframe equality remains unverified. The checks covered 759 flight positions, 12 pins and CRT contact at joined 4159. A galleon edit changed its Z trajectory only at local 181–218. |
| Unit 4 | The builder uses the shared set, including 576 matching workshop meshes, 39 dictionary meshes and 51 plane meshes. It no longer needs either historical finished scene. All 4,157,478 evaluated channel values and the transforms, colors and visibility of 1,400 objects at 30 sampled frames agreed. The 36 question-mark poses and 10 probes covered 44 distinct exact R5 images. |
| Local camera and type | One sign frame, one two-frame camera hold and one two-frame SIZE hold reached the actual review encoder. The edits changed 15,268, 517,598 and 1,594 source pixels respectively. The camera test is outside the lettering strip. Each retained the guard picture and audio payload. All three undo operations restored the original preview and scene with zero new renders. |
| Shutter dependency | All 30 fresh lossless poses in the five-second B033 window matched the independent hashes. A print shift of 0.1 changed all 14 predicted printed poses. Both the incremental and independently rebuilt edited windows produced identical RGB and identical MP4 bytes. Undo restored the original movie bytes and the audio did not change. |
| Temporal precision | Evaluated Unit 4 arc changes affected only the mark's position on frames 1569–1602. Launch and landing held. Both builds had zero register drift across 519 checks and passed 40 clearance checks. The Unit 3 insert split pose 401 at frame 403. Reverting it restored the five-frame clip byte for byte. |
| Shared asset | Quadrupling the grid width attribute in a disposable library invalidated exactly Units 3 and 4. Both sampled renders changed. Reverting the file restored the exact original RGB hashes with no new renders. |
| Transfer and recovery | A fresh two-cue project built eight poses. Editing its first cue required three poses. Undo restored the original movie. A same-size corruption required one render. The next build required zero. A Blender custom-property edit was captured and restored to the exact Unit 1 source bytes. |

## What still prevents sign-off

**Unit 2 frame 1 is the first known raw discrepancy.** Against the original archived PNG, both the original scene rendered here and the rebuilt scene rendered here differ in 1,105 of 921,600 pixels. Of those, 1,104 differ by one level. At zero-based (313,131) the archived RGB is (220,173,93) and this machine gives (252,203,115). The largest channel error is 32. The two local renders match each other exactly. The original Blender log identifies build 32f5fdce0a0a. The available executable reports 4.3.2 with an unknown build hash. The evidence points to a difference shared by both local runs. It does not establish its cause, scope across Unit 2 or the first differing decoded frame. No tolerance has been substituted. Reproduce this one pose on the original runtime before accepting a renderer change.

Changing the CPU thread count to 1, 2, 6 or 8 produced the same local RGB hash each time. Match the archived RGB hash `c93c4cf970ed91008f4d2e94127b4b08c6a67eb116babcb824ec8e2a167d38ad` first, then check a batch across different lighting and camera positions. Use the same source scene and switch the executable and its bundled libraries together. Record the executable digest, CPU, enabled features and render settings alongside each result.

The current checks do not establish all 5,726 regenerated picture poses, two additional exposures and the complete fresh 10,150-frame conform as one passing run. The independent reference hashes for the map units still need comparison against every newly generated pose. Every local edit needs a joined before/after comparison and a restored full-film comparison against this fresh baseline. Real-time viewing and listening on target devices, including the exit against the approved following entrance, remain open. A phone-width inspection is a size check only. The approved continuous mix is the editing and playback authority. This edition does not reconstruct individual narration or music stems.

## Timing calibration

Measured wall time on a shared CPU host. Concurrent checks compete for cores. Machine times are inclusive of their own substeps. Adding nested waits or overlapping agents would overstate elapsed work.

| Operation | Earlier estimate or observation | Measured result | Next planning figure |
| --- | --- | --- | --- |
| Generate and link scenes with fresh shutters | First isolated run 481.4 s | Second run 610.7 s, 27% longer | 8–11 min under comparable load |
| Reopen and check the new files | First run 57.7 s | Second run 42.1 s | 40–60 s |
| Repeat scene build | First run 0.58 s including startup | Second run 0.30 s | Under 1 s on this host |
| Unit 4 arc, all 36 poses | 58.7 s with eight threads in the handoff | 450.8 s with two threads under load | Budget 7½ min for this loaded two-thread case. The two machines or loads are not interchangeable. |
| Five-second B033 review from empty | No prior measured end-to-end time | 498.9 s, including 372.3 s for 30 poses | 8–9 min with similar load |
| Same window, one photographed change | 300 s predicted from the first pass | 327.5 s, 9.2% over. 14 draws, 16 hits, 31.9 s encoding | 5½–6 min for comparable exposure edits |
| Encode the edited five seconds with all pictures present | Earlier pass 20.24 s | 21.04 s, 3.9% longer | 20–22 s under similar load |
| Identical preview | 7.33 s when only pictures and the segment were cached | 0.50 s and 0.59 s after caching the assembled preview, then 0.93 s and 0.83 s under load | About 1 s on a warm local copy |
| Another 250-frame group around B033 | 22 poses present, 28 missing | 136.2 s rendering the missing poses at six threads plus 27.2 s encoding | 4.9 s per missing pose in this batch, plus separate encode time |
| Warm full-length proof | All 50 poses and the replacement group ready | 17.68 s to assemble, 112.70 s including full comparison | Approximately 2 min with these prerequisites |
| Repeat full-length proof with the replacement group to encode | Retrospective estimate using the prior 112.70 s plus 27.18 s for encoding | 163.81 s overall, 17.1% longer. This includes 29.33 s encoding. The edited MP4 was byte-identical to the prior test. | Allow 2½–3 min with pictures ready |

The historical Unit 3 and Unit 4 video files took approximately 19 min 8 s and 18 min 45 s respectively from creation to last write. This was encoding from recovered pictures. Source generation, preloading, rendering, transfer, independent validation and troubleshooting are separate costs. The table measures successful invocations, excluding separate retries.

`python3 studio.py times` compares a completed task to the median of up to five comparable previous observations. It records the signed percentage error and updates the median for the next attempt. It separates picture renders, encoding, assembly and already finished previews. A repeat under load took 0.828 s against 0.934 s expected, 11.3% faster, giving a new median of 0.881 s. A different host or concurrent workload can change the result substantially.

The short opening probes took 60.1 s for the sign, 212.8 s for the camera and 144.1 s for the lettering through image generation. Add 2.6, 3.3 and 5.4 s respectively for those very short reviews. Do not use these single-pose measurements as five-second preview times. During the camera edit, scene generation including all-frame verification accounted for about 180 s. This is the most promising optimization to profile next.

The handoff budgeted 28–48 hours. The independent assessment increased that to 32–54 hours, midpoint 43, for one experienced person's effort. The overlapping implementation and test runs reached this working checkpoint in about 50 minutes of elapsed time, excluding the earlier assessment and the gap between sessions. Parallel agent runtime cannot measure those labor hours. The remaining technical work is provisionally 10–20 active engineering hours once a compatible opening runtime is available. Allow 3–7 for opening parity, 3–5 for coverage and performance work and 4–8 for independent comparisons, playback review and the final release record. The unresolved runtime may add investigation. None of these figures includes unattended rendering. Re-estimate after the first exact Unit 2 base match and the first full cold batch.

For machine planning, the handoff's 1.3-hour map estimate does not describe this loaded host. Applying the observed 30-pose Unit 3 rate and the 36-pose Unit 4 rate to their respective 1,587 and 1,337 poses gives about 10.1 hours for these maps at that contention. Applying the separate six-thread batch rate to all map poses gives about 4 hours. Both are projections from small samples. The opening has 2,730 full pictures and 72 cropped poses. The isolated 4.05 s and 4.13 s probes imply roughly 3.1 hours for the full pictures alone, with much longer waits observed under contention. Calibrate with representative local batches before reserving a render window.

## Lessons and safeguards

- A second encoder can spread visible differences past the source support. B033 changed 70 displayed source frames. In its separately encoded 150-frame review, decoded differences ran from joined 7085 through 7189. Track both kinds of change. Never infer invalidation solely from the compressed file.
- One earlier rollback restored 1.6 in place of 1.60. The control was numerically equal. Retaining the exact source text now restores its original digest. The three source edits were rechecked.
- A single tag rule initially rejected a fresh map encode. The original R5 map streams specify limited range and the BT.709 matrix but omit the two extra fields carried by the opening. The guard now compares each profile independently and rejects a swap. All 30 pictures were reused for that retry.
- A historical scene can contain the last photograph even when its source changed. Remove that embedded dependency before generation. Test shutter time separately from the currently presented hold and compare an independent edit against the incremental result.
- Keep source, generated files, reference material and experimental changes separate. The evidence directory contains the small before/after clips, timings and checks. Its files are never input assets.
