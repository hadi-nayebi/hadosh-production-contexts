# Chapter 1 · Clean arrowheads

**Private review copy, 29 December 2026.** The change requested after R2 removes the visible two-part markers from arrow tips in the workshop. The first two units already had pointed heads. Their existing renders and both opening encodes were reused. Both map units and both exposures were regenerated from the shared source. All seven supported edit controls remain available. Neither the source generator nor the saved master needs a previous finished scene to create either map.

Use the current README for startup, local edits and verification. The private archive stores current test records under `evidence/current/`. An edit outside the seven controls can require a source change and a new baseline. Measure local speed with `studio.py estimate` on the actual renderer. Historical timings and scores below cover the earlier development checkpoint.

## December 29 checks for the current cut

The direct comparison is against Fresh R2, which supplied the frame marked for correction. The R5 picture differences already reported for Fresh R2 remain outside this edit. Retain the earlier R5 master as the historical reference.

| Check | Observation |
| --- | --- |
| Unchanged opening | All 4,104 decoded frames of Units 1–2 matched Fresh R2. |
| Rebuilt maps | Compared 1,587 original and new Unit 3 pose pairs and 1,337 Unit 4 pairs. The first change in the underlying art is at joined frame 5480. The encoder also changes pixels in some neighboring frames. |
| Timing and audio | 10,150 frames at 30 fps. All presentation times, compressed audio bytes, audio packet timing and decoded PCM matched Fresh R2. |
| Saved scenes | Both photographs came from the corrected cameras. Both scene checks passed after a Blender restart. The Unit 3 test detected four deliberate visibility errors. Unit 4 retained 1,374 objects and matched all 4,088,808 sampled values on surviving curves. |
| Local edit | All seven control plans and rollback forecasts passed. The one-frame label change at 4507 needed one new pose. It was visible in the joined review. Undo restored the original scene, Blender master and movie byte for byte. |

The five-second clip took 38.4 seconds instead of the forecast 48.3. The checked join took another 73.1 seconds, for a combined 111.5 seconds versus an estimate of 158.3. The measured command times exclude the deliberate replay and failure tests. The second clip request took 1.0 second and the undo command took 0.54 seconds. These are single-run observations for the hold control. Retain a 2–3 minute allowance for this edit and review while collecting further local runs.

The two map units took 122 minutes from the main render launch through master verification, 12 minutes above the 90–110 minute estimate. On a similar shared machine, reserve 125–150 minutes for a comparable two-map rebuild, plus transfer and review. Keep long runs on persistent storage and save the checked movie before running additional edit trials. A temporary cache can disappear on a host restart.

## Earlier R2 assessment

The following notes describe the initial R2 checkpoint before the later full render and the arrow correction.

---

# Chapter 1 production readiness

28 December 2026 · Direction workshop · Units 1–4 · Production tools R2

**88/100 for the whole system. The requested threshold is above 90.** Keep R5 as the approved viewing copy. Seven measured local changes reached the joined film and reversed exactly. A new render from source differs from the approved pictures in Units 2 and 4. No replacement film, release or merge is authorized.

For a one-frame label change, budget about 48 seconds for a five-second review, then roughly two minutes for the checked chapter. An already finished review clip returned in 0.96–5.33 seconds across these trials. The measured controls cover the sign, camera, SIZE lettering, galleon, print, single-frame accent and question mark. Other edits can require broader renders and have no measured turnaround guarantee.

The operating guide, source and evidence paths below are relative to the folder inside Chapter-1-Production-R2.zip.

## What an editor can do now

Extract the private R2 package into a new writable directory. Read README.md and work in a copy. For a one-frame change at joined 4507, run these commands in the directory containing studio.py.

```sh
python3 studio.py inspect 403 --unit 3
python3 studio.py edit hold 0.1 --apply
python3 studio.py estimate hold
python3 studio.py quick hold
python3 studio.py estimate hold
python3 studio.py review-cut
python3 tests/visible.py . hold
python3 studio.py restore
python3 studio.py review-cut
python3 studio.py verify
```

