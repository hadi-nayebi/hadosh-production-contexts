---
type_id: AUD-SFX-FIND
title: "Find one licensed sound effect for one planned cue"
group: asset
subgroup: audio
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "audio", "sfx", "find"]
ready_when: "ASSET-PLAN instance DONE at the pinned plan sha with a row medium audio, role sfx citing beat and anchor word AND audio standards carry sfx_min_seconds, sfx_max_seconds, sfx_leading_silence_max_s and found_provenance_keys"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "standard missing (STOP); a registered approved sfx already fills this row (reuse); the cue is not cited to a beat"
inputs: ["asset plan row", "audio standards{}"]
output: "one short sfx file (leading silence trimmed, first audible sample inside sfx_leading_silence_max_s) plus provenance (source, author, licence name/URL/proof, fit of at least 4 distinct words, beat, anchor) under the video assets folder; the beat link itself is a JSON job, not this one"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "every deliverable command exits 0 (duration, signal, loudness, provenance with licence allow-list and host); then a non-maker opens licence_url and confirms it permits this use, and judges fit to the plan row's mood; licence unclear = REJECTED"
film_or_system: film
skills_to_load: []
standards_groups: ["audio", "structure"]
instance_fill: ["scope.asset", "scope.beat", "target_files=[<sfx_file>, <provenance_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={sfx_file=<video assets dir>/audio/sfx/<asset_id>.<ext>, provenance_file=<video assets dir>/audio/sfx/<asset_id>.provenance.yaml, asset_id, beat_id, anchor_word, sfx_min_seconds=standards.audio.sfx_min_seconds, sfx_max_seconds=standards.audio.sfx_max_seconds, sfx_leading_silence_max_s=standards.audio.sfx_leading_silence_max_s, found_provenance_keys=standards.structure.found_provenance_keys, audio_min_mean_db=standards.audio.audio_min_mean_db, licence_allow=standards.structure.licence_allow, found_lufs_min=standards.audio.found_audio_lufs[0], found_lufs_max=standards.audio.found_audio_lufs[1], found_audio_tp_max=standards.audio.found_audio_tp_max, lead_inbox}"]
info_flow: "PDF->assets"
compartment: beat
deliverables: [{"kind": "file", "path": "<sfx_file>", "check": "python3 plans/core/jobs/asset_checks.py duration <sfx_file> --min <sfx_min_seconds> --max <sfx_max_seconds>"}, {"kind": "file", "path": "<sfx_file>", "check": "python3 plans/core/jobs/asset_checks.py signal <sfx_file> --min-db <audio_min_mean_db>"}, {"kind": "file", "path": "<sfx_file>", "check": "python3 plans/core/jobs/asset_checks.py leading-silence <sfx_file> --max-s <sfx_leading_silence_max_s>"}, {"kind": "file", "path": "<sfx_file>", "check": "python3 plans/core/jobs/asset_checks.py loudness <sfx_file> --lufs-min <found_lufs_min> --lufs-max <found_lufs_max> --tp-max <found_audio_tp_max>"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py provenance <provenance_file> --require <found_provenance_keys>,beat,anchor --licences <licence_allow> && python3 plans/core/jobs/asset_checks.py record-eq <provenance_file> --equal 'beat=<beat_id>;anchor=<anchor_word>' && python3 plans/core/jobs/asset_checks.py min-words <provenance_file> --words fit:4"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require asset,beat,anchor,result --equal 'asset=<asset_id>;beat=<beat_id>;anchor=<anchor_word>' --words result:3"}]
hadi_verdict: false
git_schema: {}  # overrides only; TEMPLATE + groups/<group>.md default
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

# AUD-SFX-FIND — Find one licensed sound effect for one planned cue

## 1. Start
One cue, one file. Sound effects are sparse by standard; if the plan row looks like a second cue on the same beat, check the standards before finding anything.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the plan row and the beat's words around its anchor
2. audio standards (sfx rules, loudness)
3. the registry, for reuse

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Search licensed libraries for 3 candidates (4 min).
3. Pick one, trim leading silence so the first audible sample sits inside sfx_leading_silence_max_s, write provenance with beat and anchor bound to the plan row and fit of at least 4 distinct words (3 min).
4. Run every deliverable check (duration inside sfx_min_seconds..sfx_max_seconds, signal, leading-silence, loudness, provenance); hand to ASSET-REGISTER (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- length between sfx_min_seconds and sfx_max_seconds (both standards-supplied and resolve-filled; an unfilled token is refused by name)
- first audible sample within sfx_leading_silence_max_s of the file start (leading-silence check), so the cue lands on its anchor word
- every provenance key non-empty, beat and anchor equal the plan row, fit at least 4 distinct words
- licence allows public repo + published video
- integrated loudness and true peak inside the found-audio standards
- submit note asset, beat and anchor equal this instance's values, not merely present

## 5. Report + git stamp
Subject: `<instance_id> sfx found`
Trailers: `Job-Type: AUD-SFX-FIND@v7` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- No clearly licensed candidate in the time box: SUBMIT the candidates and why each failed, never a doubtful file.
