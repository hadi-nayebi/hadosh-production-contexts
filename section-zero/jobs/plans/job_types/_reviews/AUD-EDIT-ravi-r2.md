# AUD-EDIT deep review r2 — Ravi, 2026-12-15
type: AUD-EDIT v2 (Noema) · method: whole type + r1 + n-1743-queueI pack read; every deliverable check run in /tmp/r2rev on planted good/bad inputs, exits below

## r1 + n-1743 fixes vs v2
DONE: ready_when now names ASSET-PLAN DONE at sha (was prose "audio file"); side_chats [builder, reviewer] role names; hq note check is non-whitespace grep (was test -f); deliverable 2 record flag exists.
NOT DONE (r1 + n-1743 pack, both): no audio_kind voice|sfx|music, no per-kind compartment (still beat for music too), no source_file/source_sha pin, ready_when producer is ASSET-PLAN only — n-1743 named AUD-VOICE-TAKE|AUD-MUSIC-FIND|AUD-SFX-FIND DONE at source sha, none landed; no loudness/duration/signal bounds from standards tokens; no edit_record with operations/ffmpeg command, no duration_before/after delta computation (flag is a bare boolean); looping a voice take still not forbidden; trimmed silence not written back as lead_s/tail_s; no fan-out invalidation of AUD-WORD-ONSETS/BEAT-AUDIO-LINK (r1 proved C19 break); standards_groups still [audio] not [audio, structure]; subgroup still "readiness", filter_tags still execute/transcript-or-pdf-ready, Context still "Hadi ARC/walkthrough", review_method still sample-5 — all n-1743 common edits unlanded.

step 1: claim fresh-head first-commit-wins with claimed_by/at before work, but no command decides the winner and the claim pins neither kind nor source sha, so which file/kind is being edited is unfixed at claim.
step 2: trim loop loudness-match plus retake delta flag in 3 minutes with no targets: trim points, loop bar points, loudness value, delta threshold all unstated; loop is offered for every kind though A2 forbids looping a voice take; no ffmpeg command recorded, so nothing is replayable.
step 3: seal, remote readback, inbox note, but readback re-measures nothing (loudness/peak/duration/sha of sealed bytes) and fans out no invalidation to onset/link instances reading the old take sha.

deliverable 1: check `asset_checks.py audio <audio_file>` — planted-fail: mode "audio" does not exist; good 1s sine (-23.7 LUFS) exit 2 usage and hot clipped sine (-3.8 LUFS) exit 2 usage, identical, so the check refuses everything and proves nothing; the real gate `asset_checks.py loudness hot.wav --lufs-min -24 --lufs-max -22 --tp-max -1` REFUSED exit 3 and good.wav OK exit 0, run this review.
deliverable 2: jq duration_delta_flagged==true — planted-fail: record {flagged:true, duration_before:2, duration_after:99} passes exit 0 (delta never computed, no threshold, no tie to the actual file duration); flagged:false exit 1 and bare flagged:true exit 0, run; a no-delta edit is forced to lie true.
deliverable 3: hq_note non-whitespace grep — planted-fail: one-character note "x" passes exit 0, empty note exit 1, run; note path and <audio_file>/<record_file> are not required in target_files, so section 4 exact-target_files can pass a commit omitting all three.

standards: audio A2 one take per beat never looped / pauses are JSON / music bar-edited ducking never baked, A4 about -23 LUFS peak -1 dBTP (no key/value, needs take_lufs/take_tp_max tokens), A5 music_min_seconds, A6 sfx_max_seconds, A8 audio_min_mean_db — group [audio] injected but no check consumes any id; structure S2 audio is the only stored time and S1 trimmed silence becomes lead_s/tail_s are missing because structure is not in standards_groups.
deps: ASSET-PLAN named in ready_when produces the edit brief; the actual audio producers AUD-VOICE-TAKE, AUD-MUSIC-FIND, AUD-SFX-FIND and trigger AUD-EAR-VERDICT are unnamed, so an edit can be minted against a brief with no source file at sha; downstream AUD-WORD-ONSETS and BEAT-AUDIO-LINK dependents are not invalidated.

## Four lenses
category: still three atomic jobs (voice trim, sfx trim, music bar-edit/loop) under one id with one 5-min bucket; parameterise by kind per n-1743 or split music out.
video-agnostic: no video names in front matter, but Context injects "Hadi ARC/walkthrough" and every number (loudness, delta threshold) is absent rather than in standards, so worker taste fills them.
compartment: beat declared for all kinds; music is video level, unit sfx is unit level — compartment must follow kind at mint.
information flow: PDF->assets label kept, but an edit flows asset->asset under standards; the PDF is never read in any step or check.

verdict: change
change: replace deliverable 1 nonexistent `asset_checks.py audio` mode with loudness+signal+duration checks on the output file with standards tokens (lufs_min/lufs_max/tp_max/min_db/duration bounds); planted hot file must exit 3, good file exit 0
change: land n-1743 pack: audio_kind in instance_fill, per-kind compartment and loop rule (voice loop forbidden), ready_when naming AUD-VOICE-TAKE|AUD-MUSIC-FIND|AUD-SFX-FIND DONE at source sha, source sha pinned
change: deliverable 2 computes delta from duration_before/after against a delta_threshold_s token and ties duration_after to the measured file; bare boolean flag removed
change: standards_groups [audio, structure], subgroup/filter_tags/Context/review_method per n-1743 common edits, target_files required to include audio_file, record_file and hq note, voice edit fans out invalidation to AUD-WORD-ONSETS/BEAT-AUDIO-LINK