The first review is the five-second file printed by `quick`. The new pose occurs at clip frame 76. The joined review is `out/Joined-review.mp4`. A warm review uses verified unchanged context. A release build uses generated pictures. They are deliberately separate. Never move a review file into the release cache. Open `Chapter-1.blend` for the editable camera timeline. It uses the continuous curves. Apply the release hold plan through the production commands.

## Measured local editing

All times are seconds on a shared Linux CPU. Allow for a different workload, edit or machine when planning. “New clip” measures the five-second command with missing pictures, after applying the value. “Replay” measures the time for the same command to return a verified cached file. It excludes viewing time. “Join” is additional wall time for the joined review after that clip, including any remaining pictures and a continuous comparison. “Undo” includes restoring the control and obtaining the approved joined movie again. The measurements exclude writing the request, inspecting the film and time in the queue.

| Trial | New poses for clip / total | New clip | Replay | Join | Undo |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 · Sign lift | 20 / 20 | 311.4 | 2.77 | 193.5 | 5.85 |
| 2 · Camera | 3 / 3 | 159.1 | 0.96 | 121.3 | 1.82 |
| 2 · SIZE | 22 / 72 | 84.1 | 1.05 | 188.5 | 1.70 |
| 3 · Galleon | 38 / 38 | 611.5 | 5.33 | 233.9 | 4.43 |
| 3 · One-frame accent | 1 / 1 | 41.4 | 1.23 | 129.0 | 3.38 |
| 3 · B033 print | 14 / 14 | 180.4 | 2.08 | 125.5 | 3.61 |
| 4 · Arc | 34 / 34 | 213.8 | 2.13 | 127.1 | 1.60 |

The table uses the latest successful comparable runs starting before scene preparation. For the photograph, it includes the exposure. The later recovery run below starts from a different cache state.

Four separate one-frame trials took 55.1, 63.1, 40.9 and 41.4 seconds. The second was 14.4% slower than the first. The latest finished 24.9% faster than the preceding median of 55.1 seconds. The next estimate is 48.3 seconds, with 41–63 seconds observed. For SIZE, two short-clip runs measured 94.2 seconds internally and 84.1 seconds at the command line. Use roughly a minute and a half on this machine. With just one observation, treat a number as an initial planning value.

Earlier full-width B033 previewing from generated pictures cost 327.5 seconds against 300 seconds budgeted. A separate direct review using verified surroundings took 180.4 seconds. The earlier galleon picture job took 460.5 seconds with two restarts. Two equivalent galleon clip commands took 188.5 and 611.5 seconds under different load. The second missed the first observation by +224.5%. The next estimate is 400.0 seconds. Retain both bounds until more observations are available. The operations differ in cache state, thread count and system load. These differences do not establish a fixed speedup.

An interrupted sign trial sealed 15 of 20 pictures before termination. A new trial in another disposable project starts empty. In a persistent project, reuse the same directory so those pictures survive.

The full B033 trial predates the final SIZE ink correction. In a separate test after interruption, the current B033 scene and exposure were already complete. Rendering the remaining 14 pictures and making the clip took 131.4 seconds. A repeat took 1.16 seconds. The joined verification took 111.5 seconds more. After removal of one intermediate pose, the verified movie and short clip returned without rerendering. Undo and restoration took 2.52 seconds. The five generated scene files, master, both photographs, Unit 3 control file and approved movie all returned to their original hashes. See `evidence/r2/print-recovery.json`.

The SIZE preview needs 22 strip poses. The joined change needs all 72. The photograph test has an extra B033 exposure. The galleon and one-frame accent leave that image alone. The question mark moves through 34 interior poses between two fixed endpoints. The earlier 150-pose source window took 1,253.8 seconds including two interruptions. The next run changed 34 poses and retained 116. The direct source preview with all surrounding pictures generated took 218.8 seconds. That result covers a fully generated question-mark window. The table uses verified surroundings.

A one-frame edit can require recoding 250 frames. The full movie check compares the independently encoded sections against continuous decode, all pictures outside the recoded groups against R5 and all AAC packets and timestamps against the approved stream. Each of the seven trial subjects was checked independently within its affected interval. In the smallest print check, one inspected image had only 41 strong pixels. Checking the full set of 14 printed poses gave 447 strong pixels under the original threshold. The test measures the subject separately from the codec. It cannot guarantee a visible result for every arbitrary value.

