---
type_id: AUD-VOICE-TAKE
title: "Generate one beat voice take from the locked beat text"
group: asset
subgroup: audio
version: 6
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "audio", "voice", "take", "beat"]
ready_when: "BEAT-TEXT-FILL instance for this beat DONE at source sha (beat.text = locked transcript words) AND parent UNIT-AUDIO-PASS instance minted this row AND audio standards carry current_voice (A13) and take loudness bounds; ASSET-PLAN row alone is NOT ready (it carries no locked text)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "beat text missing or sha-mismatched; current_voice or take loudness standard missing (STOP at mint, HELD on the standards-keys job D2); a take for this beat already DONE at the same transcript sha in the same scope (base, or same scope.variant set/alt); scope.variant set but take_file resolves to the base takes/<beat_id>.wav path (alt would overwrite base); clone/final-run voice before Hadi calls the final run (current_voice decides)"
inputs: ["unit file @sha with beat.text filled by BEAT-TEXT-FILL", "audio standards (A1, A2, A4, A8, A13)", "transcript group (T1: speak the locked words exactly)"]
output: "WORDS UNPROVEN at seal: spoken-word proof is AUD-WORD-ONSETS C27 downstream, which invalidates this take on mismatch — a sine tone passing signal/loudness is NOT a finished take until onsets pass. take_file WAV speaking exactly this beat's locked text, no baked leading/trailing pause (pauses are JSON lead_s/tail_s), plus take_record (key: value lines) {beat_id, voice, tool, format, duration_s, transcript_sha, sha256} for ASSET-REGISTER / BEAT-AUDIO-LINK manifest entry"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "every deliverable command exits 0; non-maker re-runs the planted refusals (silent take, hot take, clone voice in record, swapped take file) and confirms each refuses; voice identity is mechanical against current_voice, ear verdict stays final-run only"
film_or_system: film
skills_to_load: []
standards_groups: ["audio", "transcript", "structure"]
instance_fill: ["scope.unit", "scope.beat", "source=[<unit_file> @sha]", "target_files=[<take_file>, <take_record>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={unit_file, beat_id=scope.beat, transcript_sha=sha256 of beat.text at mint, take_file=<video assets dir>/audio/takes/<beat_id>.wav for base, <video assets dir>/audio/takes/<set_id>/<alt_id>/<beat_id>.wav when scope.variant=<set_id>/<alt_id> is set (an alt take never writes the base take path), take_record beside take_file as <beat_id>.take.yaml in the same directory, current_voice=standards.audio.current_voice (A13), tts_tool=standards.audio.tts_tool, dur_tol_s, max_silence_s (named at mint), audio_min_mean_db=standards.audio.audio_min_mean_db (A8), take_lufs_min=standards.audio.take_lufs[0], take_lufs_max=standards.audio.take_lufs[1], take_tp_max=standards.audio.take_tp_max, min_duration_s, max_duration_s (mint bounds from beat word count, named on the UNIT-AUDIO-PASS row, never chosen by the worker), lead_inbox}"]
info_flow: "transcript->assets"
compartment: beat
ab_role: variant-scoped
ab_existing: refuse
deliverables: [{"kind": "file", "path": "<take_file>", "check": "python3 plans/core/jobs/asset_checks.py signal <take_file> --min-db <audio_min_mean_db>"}, {"kind": "file", "path": "<take_file>", "check": "python3 plans/core/jobs/asset_checks.py loudness <take_file> --lufs-min <take_lufs_min> --lufs-max <take_lufs_max> --tp-max <take_tp_max>"}, {"kind": "file", "path": "<take_file>", "check": "python3 plans/core/jobs/asset_checks.py duration <take_file> --min <min_duration_s> --max <max_duration_s>"}, {"kind": "file", "path": "<take_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <take_record> sha256 <take_file>"}, {"kind": "file", "path": "<take_record>", "check": "python3 plans/core/jobs/asset_checks.py record-eq <take_record> --equal 'voice=<current_voice>;tool=<tts_tool>;beat_id=<beat_id>;transcript_sha=<transcript_sha>'"}, {"kind": "file", "path": "<take_record>", "check": "python3 plans/core/jobs/asset_checks.py record-values <take_record> --numeric duration_s:<min_duration_s>:<max_duration_s>,lead_s:0:<max_silence_s>,tail_s:0:<max_silence_s> --pattern 'format=^wav$'"}, {"kind": "file", "path": "<take_record>", "check": "bash -c \"awk -v a=$(ffprobe -v error -show_entries format=duration -of csv=p=0 <take_file>) -v b=$(grep -E '^duration_s:' <take_record>|awk '{print $2}') -v tol=<dur_tol_s> 'BEGIN{exit !(a-b<tol&&b-a<tol)}'\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next --words result:3,next:3 && test \"$(grep -E '^sha256:' plans/hq/<lead_inbox>/<instance_id>-submit.md)\" = \"$(grep -E '^sha256:' <take_record>)\" && grep -Eq '^duration_s: [0-9.]+$' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
hadi_verdict: false
git_schema: {}  # overrides only; TEMPLATE + groups/<group>.md default
written_by: Noema
reviewed_by: ""
# ----- instance fields (empty in the type) -----
instance_id: ""
type_version: ""
lifecycle: ""
held_on: ""
objective: ""
source: []
scope: {video: "", unit: "", segment: "", scene: "", beat: ""}
target_files: []
target_paths: []
may_create_paths: []
depends_on_instances: []
parent_instance: ""
redo_of: ""
deadline: ""
claimed_by: ""
claimed_at: ""
maker_run: ""
held_since: ""
held_minutes: 0
done_at: ""
own_minutes: ""
attempts: 0
---

# AUD-VOICE-TAKE — Generate one beat voice take from the locked beat text

## 1. Start
One take per beat (A2). The ASSET-PLAN row names this type as producer; the words come from BEAT-TEXT-FILL at sha, never from the plan row. Instances are HELD until the standards-keys job (D2) lands take_lufs/take_tp_max keys; the check commands are runnable the moment the tokens resolve — no fake check is named meanwhile.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the audio standards group (A1 voice stage, A2 one take/no baked pauses, A4 loudness gate, A8 silence floor, A13 current_voice)
2. this beat's locked text in the unit file at source sha
3. transcript group T1

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check (CLAIMABLE, unclaimed, sources present at sha, not FROZEN) → python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane>; loser (claimed_by != self at fresh head) takes other work. Then verify beat.text sha256 == <transcript_sha> before generating (text changed after mint = HELD).
2. Generate (4 min): run the TTS tool named by the audio standards at voice <current_voice> on exactly beat.text (no added/changed words, T1); write WAV to <take_file>; trim baked lead/tail silence to the mint bounds (pauses become JSON lead_s/tail_s at link time, A2/S1); write <take_record> key: value lines {beat_id, voice, tool=<tts_tool>, format: wav, duration_s measured, lead_s, tail_s measured, transcript_sha, sha256 of the take file}. Never record a human/clone take; voice is the A13 standard, not a person name in the type.
3. Check + seal (1 min): run every deliverable check and the planted refusals; seal (jobs.py seal <instance_id> --output <take_file>); readback at remote head recomputing sha256 and ffprobe duration of the fetched take — a 200 proves nothing for a binary; inbox note with exact sha256: line copied from take_record + duration_s: line. Parent UNIT-AUDIO-PASS must list AUD-VOICE-TAKE + AUD-WORD-ONSETS children before BEAT-AUDIO-LINK; mint refused otherwise (named parent dependency).

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- signal, loudness and duration inside the mint/standards bounds (silent or hot take refuses)
- take_record sha256 tied to the real take file (record-sha-full); voice == current_voice, beat_id and transcript_sha tied (record-eq); duration_s in bounds, format wav (record-values)
- consumers: AUD-WORD-ONSETS (take at sha), ASSET-REGISTER (manifest entry), BEAT-AUDIO-LINK (provenance voice == A13)

## 5. Report + git stamp
Subject: `<instance_id> voice take for <beat_id>`
Trailers: `Job-Type: AUD-VOICE-TAKE@v6` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Missing current_voice/take-loudness standard at claim: HELD held_on the standards-keys job (D2), never invent bounds.
