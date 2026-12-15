---
type_id: UNIT-AUDIO-PASS
title: "Own one unit's audio line to an audio-only unit"
group: json
subgroup: audio-line
version: 7
status: draft-for-review
kind: composite
children: ["BEAT-TEXT-FILL", "AUD-VOICE-TAKE", "AUD-WORD-ONSETS", "BEAT-AUDIO-LINK", "UNIT-AUDIO-FEEL", "JSON-CHECK"]
owner: lead
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "audio-line", "unit", "composite", "transcript-ready"]
ready_when: "BEAT-CREATE DONE for this scope.video,scope.unit at the pinned unit sha AND transcript locked (TX instance DONE at sha in source) AND no other UNIT-AUDIO-PASS live or DONE for this video+unit (instance_checks one-open --key scope.video,scope.unit refuses)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "transcript not locked; another UNIT-AUDIO-PASS live or DONE for this video+unit; unit already approval stage 100"
inputs: ["unit file @sha with beat containers (BEAT-CREATE)", "locked transcript @sha", "video + unit standards{} @sha"]
output: "audio line complete: every beat text-filled, voiced, onset-aligned and audio-linked, pauses felt, JSON-CHECK green, /unit/audio_line_status = done; staging/playable is LIVE-PROMOTE's promise, not this type's"
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "the close deliverable exits 0: beat ids recomputed from the unit file at pinned unit_sha (git show, never the working file; a beat removed at close still owes its children), child state read from front matter only (body-quoted lifecycle/type/parent lines refuse), exactly one finished BEAT-TEXT-FILL, AUD-VOICE-TAKE, AUD-WORD-ONSETS and BEAT-AUDIO-LINK child per real beat id, one-open re-run at close exits 0, bound check_all exits 0 with video_config bound to scope.video/unit; then a non-maker plays the unit end to end and records yes/no; close binds unit_sha/unit_file/unit_id to the parent source pin and scope.video/scope.unit, strict duplicate-key YAML/JSON parsing, exactly one finished UNIT-AUDIO-FEEL and JSON-CHECK regardless of source, beat children empty scope.scene with source@hex-sha pins, target_files, depends_on and claimed_at<=done_at in dependency order (--strict-children), reviewer/one-open identity normalised past zero-width and case"
film_or_system: film
skills_to_load: []
standards_groups: ["audio", "structure"]
instance_fill: ["scope.video, scope.unit", "source=[unit file @<unit_sha>, locked transcript @sha, standards @sha, video_config @sha]", "target_files=[plans/job_instances/<instance_id>.md, <unit_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md] plus child instance files minted at claim", "target_paths=[/unit/audio_line_status] (parent writes only its own status; beat paths belong to children)", "may_create_paths=[/unit/audio_line_status]", "resolve={video_config (config whose video == scope.video and whose unit entry <unit_id> resolves to <unit_file>), video_config_sha256=<sha256 of video_config bytes at mint>, unit_file, unit_id=scope.unit, unit_sha=the parent source pin sha for unit_file, scope_video=scope.video, lead_inbox}"]
info_flow: "assets->JSON"
compartment: unit
deliverables: [{"kind": "children", "path": "plans/job_instances/<instance_id>.md", "check": "python3 plans/core/jobs/instance_checks.py close <instance_id> --expect-types BEAT-TEXT-FILL,AUD-VOICE-TAKE,AUD-WORD-ONSETS,BEAT-AUDIO-LINK,UNIT-AUDIO-FEEL,JSON-CHECK --unit <unit_file> --unit-sha <unit_sha> --beat-types BEAT-TEXT-FILL,AUD-VOICE-TAKE,AUD-WORD-ONSETS,BEAT-AUDIO-LINK --strict-children"}, {"kind": "json_path", "path": "<unit_file>#/unit/audio_line_status", "check": "python3 plans/core/jobs/json_checks.py eq <unit_file> /unit/audio_line_status done && python3 plans/core/jobs/json_checks.py eq <unit_file> /unit/id <unit_id>"}, {"kind": "file", "path": "<unit_file>", "check": "python3 plans/core/jobs/json_checks.py eq <video_config> /video <scope_video> && python3 plans/core/jobs/container_checks.py bound --config <video_config> --config-sha256 <video_config_sha256> --target <unit_file> --unit-id <unit_id>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require audio_line_status,result --words result:3 --equal audio_line_status=done --no-failed --exact-keys"}, {"kind": "children", "path": "plans/job_instances/<instance_id>.md", "check": "python3 plans/core/jobs/instance_checks.py one-open <instance_id> --key scope.video,scope.unit"}]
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