The estimated time from the start of the one-frame clip through the joined review is 158.3 seconds. Four measured pairs span 135.1–180.1 seconds. For SIZE the only pair took 272.5 seconds. The `clip_plus_join` figure already includes both commands. It uses the median of paired timings, keeping each preview with its own subsequent join. A direct join can have a different cost.

The estimator groups current work by layer, effective threads, number of missing pictures, scene preparation and new exposure. It uses the median of up to five comparable local runs, then measured development trials where available. An unfamiliar case stays unmeasured. The `times` command reports the previous estimate, actual duration, signed error and revised estimate. Partial jobs, new renders, ready pictures and finished clips have different costs. Inspect the receipts under `evidence/r2/direct/` to reproduce the calculations.

## What changed and why

- One source tree based on Unit 1 GEN generates the four scenes, the separate Unit 2 base, both photographs and a linked master. Each scene keeps its own frame clock. The chapter owns the 30 fps presentation and one stereo mix. Previous completed workshop scenes are absent from the input list.
- Unit 1 edits reach the original animated handles. Unit 2's normalized camera control reaches the base outside B016. Its lettering uses the approved scale factors of 1, 1.60 and 2.28. The speech cue at joined 2806 and the first visible type at 2932 have separate preview targets.
- Unit 3 now reproduces the first transparent spindle state and the brief black SIZE ink during local 120–129. The spindle changes visibility at frame 2. Six constant color tracks belong to that label alone. Guard frames 119 and 130 remain cream. The fixes are editable source cues. No altered pixels are imported.
- Unit 4 retains the approved local camera and CRT animation on the shared workshop. Generated checks measured zero drift in 519 register checks and verified clearance at 40 flight frames. An intentionally invalid crest of 719 was rejected before any animation poses were rendered. The tested arc returns to 294. The 13 visual markers locate actions, with no claim of word-level alignment.
- Capture rejects invalid property types and stale scene revisions. A distinct decimal that collapses to the previous Blender value is rejected before rendering. Changing the encode recipe preserves pose and photograph identities. The film revision still changes. Sealed reviews can be reused after intermediate pictures have been discarded. A conflicting or damaged input cannot be quietly accepted as new source evidence.

## Sound, narration and music

The approved 48 kHz stereo mix contains 16,240,000 sample frames per channel across 10,150 pictures. The FLAC and AAC scans both gave −14.6 LUFS and −1.7 dBTP with a 3.8 LU loudness range. No samples clipped. No digital zero runs of at least five milliseconds or isolated impulse candidates were found. Across the three joins the largest 100 ms level change was about 0.43 dB. Listening in overlapping sections did not identify an unintended music cut. The Unit 3 score restart at joined 4105 was intentional. The immediately adjacent 100 ms levels moved by +0.16 dB. The two shutter accents coincide with the photograph beats.

At 4:14.8 a quiet 100 ms interval lost 7.37 dB in the 300–3,400 Hz band when folded to mono, with only 0.285 dB loss across the full spectrum. No evidence justified remixing this passage. These measurements cannot separate voice and music in the combined signal. No music or voice was replaced, regenerated, normalized or retimed.

Blender's range mixdown started a sample late in 3 of 15 probes and returned an extra frame of tail. That is an editor seek issue. `studio.py listen` now reads the continuous FLAC directly. All 20 sample-range checks passed, including the three problem positions. The tests rejected 21 invalid cases. For an exact excerpt use this command. Avoid stitching together arbitrary sequencer exports. The master mix is available. Separate voice and score stems have not been independently verified.

I inspected the joins, both photographs, flight contacts, representative edited subjects and final computer entrance at full or reduced viewing size. Continuous timed decode with audio and a 480 × 270 scale ran in 338.556 seconds for a 338.333-second program. All 10,150 frames passed without a drop or duplicate. This test used a software output sink. It cannot evaluate phone speakers, screen brightness or device-specific sync. Physical playback remains unverified.

