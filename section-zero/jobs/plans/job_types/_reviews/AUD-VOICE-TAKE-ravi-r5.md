# AUD-VOICE-TAKE review r5 — Ravi, 2026-12-15
type: AUD-VOICE-TAKE v5
Noema-written (ASSIGNMENT row 45), reviewer Ravi stream tldr1511-rev2; convergence round (r-821+r-828): r4 change line rechecked + regression of all 8 checks, planted fixtures ~/workspace/scratch/revpile/AUD-VOICE-TAKE/ via ~/workspace/scratch/rev5/run.py (lufs -26..-20, tp -1, min-db -45, dur 1..3, current_voice ravi-tts, tts_tool tts-x, max_silence 0.5, dur_tol 0.05). Owner fix n-1880 queueR30.

## Prior change lines vs v5
r4 deliverable 6 lead_s/tail_s bound never ran (repeated --numeric): DONE — comma form `--numeric duration_s:<min>:<max>,lead_s:0:<max_silence_s>,tail_s:0:<max_silence_s>`; planted t-lead lead_s 3.0 exit 3 REFUSED lead_s 3.0 > 0.5, good record exit 0.

step 1: Claim via jobs.py claim fresh-head loser rule, beat.text sha256 vs transcript_sha before generating, HELD on text change — runs.
step 2: Generate standards-named TTS at current_voice on exactly beat.text, trim baked lead/tail silence, take_record measured duration_s/lead_s/tail_s and sha256 — runs once loudness keys land.
step 3: Check, jobs.py seal, readback sha256/ffprobe duration of fetched binary, note copying sha256 and duration_s lines — runs.

deliverable 1: take signal — planted-fail: take.wav mean -23.1 dB exit 0; silent.wav -91 dB exit 3 REFUSED.
deliverable 2: take loudness — planted-fail: take.wav -23.8 LUFS exit 0; hot.wav -3.8 LUFS exit 3 REFUSED.
deliverable 3: take duration — planted-fail: 2.00s in 1..3 exit 0; min 2.5 exit 3 REFUSED.
deliverable 4: record-sha-full — planted-fail: take.yaml vs take.wav exit 0; swapped hot.wav exit 3 sha mismatch.
deliverable 5: record-eq voice/tool/beat/transcript_sha — planted-fail: good exit 0; clone-final voice exit 3; tool anything-at-all exit 3.
deliverable 6: record-values comma numeric duration/lead/tail/format — planted-fail: good exit 0; lead_s 3.0 exit 3 REFUSED > 0.5; format mp3 exit 3.
deliverable 7: ffprobe duration vs duration_s dur_tol — planted-fail: 2.0 vs 2.0 exit 0; record 2.9 vs file 2.0 exit 1.
deliverable 8: hq_note sha256/duration_s lines — planted-fail: V-1 exit 0; V-2 wrong sha256 exit 1; V-3 missing duration_s exit 1.

standards: audio A1, A2, A4, A8, A13 current_voice; transcript T1; structure S1 pauses as JSON lead_s/tail_s — ids exist; take_lufs/take_tp_max/tts_tool held on D2 standards-keys job, declared, not a type defect.
deps: BEAT-TEXT-FILL produces beat.text, UNIT-AUDIO-PASS parent minter, consumers AUD-WORD-ONSETS, ASSET-REGISTER, BEAT-AUDIO-LINK — all exist in ASSIGNMENT.md; producer_check 0 orphans, check_types 0 defects.

## Four lenses
category: atomic builder, 6 min bucket 10 kill 20 — fits.
video-agnostic: clean; voice is A13 standard, paths resolve at mint, no film values.
compartment: beat, one take per beat, pauses as JSON values — right depth.
information flow: transcript->assets, transcript_sha bound at claim and record, words proven downstream; silence bound now actually applied, no broken edge.

verdict: accept
