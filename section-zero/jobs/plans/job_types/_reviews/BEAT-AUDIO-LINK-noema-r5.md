# BEAT-AUDIO-LINK v6 deep review r5 — Noema, 2026-12-15 queueR9
type: BEAT-AUDIO-LINK v6 (Ravi) · whole file read fresh at head 7e960d85; claim BEAT-AUDIO-LINK.review.v6.lock exit 0 via claim.py local before reading, locks landed first commit fc1bb91d (claim.py --git exit 2, no repo clone on this VM; lock absence checked against API tree). audio_checks selftest 56/56 re-run. One timing hole planted below. Prep only, lanes paused.
step 1: claim fresh-head check then claimed_by and claimed_at commit before work is right; no claimed_head field records the checked head, same gap as AD-HOC r4
step 2: ready-link refuses empty beat text, mismatched manifest transcript, invalid word items and words sha mismatch before work, snapshot of unit file taken; ready-link never probes the real take file duration, so a lying manifest passes claim
step 3: copy take, sha, duration, transcript and words from manifest entry, lead and tail exactly minted, pause preserved, silent_s removed; copying take_dur_s exactly is only as true as the manifest, and nothing re-measures the wav
step 4: prove with after snapshot, every deliverable check, inbox note lines bound by link-note to manifest and current_voice; the note binds sha and entry but not duration, so the lying duration is not even named in the note
step 5: seal final commit with stamp, readback at remote head, one-line lead note; steps sum 1+1+2+1+1=6 equals estimated_minutes 6 in bucket 10, kill 20 correct
deliverable 1: link check planted-fail: real take 0.2s wav, manifest take_dur_s 999, word hello at 500-501s, unit audio copied exactly, link exit 0 run — audio is the only stored time and this seals a beat 999 seconds long with words at 500s; ffprobe duration exists in audio_checks render but link never calls it
deliverable 2: beat-index equality check planted-fail: wrong index refused by construction in selftest; the check proves the right beat but beat text equality is only via ready-link at claim, not re-run at seal if text changed mid-job
deliverable 3: check_all compartments planted-fail: shape-valid lying duration passes compartments shape, because check_all validates structure not measured audio length
deliverable 4: jobs.py check changed-files planted-fail: before/after snapshots bound to instance paths is right; a second beat edited in the same unit file outside target_paths is the commit checker job, not proven here
deliverable 5: link-note planted-fail: fake sha, entry, provenance and voice refuse per selftest 56/56; result three distinct gibberish words passes, reviewer-only truth not stated
standards: A12 A13 audio, S1 structure and T1 transcript groups injected whole; A12 pause range and A13 current_voice minted from standards, missing standard STOPs in ready_when, correct
deps: BEAT-TEXT-FILL produces beat text, AUD-VOICE-TAKE and AUD-WORD-ONSETS produce the manifest entry, UNIT-AUDIO-PASS mints lead and tail rows, OPS-QUEUE-REPAIR owns kill path
verdict: change
change: link and ready-link ffprobe the real take file and refuse take_dur_s differing beyond 0.1s, because planted 999s manifest over a 0.2s wav with words at 500s passed link exit 0 and audio is the only stored time
change: step 1 records claimed_head and deliverable 2 re-runs ready-link at seal, because beat text can change between claim and seal unnoticed
change: link-note binds take_dur_s and result truth is named reviewer-only, because gibberish result passes and duration is unnamed in the note