## Exact comparison and limits

The approved movie and historical assembly match SHA-256 `3b863ffd991ef39dfe863a0d825605bc072f6cb4d57d6c60b28cb0b831397647`. The independent reference check verified all 10,150 decoded frames, native packet timing, stream format, audio payload and decoded PCM. This establishes recovery of the approved movie. A full replacement must independently pass on newly generated pictures. The full 5,726-picture build, both exposures and the resulting film have not passed as one clean run. The first known raw discrepancy is joined 1357. Untested earlier pictures remain unverified.

The initial 17-pose diagnostic took 227.5 seconds. All 14 Unit 3 poses matched. Unit 2 pose 1 and Unit 4 poses 101 and 466 failed. The expanded diagnostic repeated the same source checks and added the two early origin poses and both measured extremes. The second isolated run took 267.7 seconds. It reproduced all 17 earlier results and failed at the four additional poses. These seven failures belong to the targeted test. The extended scan below covers additional failures.

| Unit and local pose | Joined presentation | Measured difference from the archived raw image |
| --- | --- | --- |
| 2 · 1 | 1357–1358 | 1,105 of 921,600 pixels. 1,104 differ by one level. Peak channel difference 32 at (313, 131). |
| 4 · 47 | 8235 | 10 pixels, peak channel difference 76. |
| 4 · 51 | 8239 | 11 pixels, peak channel difference 51. |
| 4 · 101 | 8289 | One of 518,400 pixels, peak channel difference 2. |
| 4 · 153 | 8341 | 45 pixels, the largest count in the extended scan. Peak channel difference 82. |
| 4 · 291 | 8479 | 4 pixels, peak channel difference 158, the largest peak in the extended scan. |
| 4 · 466 | 8654–8658 | Eleven of 518,400 pixels, peak channel difference 119. |

These are pre-encode comparisons. They do not identify the first differing compressed movie frame. The original Unit 2 GEN scene and its regenerated base agree on this installation. The original archive carries Blender writer ID `32f5fdce0a0a`. The historical rendering executable is unconfirmed. Original and rebased libraries, thread settings, CPU kernels and acceleration options did not restore the archived image. The largest outlier is near two nearly coplanar gold strips. Its exact cause remains open.

The saved Unit 4 R5 scene and generated scene agree here at local 101 and 466. R3 and R4 match the locked pictures. Removing the 34 historical connector meshes alone reproduces both deviations without changing the 1,400 retained objects. The renderer's intersection ordering is a plausible cause. It has not been proven. Reintroducing those connectors, adding invisible proxy geometry or applying a pixel correction would undermine the handoff. None is in the production source.

The extended scans checked 547 of 1,587 Unit 3 poses and 292 of 1,337 Unit 4 poses. All 547 sampled Unit 3 poses matched. Unit 4 had 207 matches and 85 differences of 1–45 pixels per image. The first Unit 4 raw difference was local 47, joined 8235. Ten pixels differed around the origin, with peak channel difference 76. The new generator matches the archived R5 scene at 47 and 51. R4 renders the reference pictures. An origin pin and a compass cap have nearly coincident faces at the affected rays. The measured comparisons, changed-pixel counts, peak differences and affected display intervals are in `evidence/r2/map-audit.json`. The diagnostic probes above and this scan overlap. Do not add their counts.

**What survives compression.** Two independent 292-picture Unit 4 clips used the same production recipe. One used approved raw images as a control. The other used new renders. The first decoded difference was joined 8234, one frame before the first raw change. The two clips differed on 247 decoded frames through 8480. At 8234, 133,673 of 921,600 luma samples differed. The mean absolute luma change across that picture was 0.275 levels and the peak was 24. Interframe compression can spread a source difference outside its original interval. The control still matched the approved film exactly through 8451. Its last 29 frames differed from the film, consistent with the shorter encoder context. This experiment does not locate the first changed frame in a complete new chapter. See `evidence/r2/controlled-encode.json`.

