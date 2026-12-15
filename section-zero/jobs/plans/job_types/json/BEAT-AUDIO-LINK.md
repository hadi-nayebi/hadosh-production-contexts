---
type_id: BEAT-AUDIO-LINK
title: "Link one beat's voice take and word timings"
group: json
subgroup: audio-line
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "audio-line", "beat", "atomic", "link", "transcript-ready"]
ready_when: "BEAT-TEXT-FILL instance for this beat and AUD-VOICE-TAKE + AUD-WORD-ONSETS instances for its take DONE at their source shas, AND `python3 plans/core/jobs/audio_checks.py ready-link <unit_file> <beat_id> --manifest <take_manifest> --entry <take_entry>` exits 0 at claim (beat text non-empty in the beat itself, never an old audio.transcript; manifest transcript equals the beat text; word items join to the transcript with distinct ids and ordered non-overlapping spans t1 > t0; words.take_sha256 == take_sha256; take is a relative path inside take_root), AND the audio standards carry current_voice (A13) and pause_after_range_s (A12)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "ready-link refuses (take not registered or escaping take_root, beat text empty, provenance missing, manifest transcript missing or != beat text, word items invalid, words.take_sha256 != take_sha256); current_voice or pause range standard missing (STOP); final-run clone takes before Hadi calls the final run (current_voice decides); a beat silent by the approved plan (nothing to link)"
inputs: ["take manifest @sha: entry {take (relative, inside take_root), take_sha256, take_dur_s, transcript, words{take_sha256, items}, provenance{source, generator, voice}}", "unit file @sha with the beat's filled text and its current pause_after_s (if any)", "audio standards (A1, A2, A12 pause range, A13 current_voice)", "transcript group (beat text is the locked transcript)"]
output: "beat.audio = {take, take_sha256, take_dur_s, lead_s, tail_s, transcript, words: {take_sha256, items}} copied exactly from the manifest entry (compartments/3 speech shape; silent_s removed; a pre-existing pause_after_s preserved exactly inside the A12 range, never dropped or invented); submit note values bound to the manifest entry and current_voice by audio_checks link-note"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "every deliverable exits 0; a non-maker reruns the audio_checks link and link-note commands and records yes/no with the manifest entry id in the review commit (jobs.py review --evidence); voice identity is mechanical against current_voice, the ear verdict stays final-run only"
film_or_system: film
skills_to_load: []
standards_groups: ["audio", "structure", "transcript"]
instance_fill: ["scope.unit", "scope.beat", "source=[<take_manifest> @sha, <unit_file> @sha]", "target_files=[<unit_file>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[/unit/beats/<beat_index>/audio]", "may_create_paths=[/unit/beats/<beat_index>/audio]", "resolve={video_config, unit_file, take_manifest, take_entry=manifest entry id of this beat's take, take_root=video config take_root, beat_id=scope.beat, beat_index=stdout of `python3 plans/core/jobs/audio_checks.py beat-index <unit_file> <beat_id>` at mint (never typed by hand), current_voice=standards.audio.current_voice (A13), pause_min=standards.audio.pause_after_range_s[0] (A12), pause_max=standards.audio.pause_after_range_s[1] (A12), pause_after_s=the beat's pause_after_s in the unit file at its source sha, or the literal none when the beat carries none (minted, never chosen by the worker), lead_s=lead named for this beat on the minting UNIT-AUDIO-PASS row else 0, tail_s=tail named on that row else 0 (default 0/0, never chosen by the worker), lead_inbox}"]
info_flow: "assets->JSON"
compartment: beat
deliverables: [{"kind": "json_path", "path": "<unit_file>#/unit/beats/<beat_index>/audio", "check": "python3 plans/core/jobs/audio_checks.py link <unit_file> <beat_id> --manifest <take_manifest> --entry <take_entry> --voice <current_voice> --take-root <take_root> --lead <lead_s> --tail <tail_s> --pause-min <pause_min> --pause-max <pause_max> --pause <pause_after_s> --lead-max <pause_max> --tail-max <pause_max>"}, {"kind": "json_path", "path": "<unit_file>#/unit/beats/<beat_index>", "check": "bash -c \"test \\\"$(python3 plans/core/jobs/audio_checks.py beat-index <unit_file> <beat_id>)\\\" = <beat_index>\""}, {"kind": "json_path", "path": "<unit_file>", "check": "python3 plans/core/compartments/check_all.py --config <video_config>"}, {"kind": "json_path", "path": "<unit_file>#/unit/beats/<beat_index>/audio", "check": "python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit_file>,plans/job_instances/<instance_id>.md,plans/hq/<lead_inbox>/<instance_id>-submit.md --before-dir /tmp/<instance_id>/before --after-dir /tmp/<instance_id>/after"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/audio_checks.py link-note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --manifest <take_manifest> --entry <take_entry> --voice <current_voice>"}]
hadi_verdict: false
git_schema: {"submit": {"trailers_add": ["Source-Sha"], "refuses": ["manifest_sha_mismatch", "missing_provenance", "words_past_duration"]}}  # overrides only; TEMPLATE + groups/<group>.md default
written_by: Ravi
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

# BEAT-AUDIO-LINK — Link one beat's voice take and word timings

## 1. Start
Point one beat at its registered voice take. Audio is the only stored time source, so this re-times everything anchored to the beat by calculation.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the manifest entry <take_entry> in <take_manifest> at its source sha
2. the beat <beat_id> in <unit_file> at its source sha, found by beat-index (never by counting)
3. timing rules in plans/core/compartments/README.md and the compartments_core.py docstring at head (audio is the only stored time)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Ready + snapshot (1 min): run the ready-link command from ready_when — it refuses empty beat text (an old audio.transcript never substitutes), a missing or mismatched manifest transcript, invalid word items and words.take_sha256 != take_sha256 at claim, so bad inputs HELD before any work (non-zero → `lifecycle: HELD`, held_on names the missing producer or the mismatch); `install -D <unit_file> /tmp/<instance_id>/before/<unit_file>`.
3. Copy take, take_sha256, take_dur_s, transcript and words {take_sha256, items} from the manifest entry into beats[<beat_index>].audio; lead_s/tail_s exactly the minted <lead_s>/<tail_s> (0/0 unless the minting row names them); preserve pause_after_s exactly as minted <pause_after_s> (keep the key at that value, or keep it absent when minted none); remove silent_s (2 min).
4. Prove (1 min): `install -D <unit_file> /tmp/<instance_id>/after/<unit_file>`; run every deliverable check; write the inbox note with exactly one line each: `instance: <instance_id>`, `take_sha256: <manifest entry take_sha256>`, `manifest_entry: <take_entry>`, `provenance: <entry provenance source> / <entry provenance generator>`, `voice: <current_voice>`, `result: <at least 3 distinct words>`; link-note binds every value to the manifest/current_voice.
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths` plus `may_create_paths`.
- ready-link at claim: beat text non-empty, manifest transcript present and equal to it, word items valid, words.take_sha256 == take_sha256 (any refusal HELD before work, never a partial link)
- audio_checks link exit 0: exact compartments/3 shape, take/sha/duration/transcript/word items equal the manifest entry AND the word items themselves join to the transcript with distinct ids and ordered non-overlapping spans t1 > t0 inside [0, take_dur_s] (banana/duplicate-id/zero-span items refuse even when copied exactly); provenance source+generator+voice present, voice == current_voice; take resolves inside take_root (../, absolute and symlink escapes refuse) and the real take file hashes to take_sha256; lead_s/tail_s equal the minted plan values (default 0/0; lead 999 refused); pause_after_s inside the A12 range and exactly the minted pre-link value (999/-5, dropped and invented pauses refuse); silent_s refused; the real take probes as audio with measured duration within 0.15s of take_dur_s (text bytes with a matching hash refuse); word items carry exact id/w/t0/t1 keys; lead_s/tail_s also bounded by the A12 standards max, so a minted 999 refuses
- beat-index of beat_id equals the minted beat_index (the right beat, not any index)
- check_all.py exit 0
- jobs.py check exit 0 with the before/after snapshots from steps 2 and 4
- link-note exit 0: exactly one instance/take_sha256/manifest_entry/provenance/voice/result line each; take_sha256 and manifest_entry equal the manifest entry, provenance equals '<source> / <generator>' from the entry, voice equals current_voice and the entry provenance voice, result at least 3 distinct words (fake sha/entry/provenance/voice refuse)

## 5. Report + git stamp
Subject: `<instance_id> link take for <beat>`
Trailers: `Job-Type: BEAT-AUDIO-LINK@v7` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: add trailer `Source-Sha: <take_manifest sha>` (git_schema override)

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- ready-link refuses at claim: HELD on the exact producer (BEAT-TEXT-FILL for empty beat text, AUD-VOICE-TAKE or AUD-WORD-ONSETS for a bad manifest entry: missing transcript, invalid word items, words sha mismatch, escaping take path), never a partial link.
- Take duration changed vs previous link: add a JSON-CHECK instance for every visual anchored to this beat (retake delta).
