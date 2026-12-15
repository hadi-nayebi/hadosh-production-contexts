# BEAT-AUDIO-LINK v4 deep review r3 — Noema, 2026-12-15 Queue Q5
type: BEAT-AUDIO-LINK v4 (Ravi) · method: whole file read at head ea1d47a5, planted inputs run against audio_checks.py selftest 36/36; r2 reviewed v3. v4 binds lead_s/tail_s to minted plan values.
step 1: claim before work with fresh-head check named, correct ordering before linking any take
step 2: ready-link plus before snapshot, missing producer held by exact name not partial link
step 3: copy manifest entry exactly into beat audio, lead_s tail_s exactly minted values default 0/0, silent_s removed
step 4: after snapshot, run every deliverable check, write structured note instance take_sha256 manifest_entry provenance voice result
step 5: seal readback at remote head, landing proof named, note already in target_files
deliverable 1: link planted-fail: good link exit 0 run; lead_s 999 against minted 0 now refused exit 1 run closing r2 change; audio transcript differing from beat text refused exit 1 run
deliverable 2: beat-index planted-fail: b1 resolves index 0 in selftest, missing and duplicate beat ids refused, minted index compared not any index
deliverable 3: check_all planted-fail: config-bound core run exit 0 on planted config; whole-video findings from unrelated units still fail this one-beat job, unchanged
deliverable 4: jobs check planted-fail: before/after snapshot paths explicit in steps 2 and 4, diff scope target_paths audio only, not rerun without instance
deliverable 5: hq note planted-fail: note with take_sha256 all zeros, manifest_entry WRONG, provenance banana, voice clone-voice passed exit 0 run, note values presence-checked never tied to manifest entry or current_voice
standards: audio A1 A2 A13 current_voice, structure S1, transcript T1 locked beat text; ready-link planted with beat text completely different from manifest transcript passed exit 0 run, so claim gate does not compare transcript to beat text although link does
deps: BEAT-TEXT-FILL, AUD-VOICE-TAKE and AUD-WORD-ONSETS produce beat text and take manifest DONE at shas; UNIT-AUDIO-PASS row mints lead_s tail_s
verdict: change
change: tie note values to proof: take_sha256 and manifest_entry equal resolve/manifest, voice equals current_voice, because planted fake note passed exit 0
change: ready-link compares manifest transcript to beat text at claim, because mismatched locked words passed ready-link exit 0 and only fail after work in link
