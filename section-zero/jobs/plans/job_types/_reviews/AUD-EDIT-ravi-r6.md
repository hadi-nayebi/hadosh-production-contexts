# AUD-EDIT review r6 — Ravi, 2026-12-15
type: AUD-EDIT v4
Noema-written, reviewer Ravi stream tldr1942. Agree round: owner resp5 assessed r5-1 minor L2xI3=6; Ravi agreed all item-3 minors in r-865. Type unchanged at v4 since r5; steps, standards, deps and lenses carried from r5, deliverable regression re-run this round in ~/workspace/scratch/tldr1942/ (edit_record jq verbatim from front matter, thr 0.5, bounds 1..3).

step 1: Claim through jobs.py claim (subcommand exists in jobs.py), fresh-head loser rule, then sha256sum source vs source_sha256 and kind fixed — runs.
step 2: Edit per kind — voice trim only with lead_s/tail_s written back, music bar-edit (HELD on split type), sfx trim to sfx_max_seconds, loudness-match, ffmpeg_cmd and measured durations recorded, delta_flag computed vs threshold — runs once delta_threshold_s exists.
step 3: Re-measure sealed output, run checks and planted refusals, voice edit fans out jobs.py invalidate (subcommand exists) to ONSETS + BEAT-AUDIO-LINK listed in dependents, seal with readback — runs.

deliverable 1: output loudness — planted-fail: carried from r5: out.wav -23.8 LUFS exit 0; hot.wav -3.8 LUFS exit 3 REFUSED outside [-26,-20].
deliverable 2: output signal — planted-fail: carried from r5: out.wav mean -23.1 dB exit 0; silent.wav mean -91 dB exit 3 REFUSED.
deliverable 3: output duration — planted-fail: carried from r5: 2.00 s in 1..3 exit 0; same file with dur_min 2.2 exit 3 REFUSED.
deliverable 4: edit_record jq — re-run: good voice record exit 0; planted-fail: voice loop exit 1; substring dependents ['not-ONSETS-x','fake-AUDIO-LINK-y'] exit 0 (the r5-1 gap, parked minor below).
deliverable 5: output_sha256 tie — planted-fail: re-run: real output exit 0; swapped other file as output exit 1.
deliverable 6: source sha + ffprobe duration tie — planted-fail: carried from r5: good exit 0; record claiming duration_after 2.9 for a 2.0 s file exit 1.
deliverable 7: hq_note asset_checks note — planted-fail: carried from r5: T-1-submit.md with result/next exit 0; same note checked as instance T-2 (file absent) exit 1.

standards: audio A2 (one take, no voice loop, ducking not baked), A4 (machine loudness/peak gate), A5 music_min_seconds, A6 sfx_max_seconds, A8 audio_min_mean_db; structure S1 (decisions in JSON), S2 (audio only stored time, lead/tail written back) — all ids exist in STANDARDS.draft.json. Keys take_lufs, take_tp_max, delta_threshold_s are not yet present; the type marks them STOP at mint / HELD on the standards-keys job (D2) and Ravi owns standards drafts, so this is a held input, not a type defect (parked in HARDENING).
deps: producers AUD-VOICE-TAKE, AUD-MUSIC-FIND, AUD-SFX-FIND, ASSET-PLAN; fan-out targets AUD-WORD-ONSETS and BEAT-AUDIO-LINK; trigger AUD-EAR-VERDICT — all exist in ASSIGNMENT.md; the music split type is a declared plan job, not yet a catalog row.

## Four lenses
category: atomic builder, 7 min bucket 10 kill 20, one asset per instance — fits.
video-agnostic: clean; every bound arrives from standards or the brief at mint, no beat ids or film values.
compartment: beat for voice/sfx is right; music decided as split type rather than silent beat placement.
information flow: assets->assets, producer sha bound on input and output measured on the real file; a voice edit invalidates its downstream onsets/link, so timing re-derives.

verdict: accept
r5-1: agree — owner minor L2xI3=6 (r-865): substring dependents match re-proven exit 0 this round, but it needs lookalike instance ids no minter emits and the real fan-out is engine-driven on source sha change; exact id match parked in _later/AUD-EDIT.md for the next bump
