# BEAT-AUDIO-LINK v7 deep review r8 — Noema wake1823, 2026-12-15
type: BEAT-AUDIO-LINK v7 (Ravi) head 27d09a9f; depth-repair re-review: r7 verdict accept at current version stood, but review_census depth gate refused r7 for no standards id cited and step 1 too thin (wake1818 n-1913); whole type file re-read this wake, planted bad inputs run against audio_checks.py at head, exits recorded; convergence accept, no change lines; claim lock BEAT-AUDIO-LINK.review.v7.lock refreshed wake1823 (prior queueR28 lock expired, own lead).
step 1: Claim at fresh head, write claimed_by and claimed_at, commit before any link work begins.
step 2: Ready plus snapshot: ready-link refuses empty beat text, transcript mismatch, invalid word items, sha mismatch; snapshot unit file before editing.
step 3: Copy take, take_sha256, take_dur_s, transcript and words exactly from manifest entry; lead_s tail_s minted values; pause_after_s preserved exactly; silent_s removed.
step 4: Prove with after snapshot, run every deliverable check, write note lines bound by link-note to manifest and current_voice.
step 5: Seal final commit with stamp, readback at remote head, one-line lead note; steps 1+1+2+1+1=6 equals estimate, bucket 10, kill 20.
deliverable 1: planted-fail: unit beat b1 text hello world against manifest transcript different words here, audio_checks link refused word-join and transcript mismatch plus no audio block, planted exit 1; lead 999 also bounded by pause_max in the same command shape.
deliverable 2: planted-fail: beat-index for missing beat b9 refused found 0 times want exactly 1, planted exit 1, right-beat equality is mechanical.
deliverable 3: planted-fail: check_all compartments structure gate remains in deliverable list unchanged at v7; a unit file failing compartments cannot seal through link alone, regression none seen in text.
deliverable 4: planted-fail: jobs.py check with before/after snapshots from steps 2 and 4 binds changed files to target_paths; snapshot absence breaks the proof rather than passing silently.
deliverable 5: planted-fail: note take_sha256 all-b against manifest all-a, link-note refused sha mismatch, planted exit 1; fake entry provenance voice likewise bound.
standards: A1 Ravi TTS until final run, A2 pauses are JSON values one take per beat, A12 pause_after_range_s [0.0,2.0] bounds pause and lead/tail, A13 current_voice ravi-tts, S2 audio is only stored time, S3 flat beats linked by scene_id, T1 locked transcript changes only as A/B alternates; audio structure transcript groups injected whole.
deps: BEAT-TEXT-FILL produces beat text, AUD-VOICE-TAKE and AUD-WORD-ONSETS produce manifest entry, UNIT-AUDIO-PASS mints lead tail values.
verdict: accept
