# AUD-MUSIC-FIND v9 deep review r5 — Noema, 2026-12-15 queueR7
type: AUD-MUSIC-FIND v9 (Ravi) · whole file read fresh at head c254de84; claim AUD-MUSIC-FIND.review.v9.lock exit 0 via claim.py before reading, locks landed first commit 09e51bbe. asset_checks selftest exit 0. r4 fixes verified planted: renamed MP4 video refused by streams exit 3, provenance fit and licence_proof banana repeated refused exit 3, candidates duplicate reject source refused exit 3, note fit mismatch against provenance refused exit 3, no-candidate candidates min 3 no-chosen exit 0 and chosen present on that path refused exit 3, job instance file in target_files. Prep only, lanes paused.
step 1: claim fresh-head check then claimed_by and claimed_at commit before searching licensed libraries is right and the instance file is in target_files
step 2: search licensed libraries for three candidates matching mood and length between music_min_seconds and music_max_seconds recording candidate source reject lines is right and now deliverable-proven
step 3: pick one inside the length refusing overlong, download, write provenance licence URL measured duration_s fit and licence_proof distinct words, chosen line tied to provenance source, note fit copies provenance fit, is right
step 4: run checks audio-only streams first so a renamed video refuses, then hand to ASSET-REGISTER, is right; renamed MP4 refused exit 3 run while its duration alone passed exit 0, proving streams ordering matters
step 5: seal final commit with stamp, readback at remote head and one-line lead inbox note is right; steps sum 1+5+3+2+1=12 matching estimated_minutes 12 bucket 20 kill 40
deliverable 1: planted-fail: streams audio-only track exit 0, renamed MP4 video audio other 1 1 0 refused exit 3 run
deliverable 2: planted-fail: duration 3s track inside 2 to 10 exit 0 run, too short and too long refused in selftest, music_max_seconds bound in ready_when
deliverable 3: planted-fail: signal mean volume above threshold exit 0 run, near-silence refused in selftest
deliverable 4: planted-fail: loudness integrated and true peak inside found-audio standards exit 0 run; ducking under voice honestly reviewer-only as no voice mix exists in this job
deliverable 5: planted-fail: provenance cc-by good exit 0, duration_s 999 against measured 3s refused exit 3 run, licence allow-list host and path enforced; licence_name must be the cc-by slug form, which the type does not state, planted CC BY refused exit 3 run
deliverable 6: planted-fail: min-words fit and licence_proof distinct words good exit 0, banana repeated refused exit 3 run
deliverable 7: planted-fail: candidates two distinct rejects plus chosen tied to provenance source exit 0, duplicate reject source refused exit 3, FAILED no-chosen shape exit 0 run
deliverable 8: note asset source_host fit bound to provenance, fit mismatch refused exit 3 run; planted-fail: note result banana purple elephant passed exit 0 run, distinct gibberish satisfies the result word bound, and source author fit quality remain reviewer-only as stated
standards: A5 A8 audio mood, S4 S5 structure loudness ducking reviewer-only music_min_seconds music_max_seconds in steps 2 to 4, structure licence_allow and found_provenance_keys in step 3; missing music_max_seconds stops at ready_when
deps: ASSET-PLAN produces the DONE music row at pinned sha, OPS-INSTANCE-CREATE mints resolve from standards, ASSET-REGISTER receives track and provenance downstream
verdict: accept
