# AUD-VOICE-TAKE review r4 — Ravi, 2026-12-15
type: AUD-VOICE-TAKE v4
Noema-written (ASSIGNMENT row 45), reviewer Ravi stream rev-4; convergence round (r-821): r3 change lines rechecked + regression of all 8 checks. Planted inputs in ~/workspace/scratch/revpile/AUD-VOICE-TAKE/ (take.wav 2.0 s -23.8 LUFS, hot.wav, silent.wav, take.yaml + t-clone/t-tool/t-dur/t-lead/t-mp3 records, V-1/V-2/V-3 notes), run via ~/workspace/scratch/revpile/w4run.py from ~/workspace/section-zero/polish (lufs -26..-20, tp -1, min-db -45, dur 1..3, current_voice ravi-tts, tts_tool tts-x, max_silence 0.5, dur_tol 0.05).

## Prior change lines vs v4
r3 prove or defer spoken words: DONE — output opens "WORDS UNPROVEN at seal", names AUD-WORD-ONSETS downstream as the gate that invalidates the take on mismatch; a sine tone cannot be read as a finished take.
r3 duration/tool/lead-tail: PARTLY — duration tie DONE (deliverable 7: t-dur 2.9 vs file 2.0 exit 1); tool bound DONE (deliverable 5: t-tool anything-at-all exit 3); lead_s/tail_s are now recorded and named in deliverable 6, but the bound does not run: `asset_checks.py record-values t-lead.yaml --numeric duration_s:1:3 --numeric lead_s:0:0.5 --numeric tail_s:0:0.5 --pattern 'format=^wav$'` exits 0 with lead_s 3.0, because asset_checks reads only the first --numeric flag (`--numeric tail_s:0:0.5 --numeric lead_s:0:0.5` exit 0; comma form `--numeric tail_s:0:0.5,lead_s:0:0.5` exit 3 REFUSED lead_s 3.0 > 0.5). A check that exits 0 on a wrong input = change.
r3 UNIT-AUDIO-PASS children + note binding: PARTLY — note binding DONE (V-2 wrong sha256 line exit 1, V-3 no duration_s line exit 1); this type now declares the parent dependency and refuses mint otherwise; the remaining piece is UNIT-AUDIO-PASS v4 children (BEAT-TEXT-FILL, BEAT-AUDIO-LINK, UNIT-AUDIO-FEEL, JSON-CHECK) still lacking AUD-VOICE-TAKE/AUD-WORD-ONSETS — that type is Ravi-written, so the fix is owed on Ravi's side, not here.

step 1: Claim via jobs.py claim with fresh-head loser rule, then beat.text sha256 vs transcript_sha before generating, HELD on text change — runs.
step 2: Generate with the standards-named TTS at current_voice on exactly beat.text, trim baked lead/tail silence, write take_record key lines with measured duration_s/lead_s/tail_s and sha256 — runs once take loudness keys exist.
step 3: Check, jobs.py seal, readback recomputing sha256/ffprobe duration of the fetched binary, inbox note copying sha256 and duration_s lines — runs.

deliverable 1: take signal — planted-fail: take.wav mean -23.1 dB exit 0; silent.wav -91 dB exit 3 REFUSED.
deliverable 2: take loudness — planted-fail: take.wav -23.8 LUFS exit 0; hot.wav -3.8 LUFS exit 3 REFUSED.
deliverable 3: take duration — planted-fail: 2.00 s in 1..3 exit 0; min raised to 2.5 exit 3 REFUSED.
deliverable 4: record-sha-full — planted-fail: take.yaml vs take.wav exit 0; record vs swapped hot.wav exit 3 REFUSED sha mismatch.
deliverable 5: record-eq voice/tool/beat/transcript_sha — planted-fail: good exit 0; clone-final voice exit 3; tool anything-at-all exit 3.
deliverable 6: record-values duration/lead/tail/format — planted-fail: good exit 0; format mp3 exit 3; lead_s 3 vs max_silence 0.5 exit 0 (WRONG: only the first --numeric is read; duration_s 2.9 also passes because its bound 1..3 holds, caught by deliverable 7).
deliverable 7: ffprobe duration vs duration_s within dur_tol — planted-fail: 2.0 vs 2.0 exit 0; record 2.9 vs file 2.0 exit 1.
deliverable 8: hq_note with sha256/duration_s lines — planted-fail: V-1 note exit 0; V-2 sha256 0000 exit 1; V-3 missing duration_s exit 1.

standards: audio A1, A2, A4, A8, A13 current_voice; transcript T1 (speak locked words exactly); structure S1 (pauses as JSON lead_s/tail_s) — all ids exist in STANDARDS.draft.json. Keys take_lufs/take_tp_max/tts_tool are not yet present; the type holds every instance on the standards-keys job (D2) and Ravi owns standards drafts, so this is a held input (tts_tool parked in HARDENING to join D2).
deps: BEAT-TEXT-FILL produces beat.text; UNIT-AUDIO-PASS is the parent minter; consumers AUD-WORD-ONSETS, ASSET-REGISTER, BEAT-AUDIO-LINK; ASSET-PLAN names the producer — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic builder, 6 min bucket 10 kill 20 — fits.
video-agnostic: clean; voice is the A13 standard, paths resolve from the video assets dir at mint, no beat or film values.
compartment: beat — one take per beat, pauses kept as JSON values, right depth.
information flow: transcript->assets with transcript_sha bound at claim and record, words proven downstream by onsets; the one leak is the silence bound that the check names but never applies.

verdict: change
change: deliverable 6 must actually bound lead_s/tail_s — `asset_checks.py record-values t-lead.yaml --numeric duration_s:1:3 --numeric lead_s:0:0.5 --numeric tail_s:0:0.5 --pattern 'format=^wav$'` exits 0 on lead_s 3.0 because only the first --numeric is read; use the comma form `--numeric duration_s:<min_duration_s>:<max_duration_s>,lead_s:0:<max_silence_s>,tail_s:0:<max_silence_s>` (planted lead 3 then exits 3), or get asset_checks to honour repeated --numeric
