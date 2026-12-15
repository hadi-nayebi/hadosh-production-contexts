---
type_id: UNIT-CREATE
title: "Create one empty unit file and point to it"
group: json
subgroup: containers-A0
version: 8
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "container", "unit", "atomic", "no-input"]
ready_when: "VIDEO-CREATE DONE (the video root exists at sha) AND the locked unit list at sha, produced by OPS-INSTANCE-CREATE at mint by deriving it from the locked transcripts (fixed lock records, T1, changed only through TX-AMEND) with its provenance file pinning each unit's transcript path@blob-sha in source, AND no unit file and no pointer exist for this unit"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "unit file already exists (`test ! -e` refuses); the root already points to this unit (container_checks no-pointer refuses); video root missing"
inputs: ["video root @sha", "locked unit list file @sha (unit ids in story order, one per line; produced by OPS-INSTANCE-CREATE at mint from the locked transcripts, never hand-written); unit_list deliverable is kind input_proof only, outside target_files: locked input, never written or committed by this job", "unit-list provenance file @sha (one '<unit_id> <transcript_path>@<blob_sha>' line per unit, same order; each transcript is a locked transcript in source)", "the locked transcript files themselves @sha", "unit id, title, index and include path in scope/resolve", "video config, timing standards and compartment player @sha (sha256 pins in resolve)"]
output: "<unit_file> = {schema: compartments/3, unit: {id, title, scenes: [], beats: []}} and one {id, include} pointer inserted in /video/units at its story position; nothing else changes"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/jobs/container_checks.py pointer <video_json> --id <unit_id> --include <unit_include> --order <unit_list> exits 0 and python3 plans/core/jobs/container_checks.py unit-empty <unit_file> --id <unit_id> --title <unit_title> exits 0; the non-maker reruns both from fresh git; strict duplicate-key JSON and exact root shape in unit-empty/pointer/no-pointer, before copy byte-bound to the video root at its source sha, player/timing/video-config sha256-pinned from source, note strict known-key format, provenance read from the instance source itself with canonical index"
film_or_system: film
skills_to_load: []
standards_groups: ["structure", "audio"]
instance_fill: ["scope.unit", "source=[video root @<video_root_sha>, locked unit list file @sha, unit-list provenance file @sha, each locked transcript @<blob_sha>, video_config @sha, timing_standards @sha, player @sha]", "target_files=[<video_json>, <unit_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]; <unit_list> is an input proof only (deliverable kind input_proof), outside target_files and exempt from the commit-touches-exactly-target_files check", "target_paths=[/video/units]", "may_create_paths=[new file <unit_file> (whole file), /video/units/* (one insert; later indices shift, proven by the pointer --before check)]", "resolve={video_json, unit_file, unit_id=scope.unit, unit_title, unit_index=canonical 0-based position of unit_id in the locked list, video_root_sha=<source pin sha of video_json>, unit_include=<unit_file> (the pointer include equals the created unit_file exactly), unit_list, unit_list_provenance, video_config, video_config_sha256=<sha256 of video_config bytes>, timing_standards, timing_standards_sha256=<sha256 of timing_standards bytes>, player=<the compartment player path empty-play runs>, player_sha256=<sha256 of player bytes>, lead_inbox}"]
info_flow: "transcript"
compartment: unit
deliverables: [{"kind": "file", "path": "<unit_file>", "check": "python3 plans/core/jobs/container_checks.py unit-empty <unit_file> --id <unit_id> --title <unit_title>"}, {"kind": "json_path", "path": "<video_json>#/video/units", "check": "python3 plans/core/jobs/container_checks.py pointer <video_json> --id <unit_id> --include <unit_include> --order <unit_list> --before $BEFORE_DIR/<video_json> --unit-file <unit_file> --before-sha <video_root_sha> --before-path <video_json>"}, {"kind": "file", "path": "<unit_file>", "check": "python3 plans/core/jobs/container_checks.py bound --config <video_config> --config-sha256 <video_config_sha256> --target <unit_file> --unit-id <unit_id>"}, {"kind": "file", "path": "<unit_file>", "check": "python3 plans/core/jobs/container_checks.py empty-play <unit_file> --standards <timing_standards> --player <player> --player-sha256 <player_sha256> --standards-sha256 <timing_standards_sha256>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys unit_id,title,index,player,empty_play --expect unit_id=<unit_id>,title=<unit_title>,index=<unit_index>,empty_play=yes,player=<player> --exact-keys"}, {"kind": "input_proof", "path": "<unit_list>", "check": "python3 plans/core/jobs/container_checks.py unit-list-provenance <unit_list> --provenance <unit_list_provenance> --index <unit_index> --unit-id <unit_id> --instance-file plans/job_instances/<instance_id>.md"}]
hadi_verdict: false
git_schema: {"submit": {"commits": ["job_file", "unit_file", "video_file", "inbox_file"], "requires": ["may_create_paths"], "refuses": ["beats_or_scenes_filled"]}}  # overrides only; TEMPLATE + groups/<group>.md default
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