Each scan began without an inherited render cache. The Unit 3 pass began before the change separating encode and picture signatures. The input audit checks its renderer, authored data, settings and libraries against the packaged revision. Its only changed inventoried file is the timeline module. The hold schedule is checked independently. Unit 4 is from the packaged scene build. The archived R5 movie and recovered pictures were never supplied to either renderer. Every unchecked pose stays unverified.

Use the included source-only preflight before an expensive render. A compatible renderer must pass on the original scene and the regenerated scene. Next run the full acceptance suite in METHOD.md, including every source pose, both shutters, independent hold plans, all joined edits, undo and full decoded film comparison. Keep the independent originals outside the working directory. Use the verified copy of the index in `verification/` for routine checks. No tolerance has been relaxed.

## Readiness assessment

These points assess readiness. They are not a percentage of correct frames. A known failure to regenerate locked imagery blocks release at any score.

| Area | Points | Evidence and limits |
| --- | ---: | --- |
| Editable GEN source and master | 19/20 | New isolated scenes and photographs, linked cameras and artist capture. Continuous Blender motion needs the hold recipe for delivery. |
| Local changes, predictability and recovery | 28/30 | Seven joined trials, exact restores, corruption and interruption tests. Timing coverage extends to these controls. Other source edits can rebuild larger intervals. |
| Approved sound preservation | 15/15 | Locked stream, clock, decoded samples, exact excerpts and three joins verified. This scores preservation of the mix. Independent stem editing is unverified. |
| Portability and method | 15/15 | Isolated regeneration, pinned inputs and a different two-cue fixture exercised the shared builder, repair and rollback. |
| Rebuilding and inspecting the complete film | 11/20 | Exact historical replay, partial source matches and real-time software playback. Fresh raw differences, incomplete source coverage and target-device checks prevent sign-off. |
| **Whole system** | **88/100** | **Working edition. Keep R5 authoritative.** |

To pass the release checks, first reproduce the original Unit 2 sample using a confirmed historical Blender build with its libraries. Independently resolve the Unit 4 intersection differences within the current scene contract. A change of executable alone is no guarantee. Then run the clean acceptance and target-device checks above. Any diagnosis must explain the first differing raw and decoded images and verify the correction beyond the individual samples.

The original plan allowed 28–48 active engineering hours and the first assessment allowed 32–54. Those are one-person estimates. Concurrent machine time is not a measure of person-hours. The earlier checkpoint estimated another 10–20 engineering hours, contingent on the renderer. Seven end-to-end reviews, timer calibration, playback analysis, subframe checks and source repairs now narrow that work. Historical sampling remains an open research and compatibility cost. After compatible renders are demonstrated, budget another 4–8 active hours to repeat the independent full acceptance, document differences and check target devices. Unattended rendering is additional. This estimate remains provisional until a first complete matching cold build.

Through this report, R2 took about 113 minutes of elapsed work, including parallel jobs and recovery after two workspace interruptions. The earlier checkpoint took about 50 minutes. These figures exclude the prior assessment, time between sessions and final archive transfer.

The handoff projected 1.3 hours for the two maps. The first checkpoint projected 4–10 hours under load. The larger samples averaged 5.004 seconds for each Unit 3 pose and 6.871 seconds for each Unit 4 pose. At that rate, allow about 4.76 hours to render the two complete maps sequentially, or 3.44 hours for the 2,085 poses outside these two scan prefixes. This excludes the opening, encoding, interruptions and checks. The estimate applies to the measured shared CPU load. Fix the known differences before starting a complete new run.

## Evidence and transfer

The folder `evidence/` preserves the earlier proof set. `evidence/r2/` contains the new receipts, including diagnostic failures. The short trial clips contain disposable changes and are excluded from all source and build inputs. Use the revision, scope and timestamp on each receipt. Earlier timings and intermediate results remain evidence of those particular runs. They do not certify an untested revision. `verification/` contains the independent reference index and verifier. `SHA256SUMS` covers the private delivery.

The fixture in `fixture/` uses a different set, one reusable moving primitive and two cues. It exercises the same planner, builder, cache repair, assembly and verification. METHOD.md explains how to give another project its own camera handoff, local origin, shared asset and highlighted path. No later production scene or branch was migrated.
