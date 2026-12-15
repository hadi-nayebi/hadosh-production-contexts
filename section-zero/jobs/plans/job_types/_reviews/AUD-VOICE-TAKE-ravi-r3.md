# AUD-VOICE-TAKE deep review r3 — Ravi, 2026-12-15
type: AUD-VOICE-TAKE v3 (Noema) · method: whole type + r2 read; every deliverable check run verbatim with tokens substituted on planted WAVs/records in ~/workspace/scratch/w5/ (run.sh), exits below

## r2 change lines vs v3
DONE: ready_when BEAT-TEXT-FILL DONE at sha plus UNIT-AUDIO-PASS parent, instance_fill beat_id/transcript_sha/take_file/take_record/voice/bounds as standards tokens, signal+loudness+duration+record-sha-full+record-eq+record-values+note replace the nonexistent `audio` mode, step 2 names TTS at current_voice on exactly beat.text WAV with pause trim and no human/clone recording, standards_groups [audio, transcript, structure], info_flow transcript->assets now in FLOWS, readback recomputes sha/duration. Not done: UNIT-AUDIO-PASS children still [BEAT-TEXT-FILL, BEAT-AUDIO-LINK, UNIT-AUDIO-FEEL, JSON-CHECK] in fresh local copy, so the named parent still does not mint this type; spoken-words proof below.

step 1: claim via jobs.py claim with loser taking other work, then verify beat.text sha256 equals transcript_sha before generating — text changed after mint is HELD, mechanically pinned.
step 2: generate with the standards TTS tool at current_voice on exactly beat.text, write WAV, trim baked lead/tail silence, write take_record with beat/voice/tool/format/duration/transcript_sha/sha256 — tool is "named by the audio standards" but no standard key or record check binds which tool actually ran.
step 3: check and seal runs every deliverable check and planted refusals, seals, readback recomputes sha256 and ffprobe duration of the fetched take, note names take sha and duration — binary readback is now a command, not a 200.

deliverable 1: signal asset_checks signal min-db — good tone exit 0, silent exit 3, run; planted-fail: a pure 440Hz sine with no speech passes exit 0, signal proves non-silence only, never that the locked words were spoken.
deliverable 2: loudness asset_checks loudness take bounds — -23.8 LUFS exit 0, hot -3.8 LUFS exit 3, run; planted-fail: the same speechless sine at in-bounds loudness passes, loudness is proven, voice identity and words are not.
deliverable 3: duration asset_checks duration mint bounds — 2s in 1-3 exit 0, against 5-9 exit 3, run; planted-fail: a take padded with baked silence inside the mint bounds passes, so the step-2 pause trim (A2/S1) has no mechanical bound.
deliverable 4: take_record record-sha-full — exact sha exit 0, swapped file exit 3, run; planted-fail: none in the sha tie itself, it recomputes the real take; it faithfully ties the record to a possibly speechless file.
deliverable 5: take_record record-eq voice/beat_id/transcript_sha — exact exit 0, clone-final voice exit 3, run; planted-fail: voice is a self-written record line, a clone take labelled with the current_voice string passes every check, and transcript_sha proves which text was minted, not which words are in the audio.
deliverable 6: take_record record-values duration bounds and format wav — format mp3 exit 3, run; planted-fail: duration_s 2.9 recorded for a real 2.0s take inside 1-3 bounds passes exit 0, recorded duration is never tied to measured duration, and tool value "anything-at-all" is unchecked.
deliverable 7: hq_note asset_checks note instance/result/next words — good exit 0, one-character exit 3, run; planted-fail: result "aaa bbb ccc" next "ddd eee fff" passes exit 0, and the note check does not bind the take sha/duration step 3 claims the note names.

standards: audio A1 voice stage and A13 current_voice consumed by record-eq token, A2 one take per beat with pauses as JSON lead_s/tail_s (trim unbounded, deliverable 3 plant), A4 loudness gate consumed, A8 silence floor consumed; transcript T1 speak locked words exactly is the output claim no check reads; structure S2 audio is the only stored time and S1 pauses at link, so a duration_s lie feeds every anchor.
deps: BEAT-TEXT-FILL produces beat.text at sha, the real input; UNIT-AUDIO-PASS is named parent but its children omit AUD-VOICE-TAKE and AUD-WORD-ONSETS, so nothing mints this row; ASSET-PLAN produces only the producer row; consumers AUD-WORD-ONSETS, ASSET-REGISTER and BEAT-AUDIO-LINK read take, sha, duration and provenance voice.

## Four lenses
category: atomic asset/audio beat take, 6 min bucket 10 kill 20 credible for one TTS generation; output claim "speaking exactly this beat's locked text" exceeds what deliverables prove.
video-agnostic: person name gone, voice lives in A13 standard, no video/unit names; take path pattern is a resolve rule, not a check.
compartment: beat is right, one take per beat keyed by beat_id and transcript_sha.
information flow: transcript->assets honest and in FLOWS; the flow's central transformation, text to spoken words, is the one link with no mechanical or named reviewer proof, ear verdict deferred to final run.

verdict: change
change: prove or explicitly defer spoken words: either a transcription/forced-alignment check that the take speaks beat.text (AUD-WORD-ONSETS C27 downstream named as the gate that invalidates this take on mismatch), or output/review_method state plainly that words are unproven until onsets, so a sine tone cannot seal as a finished take
change: tie take_record duration_s to measured take duration within a named tolerance and bind tool to the standards-named TTS tool value; duration 2.9-for-2.0 and tool anything-at-all plants must refuse; bound baked lead/tail silence or record measured lead_s/tail_s
change: UNIT-AUDIO-PASS children gain AUD-VOICE-TAKE and AUD-WORD-ONSETS before BEAT-AUDIO-LINK, or ready_when stops naming a parent that cannot mint this row; note check binds take sha/duration values step 3 promises