# UNIT-AUDIO-PASS — Own one unit's audio line to an audio-only unit

## 1. Start
Parent for one unit's audio line. This parent mints the children at claim (OPS-INSTANCE-CREATE is the minter of record for later gap children); own work is only minting and wrap-up. Children carry scope.video,scope.unit,scope.beat so close counts are per beat.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. unit file beats[] at the pinned sha (the close check recomputes beat ids from it; no count is trusted from resolve)
2. locked transcript
3. injected standards audio (A2 one voiced take per beat), structure (S1 no stored time; audio is the only stored time)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Mint children (2 min): per beat id read from the pinned unit file's beats[] one BEAT-TEXT-FILL, one AUD-VOICE-TAKE, one AUD-WORD-ONSETS and one BEAT-AUDIO-LINK; then UNIT-AUDIO-FEEL and JSON-CHECK; parent_instance = this instance, dependency order per beat text -> take -> onsets -> link, then feel -> check (the take and onset types require a parent UNIT-AUDIO-PASS mint and BEAT-AUDIO-LINK is ready only on both); each child carries source=[path@hex-sha pins], non-empty target_files and depends_on_instances in that order; instance_checks missing --expect-types BEAT-TEXT-FILL,AUD-VOICE-TAKE,AUD-WORD-ONSETS,BEAT-AUDIO-LINK,UNIT-AUDIO-FEEL,JSON-CHECK --unit <unit_file> --unit-sha <unit_sha> --beat-types BEAT-TEXT-FILL,AUD-VOICE-TAKE,AUD-WORD-ONSETS,BEAT-AUDIO-LINK exits 0 (per-beat fan-out recomputed from the pinned unit file, never type-presence only).
3. Wait HELD on children (0 own min): held_on names the open children; held time leaves the kill clock.
4. Close (3 min): close deliverable (beat ids recomputed from <unit_file>, one finished text/take/onsets/link child per real beat), one-open re-run at close, check_all exits 0, write /unit/audio_line_status = done (the only parent write), note via asset_checks with audio_line_status=done bound.
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly target_files; JSON diff inside /unit/audio_line_status only.
- close exit 0 with beat ids recomputed from the unit file at pinned unit_sha (front-matter-only child state): exactly one finished BEAT-TEXT-FILL, AUD-VOICE-TAKE, AUD-WORD-ONSETS and BEAT-AUDIO-LINK per real beat id, all with non-maker review; a ghost beat scope, a missing take/onset child or a count short of beats[] refuses
- one-open re-run at close exit 0; video_config bound to scope.video and unit entry; target_files includes the parent instance file: no second UNIT-AUDIO-PASS live or DONE for this video+unit, even if both claimed before either landed
- audio_line_status equals done by json_checks eq, and the note binds audio_line_status=done
- hq note passes asset_checks note --instance
- close binds unit_sha to the parent source pin for unit_file and unit id to scope.unit (a smaller obligation at another sha, or a banana unit id, refuses); strict duplicate-key parsing of instance front matter and pinned unit JSON, non-object/non-string beat records refuse
- exactly one finished UNIT-AUDIO-FEEL and one finished JSON-CHECK regardless of source; beat children scope.scene empty, source pins hex, done_at parseable in dependency order; reviewer and one-open identity normalised past zero-width/case, duplicate lifecycle keys refuse
- note strict known-key format with --no-failed --exact-keys (heading/table/checkbox duplicates, FAILED/negated/banana results and extra keys refuse); config parsed strictly (duplicate video keys refuse) and sha256-pinned

## 5. Report + git stamp
Subject: `<instance_id> audio line done`
Trailers: `Job-Type: UNIT-AUDIO-PASS@v7` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A child REJECTED twice: ESCALATED, parent stays HELD naming the child.
