---
type_id: UNIT-CREATE
title: "Create one empty unit file and point to it"
group: json
subgroup: containers-A0
version: 3
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]  # role; each lead's lanes.yaml maps roles to its own side chats
filter_tags: ["json", "container", "unit", "atomic", "no-input"]
ready_when: "video.json exists"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "unit file already exists; video.json missing"
inputs: ["video.json", "locked transcript unit list (unit id, number, title)"]
output: "unit-NN.json with empty scenes[] and beats[], shared unit fields (music, grammar) empty, default pause plan; pointer added to video.json in order"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: "non-maker"
review_method: "python3 plans/core/compartments/check_all.py --config <video config> --allow-missing exits 0, then a non-maker confirms pointer order matches the unit order in the transcript and records yes/no"
film_or_system: film
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.unit", "target_files=[video.json, unit-NN.json]", "target_paths=[/video/units/<n>]", "may_create_paths=[/ (unit file), /video/units/<n>]", "source=[video.json @sha, TRANSCRIPT_LOCKED unit list @sha]", "resolve={video config, unit file, video json, lead inbox, beat map list, unit file name, unit ids not yet created, and every index token}"]
info_flow: "transcript"
compartment: unit
deliverables: [{kind: file, path: "<unit file>", check: "python3 plans/core/compartments/check_all.py --config <video config> --allow-missing <unit ids not yet created>"}, {kind: json_path, path: "<video json>#/video/units/<i>", check: "python3 plans/core/jobs/json_checks.py eq <video json> /video/units/<i> <unit file name>"}, {kind: hq_note, path: "plans/hq/<lead inbox>/<instance_id>-submit.md", check: "test -f plans/hq/<lead inbox>/<instance_id>-submit.md"}]
instance_fill: ["scope.unit", "target_files=[video.json, unit-NN.json]", "target_paths=[/video/units/<n>]", "may_create_paths=[/ (unit file), /video/units/<n>]", "source=[video.json @sha]", "resolve={video config, unit file, video json, lead inbox, beat map list, and every index token}"]
info_flow: "transcript"
compartment: unit
deliverables: [{kind: file, path: "<unit file>", check: "python3 plans/core/compartments/check_all.py --config <video config> --allow-missing <unit ids not yet created>"}, {kind: json_path, path: "<video json>#/video/units/<i>", check: "python3 plans/core/jobs/json_checks.py eq <video json> /video/units/<i> <unit file name>"}, {kind: hq_note, path: "plans/hq/<lead inbox>/<instance_id>-submit.md", check: "test -f plans/hq/<lead inbox>/<instance_id>-submit.md"}]
hadi_verdict: false
git_schema: {submit: {commits: [job_file, unit_file, video_file, inbox_file], requires: [may_create_paths], refuses: [beats_or_scenes_filled]}}  # new unit file + one pointer in the video file, same commit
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
done_at: ""
own_minutes: ""
attempts: 0
---

# UNIT-CREATE — Create one empty unit file and point to it

## 1. Start
Create the container for one story unit. The unit owns its beats (flat beats[]) and its scenes (flat scenes[]); each beat later carries scene_id.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. video.json at head
2. STRUCTURE_OPTIONS_PROPOSAL.md option C
3. COMPARTMENT_HIERARCHY.md unit rules
4. per-video config: default pause standard

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Write unit-NN.json: id, title, scenes: [], beats: [], shared: {music: null, grammar: null}, pause_plan: default (2 min).
3. Insert the pointer into video.json at its position (1 min).
4. check_all.py + empty-play on both files (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths` plus `may_create_paths`.
- unit file exists with scenes[] and beats[] empty
- video.json pointer at the right index, nothing else changed
- check_all.py exit 0

## 5. Report + git stamp
Subject: `<instance_id> create unit-NN`
Trailers: `Job-Type: UNIT-CREATE@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 10 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