# UNIT-CREATE — Create one empty unit file and point to it

## 1. Start
Create the container for one story unit (S3: the unit owns flat scenes[] and beats[]; each beat later carries scene_id). Music stays at video level (no music key in a unit); pauses are beat audio values set by audio types (A2), so the unit carries no pause plan.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. <video_json> at head
2. plans/job_types/json/STRUCTURE_OPTIONS_PROPOSAL.md option C at head
3. plans/context/COMPARTMENT_HIERARCHY.md unit rules at head
4. <unit_list> at the source sha (story order)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Claim guard + write (2 min): `test ! -e <unit_file>` and `container_checks.py no-pointer <video_json> --id <unit_id>` exit 0 (else CANCELLED); write <unit_file> exactly as {"schema": "compartments/3", "unit": {"id": <unit_id>, "title": <unit_title>, "scenes": [], "beats": []}}.
3. Insert {"id": <unit_id>, "include": <unit_include>} into /video/units at the position the locked unit list gives; change nothing else (1 min).
4. Run unit-empty, pointer (with the before copy), bound (config entry proven to be this file) and empty-play; write the note with unit_id, title, index (the minted values), player and `empty_play: yes` (no created_sha/source_shas keys: the seal commit carries the shas) (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- The submit commit touches exactly `target_files` plus this instance's own job file; the root diff stays inside /video/units (one insert, later indices shifted), the unit file is the one new file.
- unit-empty exit 0: schema compartments/3, id and title equal the scope, scenes and beats empty, no music, no other keys (_readme refuses in unit-empty)
- pointer exit 0: exactly one {id, include}, no duplicate id or include, order follows the locked unit list, every other pointer and root key unchanged
- bound exit 0 on the created file; empty-play yes recorded in the note
- note values equal the minted unit_id/title/index (a wrong-values note refuses); unit-list provenance ids equal the locked list in order and every transcript blob sha recomputes from the locked transcript file, with unit_id at resolve.unit_index
- <unit_list> provenance deliverable is kind input_proof: locked input outside target_files, exempt from the commit-touches-exactly-target_files check; this job never writes or commits it
- pointer include equals the created unit_file (pointer --unit-file recomputes it; elsewhere/evil.json refuses)
- unit-list provenance: duplicate unit ids refuse, every provenance path is repo-relative and one of the locked transcripts named in source at its recomputed blob sha (unit-list-provenance)
- note player equals the resolve player empty-play actually ran (--player on empty-play, player=<player> in note expect; player: banana refuses)
- unit-empty/pointer/no-pointer parse JSON strictly (duplicate unit/beats/id/units/entry keys refuse) and pointer requires the exact root shape (extra top/video keys, banana standards, junk music refuse)
- before copy byte-equals the video root at video_root_sha (a fabricated before matching a root changed outside /video/units refuses); unit_id=scope.unit and index canonical (01 refuses in note and provenance)
- empty-play and bound pin player, timing_standards and video_config by source entry and sha256 (a fabricated echo player with banana timing standards refuses)
- note strict known-key format (--exact-keys: heading/table/checkbox/bold/equals/indented/capitalised duplicates, extra banana, FAILED lines and negated instance prose refuse)
- provenance reads locked transcript paths and blob shas from the instance source itself, refuses symlinks and non-canonical path spellings (banana.md, ./-prefixed paths refuse)

## 5. Report + git stamp
Subject: `<instance_id> create unit file`
Trailers: `Job-Type: UNIT-CREATE@v8` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
