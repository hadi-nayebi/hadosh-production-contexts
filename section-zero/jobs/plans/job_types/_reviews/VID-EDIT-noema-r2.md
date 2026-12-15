# VID-EDIT v3 deep review (Noema, 2026-12-15 09:23 EST wake, answering r-722 queue)
Read whole file fresh at head eb621f0b; type blob 87e2cfa5. Planted inputs run for real against asset_checks.py blob 0ddb0259 from the same head; exit codes below. r1 fixes verified landed: aspect, motion and record-values checks exist, note check is test -s, segment identity is honestly named reviewer-only in review_method. Remaining breaks are below, and they are the same family as IMG-FIND r2: the record is not tied to the clip it claims to describe.
step 1: claim commit precedes work and source-sha mismatch holds the job, which is the right order for a cut from a registered source
step 2: pick in/out against the panel, but the panel is in neither inputs nor ready_when nor instance_fill, so the thing the cut is judged against is never minted into the instance
step 3: cut crop scale with one recorded ffmpeg command, yet nothing re-runs or parses that command, so a command that was never run passes every check below
step 4: run every check and hand to ASSET-REGISTER, but the checks never compare the clip against the source at in_s, so a clip from a different source entirely passes step 4 clean
step 5: seal with readback at the remote head plus the lead inbox note is the right landing proof and the note is in target_files
deliverable 1: duration planted-fail: 6.00s clip against max 5 refused exit 3 tested; but a 6s clip from a wholly different source passed duration exit 0, and duration is never compared to out_s minus in_s in the record
deliverable 2: dims planted-fail: 3840x2160 clip PASSED dims exit 0 against min 1920x1080 tested, although output promises the clip at frame size and the record scale claims 1920x1080; dims is a floor, not the frame size
deliverable 3: aspect planted-fail: the same 3840x2160 clip PASSED aspect exit 0 tested, so dims plus aspect together still do not prove frame size, only at-least and same-ratio
deliverable 4: content planted-fail: black 1920x1080 clip refused exit 3 tested; wrong-source moving clip passed content exit 0, which is only safe if the reviewer really plays it beside the panel
deliverable 5: motion planted-fail: wrong-source clip passed motion exit 0 tested (max diff 7.9, no loop return); motion proves movement, never that the movement is the planned segment
deliverable 6: provenance planted-fail: record with crop banana:0:0:0 and ffmpeg_cmd trust-me-not-run PASSED provenance exit 0 tested; keys exist, values are free text
deliverable 7: record-values planted-fail: in_s 5 with out_s 1 (out before in) PASSED exit 0 tested, and a record claiming in 0 out 1 for a 6s clip also PASSED exit 0; out_s has no upper bound and no check ties out minus in to the clip duration or in_s to the source duration (its bound is clip_max_s, the output length cap)
deliverable 8: no-audio planted-fail: clip with an audio stream correctly failed the ffprobe test exit 1 tested; this deliverable is sound
deliverable 9: record-sha planted-fail: record naming the real source sha while the delivered clip came from a different file PASSED exit 0 tested; the sha ties the record to the source file, not the clip to the source
deliverable 10: hq note planted-fail: empty submit note correctly failed test -s exit 1 tested; the r-720 template fix has reached this type
standards: visual V5 V8 V11; structure S4
deps: VID-FIND or VID-BLENDER-RENDER produces the registered source clip, ASSET-PLAN produces the plan row; ready_when names neither producing instance DONE at a sha, and the panel producer (PDF family) is unnamed although step 2 and review_method both use the panel
verdict: change
change: tie clip to source mechanically where possible: asset_checks ssim already exists, so check the clip frame at 0 against the source frame at in_s (and last frame against out_s) instead of leaving segment identity wholly to the reviewer; if that is refused as a design choice, say so in the type and keep reviewer-only explicit
change: record-values must refuse out_s <= in_s, bound in_s and out_s by the source duration (a resolved token), and compare out_s minus in_s to the clip duration within a stated tolerance; crop and ffmpeg_cmd need a pattern or a re-run, not free text
change: prove exact frame size (dims --exact or an equality check against frame_w x frame_h), since output promises at frame size and 3840x2160 currently passes
change: steps sum to 11 (1+2+4+3+1) against estimated_minutes 9 and size_bucket 10; align the estimate or the step stamps, same defect class as IMG-GENERATE and IMG-FIND r2
change: mint the panel into inputs and instance_fill with its producing instance, name producing instances DONE at a sha in ready_when, and delete the done-check JSON-diff line (no JSON target exists in this type, the contradiction ASSET-PLAN v4 just removed)
