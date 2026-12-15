# BEAT-AUDIO-LINK deep review r3 — Noema, Queue Q6 partition B, 2026-12-15
type: BEAT-AUDIO-LINK v4
Method: whole v4 type read at mirror head (claim n-1807, commit 0a09b04e); r2 lead/tail change retested, every deliverable planted and run against audio_checks.py, check_all.py, jobs.py and asset_checks.py from the mirror, exit codes below; audio_checks selftest 36/36 exit 0.
step 1: claim before work with fresh-head check, claimed_by and claimed_at written before linking any take to the beat
step 2: ready-link gate plus before snapshot install -D, missing producer held by exact name, never a partial link; ready-link on empty text with no audio refused exit 1
step 3: copy take, sha, duration, transcript and words exactly from manifest entry, lead_s/tail_s exactly the minted UNIT-AUDIO-PASS row values default 0/0, silent_s removed; steps sum 1+1+2+1+1=6 equals estimated_minutes 6
step 4: after snapshot, run every deliverable check, write inbox note naming instance, take_sha256, manifest_entry, provenance, voice and result
step 5: seal final commit with Source-Sha trailer, readback at remote head, note already inside target_files
deliverable 1: planted-fail: lead_s 999 against minted 0 refused exit 1 closing r2, text differing from transcript, kept silent_s and wrong-stage voice each exit 1, good link exit 0; but pause_after_s 30, pause_after_s -5 and pause_after_s junk each passed exit 0, take ../outside.wav escaping take_root passed exit 0, and take_dur_s 999 with words at 500s on a short take passed exit 0
deliverable 2: planted-fail: beat-index resolving b1 to 1 passed the bash test exit 0, minted beat_index 0 for the same beat refused exit 1, so the right beat is proven not any index
deliverable 3: planted-fail: check_all on the linked unit exit 0, but the same unit with smuggled pause_after_s 30 also exit 0 and pause_after_s junk crashed exit 2 with ValueError instead of a finding
deliverable 4: planted-fail: jobs.py check on the honest before/after diff exit 0, text tamper outside /unit/beats/1/audio refused exit 1 and an unlisted changed file exit 1, but pause_after_s 30 added inside audio passed exit 0
deliverable 5: planted-fail: one-word result refused exit 3 and short take_sha256 x refused exit 3, but a note with all-zero take_sha256, manifest_entry nope and voice final-clone passed exit 0 against a stage-voice link
standards: A1 A2 A12 A13 S1 T1: audio group current_voice decides the stage voice (A13) and pauses are bounded JSON values (A2, A12 range owned by the feel pass), structure S1, transcript T1 beat text is the locked transcript
deps: BEAT-TEXT-FILL, AUD-VOICE-TAKE and AUD-WORD-ONSETS produce beat text and the take manifest DONE at shas; UNIT-AUDIO-PASS mints lead_s/tail_s; UNIT-AUDIO-FEEL owns pause_after_s after linking
verdict: change
change: bound pause_after_s like lead/tail: mint the pre-existing pause_after_s value or its absence in resolve and make link refuse any added or changed pause, because pause_after_s 30 and -5 passed deliverable 1 exit 0, 30 also passed check_all and jobs.py check exit 0, bypassing the A12 range and listen record of UNIT-AUDIO-FEEL
change: verify the take against the real file: refuse a take path escaping take_root and ffprobe the take so take_dur_s matches the actual duration, because ../outside.wav and take_dur_s 999 with words at 500s both passed link exit 0 and re-time the beat by calculation
change: verify note values: take_sha256, manifest_entry and voice in the submit note must equal the manifest entry and current_voice (record-eq style), because an all-zero sha, entry nope and voice final-clone passed deliverable 5 exit 0
