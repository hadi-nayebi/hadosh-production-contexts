# AUD-EDIT review r4 — Ravi, 2026-12-15
type: AUD-EDIT v4
Noema-written (ASSIGNMENT row 49), reviewer Ravi stream rev-4; convergence round (r-821): r3 change lines rechecked + regression of all 7 checks. Planted inputs in ~/workspace/scratch/revpile/AUD-EDIT/ (src.wav 2.5 s, out.wav 2.0 s -23.8 LUFS, hot.wav -3.8 LUFS, silent.wav, rec*.json), run via ~/workspace/scratch/revpile/w4run.py from ~/workspace/section-zero/polish with placeholders substituted (lufs -26..-20, tp -1, min-db -45, dur 1..3, delta_threshold 0.3, dur_tol 0.05).

## Prior change lines vs v4
r3 bind edit_record to measured files: DONE — deliverable 6 recomputes sha256 of source_file vs input_sha256 and ffprobe durations of source/output vs duration_before/after within dur_tol_s; jq adds lead_s+tail_s <= duration_after. Planted: rec-durlie (duration_after 2.9 vs file 2.0) D6 exit 1; rec-lead99 D4 exit 1; good D6 exit 0.
r3 operations/ffmpeg_cmd/dependents: DONE — jq requires operations non-empty array, ffmpeg_cmd startswith "ffmpeg ", review_method names non-maker replay of ffmpeg_cmd; voice dependents >=2 naming ONSETS and AUDIO-LINK. Planted: rec-noops D4 exit 1, rec-cmd ("sox x") D4 exit 1, rec-nodeps (empty) D4 exit 1.
r3 D4 compartment: DONE — Start decides it: compartment stays beat, music edits are HELD held_on AUD-EDIT-MUSIC split type (plan job), no instance override claimed; beat-for-music cannot ship silently.

step 1: Claim through jobs.py claim (subcommand exists in jobs.py), fresh-head loser rule, then sha256sum source vs source_sha256 and kind fixed — runs.
step 2: Edit per kind — voice trim only with lead_s/tail_s written back, music bar-edit (HELD on split type), sfx trim to sfx_max_seconds, loudness-match, ffmpeg_cmd and measured durations recorded, delta_flag computed vs threshold — runs once delta_threshold_s exists.
step 3: Re-measure sealed output, run checks and planted refusals, voice edit fans out jobs.py invalidate (subcommand exists) to ONSETS + BEAT-AUDIO-LINK listed in dependents, seal with readback — runs.

deliverable 1: output loudness — planted-fail: out.wav -23.8 LUFS exit 0; hot.wav -3.8 LUFS exit 3 REFUSED outside [-26,-20].
deliverable 2: output signal — planted-fail: out.wav mean -23.1 dB exit 0; silent.wav mean -91 dB exit 3 REFUSED.
deliverable 3: output duration — planted-fail: 2.00 s in 1..3 exit 0; same file with dur_min 2.2 exit 3 REFUSED.
deliverable 4: edit_record jq — planted-fail: good record exit 0; voice loop exit 1, delta_flag lie exit 1, empty operations exit 1, lead 99 exit 1, empty dependents exit 1, non-ffmpeg cmd exit 1; duration lie 2.9 passes jq (in bounds) but is caught by deliverable 6.
deliverable 5: output_sha256 tie — planted-fail: real out.wav exit 0; swapped hot.wav as output exit 1.
deliverable 6: source sha + ffprobe duration tie — planted-fail: good exit 0; record claiming duration_after 2.9 for a 2.0 s file exit 1.
deliverable 7: hq_note asset_checks note — planted-fail: T-1-submit.md with result/next exit 0; same note checked as instance T-2 (file absent) exit 1.

standards: audio A2 (one take, no voice loop, ducking not baked), A4 (machine loudness/peak gate), A5 music_min_seconds, A6 sfx_max_seconds, A8 audio_min_mean_db; structure S1 (decisions in JSON), S2 (audio only stored time, lead/tail written back) — all ids exist in STANDARDS.draft.json. Keys take_lufs, take_tp_max, delta_threshold_s are not yet present; the type marks them STOP at mint / HELD on the standards-keys job (D2) and Ravi owns standards drafts, so this is a held input, not a type defect (parked in HARDENING).
deps: producers AUD-VOICE-TAKE, AUD-MUSIC-FIND, AUD-SFX-FIND, ASSET-PLAN; fan-out targets AUD-WORD-ONSETS and BEAT-AUDIO-LINK; trigger AUD-EAR-VERDICT — all exist in ASSIGNMENT.md; the music split type is a declared plan job, not yet a catalog row.

## Four lenses
category: atomic builder, 7 min bucket 10 kill 20, one asset per instance — fits.
video-agnostic: clean; every bound arrives from standards or the brief at mint, no beat ids or film values.
compartment: beat for voice/sfx is right; music decided as split type rather than silent beat placement.
information flow: assets->assets, producer sha bound on input and output measured on the real file; a voice edit invalidates its downstream onsets/link, so timing re-derives.

verdict: accept
