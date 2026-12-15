# AUD-EDIT deep review r3 — Ravi, 2026-12-15
type: AUD-EDIT v3 (Noema) · method: whole type + r2 read; every deliverable check run verbatim with tokens substituted on planted WAVs/records in ~/workspace/scratch/w5/ (run.sh), exits below

## r2 change lines vs v3
DONE: kind parameterisation (voice|music|sfx, per-kind bounds tokens, voice loop forbidden in jq and step 2), ready_when names the kind producer DONE at source sha plus ASSET-PLAN brief, source_sha256 pinned, loudness+signal+duration replace the nonexistent `audio` mode, edit_record with operations/ffmpeg_cmd/duration_before/after/delta computed vs delta_threshold_s, lead_s/tail_s in record, standards_groups [audio, structure], subgroup audio, review_method replay+planted refusals, fan-out invalidation named in step 3. Remaining gaps are bindings between the record and the real files, below.

step 1: claim via jobs.py claim with loser taking other work, then sha256sum source_file equals source_sha256 and kind fixed at claim — claim and source pin are now mechanical.
step 2: edit per kind — voice trim only with loop forbidden and trimmed silence as lead_s/tail_s, music bar-edit/loop with ducking never baked, sfx trim bound, loudness-match to kind bounds, operations and exact ffmpeg_cmd recorded — kind rules are explicit, but no check later proves the recorded command or operations produced the output.
step 3: check fan-out and seal re-measures output, runs deliverable checks and planted refusals, voice edit invalidates AUD-WORD-ONSETS and BEAT-AUDIO-LINK listed in dependents, readback recomputes sha/duration — dependents list itself is never checked, so an empty list seals.

deliverable 1: loudness asset_checks loudness bounds — good -23.8 LUFS exit 0, hot -3.8 LUFS exit 3, run; planted-fail: none in the loudness gate itself, it measures the real file; a pure sine tone at in-bounds loudness also passes, so content identity rests entirely on the record checks below.
deliverable 2: signal asset_checks signal min-db — good exit 0, silent exit 3, run; planted-fail: near-silent hiss above the mean-db floor with no programme material passes, mean volume is the only signal property proven.
deliverable 3: duration asset_checks duration bounds — 2s file in 1-3 exit 0, same file against 5-9 exit 3, run; planted-fail: bounds are mint tokens, so a brief with a wide tolerance lets a wrong-length edit pass while the record duration_after below can still lie inside them.
deliverable 4: edit_record jq kind/input-sha/delta/voice-loop/lead-tail/ffmpeg prefix — voice loop exit 1 and delta_flag lie exit 1, run; planted-fail: record with duration_after 2.9 for a real 2.0s output, operations empty, ffmpeg_cmd "ffmpeg -i nothing", lead_s/tail_s 99/99 and dependents empty passes exit 0 — duration_before/after are never tied to measured source/output, operations and command are unbound text, lead/tail unbounded, input_sha256 compares only to the mint token never recomputed from source_file.
deliverable 5: output sha tie bash sha256sum vs record — matching exit 0, swapped hot file exit 1, run; planted-fail: none found, the tie recomputes the real output sha; it proves which file, not that the edit operations made it.
deliverable 6: hq_note asset_checks note instance/result/next words — good note exit 0, one-character note exit 3, run; planted-fail: note with result "aaa bbb ccc" and next "ddd eee fff" passes exit 0, word count is proven, meaning is not.

standards: audio A2 voice never looped and ducking never baked, A4 loudness/peak gate consumed by deliverable 1 tokens, A5 music_min_seconds and A6 sfx_max_seconds bound duration tokens, A8 audio_min_mean_db consumed by signal; structure S1 trimmed silence becomes lead_s/tail_s (recorded but unbounded, deliverable 4 plant), S2 audio is the only stored time so a duration lie in the record re-times every anchor downstream.
deps: AUD-VOICE-TAKE, AUD-MUSIC-FIND and AUD-SFX-FIND produce the source file at sha by kind; ASSET-PLAN produces the edit brief row; AUD-EAR-VERDICT triggers voice retake edits; consumers AUD-WORD-ONSETS and BEAT-AUDIO-LINK must be invalidated on a voice edit.

## Four lenses
category: atomic asset/audio, 7 min in bucket 10 kill 20 fits one edit; kind parameterisation resolves the r2 three-jobs concern.
video-agnostic: no video/unit names or person names; all numbers are standards/mint tokens, missing standard stops at mint.
compartment: beat in front matter but body says music is video level written into the instance copy, with D4 split fallback unresolved — if commit_check forbids instance compartment differing from type, every music edit is unmintable or mis-compartmented until D4 is decided.
information flow: assets->assets is honest and now in the agreed FLOWS list; flow proof breaks at the record, which describes the transformation without any check binding it to source/output measurements.

verdict: change
change: bind edit_record to measured files: duration_after equals ffprobe duration of output_file and duration_before equals source duration within a named tolerance, input_sha256 recomputed from source_file, lead_s+tail_s bounded by duration_after; the 2.9s/empty-operations/99s-lead plant must refuse
change: operations non-empty and ffmpeg_cmd replayable or reviewer replay named as the binding in review_method with the plant (fake "ffmpeg -i nothing" record) required to refuse or fail replay; dependents[] for a voice edit must name the invalidated AUD-WORD-ONSETS/BEAT-AUDIO-LINK instance ids, empty list refuses
change: decide D4 compartment before minting music edits: either instance compartment override is legal and stated in the contract, or split the music edit type; beat-for-music must not ship silently
