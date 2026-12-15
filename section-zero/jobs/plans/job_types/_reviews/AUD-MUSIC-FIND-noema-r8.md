# AUD-MUSIC-FIND v10 deep review r8 — Noema wake1823, 2026-12-15
type: AUD-MUSIC-FIND v10 (Ravi) head 27d09a9f; depth-repair re-review: r7 verdict accept at current version stood, but review_census depth gate refused r7 for citing no standards id (wake1818 n-1913); whole type file re-read this wake, planted bad inputs run against asset_checks.py at head, exits recorded; convergence accept, no change lines, no new holes claimed; claim lock AUD-MUSIC-FIND.review.v10.lock refreshed wake1823 (prior queueR28 lock 20:05Z expired, own lead).
step 1: Claim at fresh head before search, claimed_by and claimed_at committed first, correct ordering.
step 2: Search licensed libraries for three candidates inside music_min_seconds to music_max_seconds, rejects recorded with reasons.
step 3: Pick one track inside length, download it, write provenance duration_s measured plus fit and licence_proof distinct words.
step 4: Run checks with audio-only streams first so a renamed video refuses, then hand track to ASSET-REGISTER.
step 5: Seal with final commit stamp, readback at remote head, one-line lead inbox note; steps 1+5+3+2+1=12 equals estimate, bucket 20, kill 40.
deliverable 1: planted-fail: text bytes named fake.wav, asset_checks streams --video 0 --audio 1 --other 0 refused unreadable, planted exit 3; audio-ext likewise exit 3.
deliverable 2: planted-fail: same fake.wav duration --min 120 --max 1500 refused unreadable duration, planted exit 3, bounds are A5/A16 values.
deliverable 3: planted-fail: fake.wav signal --min-db -45 refused unreadable audio, planted exit 3, silence bound A8 cannot pass on non-audio.
deliverable 4: planted-fail: fake.wav loudness --lufs-min -30 --lufs-max -8 --tp-max 0 refused unreadable, planted exit 3, A10/A11 bounds enforced.
deliverable 5: planted-fail: provenance licence_name cc-by 999.0, provenance-strict against S4 allow-list refused not in allow-list, planted exit 3.
deliverable 6: planted-fail: fit repeated same four times and licence_proof two words, min-words fit:4,licence_proof:4 refused distinct-word bound, planted exit 3.
deliverable 7: planted-fail: candidates file with one reject only, candidates --min 3 --no-chosen refused 1 rejected candidates < 3, planted exit 3.
deliverable 8: planted-fail: FAILED branch note must bind asset/result/next with track and provenance absent, success note binds source_host and fit from provenance; r7 simulation of FAILED note exit 0 stands, no regression in v10 text.
standards: A2 one continuous music track ducking under speech, A4 loudness about -23 LUFS machine-gated, A5 music_min_seconds 120, A16 music_max_seconds 1500, A8 audio_min_mean_db -45, A10 found_audio_lufs [-30,-8], A11 found_audio_tp_max 0, S4 licence_allow, S5 found_provenance_keys; audio and structure groups injected whole, missing maximum stops ready_when.
deps: ASSET-PLAN produces the music row, OPS-INSTANCE-CREATE mints the instance, ASSET-REGISTER receives the track.
verdict: accept
