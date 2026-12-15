---
type_id: VIDEO-CREATE
title: "Create the video root file"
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
filter_tags: ["json", "container", "video", "atomic", "no-input"]
ready_when: "any time; one per video"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "video.json already exists for this video"
inputs: ["video slug", "per-video config (paths, unit count, standards)"]
output: "video.json: ordered unit pointers (empty list), standards block, empty music slot, schema version"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/compartments/check_all.py --config <video config> --allow-missing exits 0, then a non-maker opens the file in the player (empty-play) and records yes/no"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.video", "target_files=[<video_dir>/video.json]", "may_create_paths=[/]", "source=[per-video config @sha]", "resolve={video config, unit file, video json, lead inbox, beat map list, all unit ids, and every index token}"]
info_flow: "conversation->standards"
compartment: video
deliverables: [{kind: json_path, path: "<video json>#/video/units", check: "python3 plans/core/jobs/json_checks.py len <video json> /video/units --equal 0"}, {kind: json_path, path: "<video json>#/video/standards", check: "python3 plans/core/jobs/json_checks.py len <video json> /video/standards --min 1"}, {kind: file, path: "<video json>", check: "python3 plans/core/compartments/check_all.py --config <video config> --allow-missing <all unit ids>"}, {kind: hq_note, path: "plans/hq/<lead inbox>/<instance_id>-submit.md", check: "test -f plans/hq/<lead inbox>/<instance_id>-submit.md"}]
instance_fill: ["scope.video", "target_files=[<video_dir>/video.json]", "may_create_paths=[/]", "source=[per-video config @sha]", "resolve={video config, unit file, video json, lead inbox, beat map list, and every index token}"]
info_flow: "transcript"
compartment: video
deliverables: [{kind: json_path, path: "<video json>#/video/units", check: "python3 plans/core/jobs/json_checks.py len <video json> /video/units --equal 0"}, {kind: json_path, path: "<video json>#/video/standards", check: "python3 plans/core/jobs/json_checks.py len <video json> /video/standards --min 1"}, {kind: file, path: "<video json>", check: "python3 plans/core/compartments/check_all.py --config <video config> --allow-missing <all unit ids>"}, {kind: hq_note, path: "plans/hq/<lead inbox>/<instance_id>-submit.md", check: "test -f plans/hq/<lead inbox>/<instance_id>-submit.md"}]
hadi_verdict: false
git_schema: {submit: {requires: [may_create_paths], refuses: [unit_files_created]}}  # overrides TEMPLATE default; creates the video file + empty unit pointer list only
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

# VIDEO-CREATE — Create the video root file

## 1. Start
Create the root JSON for one video. It holds only pointers to unit files plus video-wide fields; it never holds beats or film time.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. plans/context/COMPARTMENT_HIERARCHY.md (root rules)
2. plans/job_types/json/STRUCTURE_OPTIONS_PROPOSAL.md (option C, decided 2026-12-15)
3. per-video config plans/context/compartments.config.json
4. plans/core/compartments/README.md (generic core; no video names in core)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Write video.json from the per-video config: schema_version, units: [], standards (timing offsets by name), music: null (4 min).
3. Run check_all.py on it; expect exit 0, zero findings (1 min).
4. Load it in the player via scene_load.js: empty video plays without error (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths` plus `may_create_paths`.
- check_all.py exit 0 on video.json
- scene_load.js loads it with no error
- no beat, scene or time value stored in video.json

## 5. Report + git stamp
Subject: `<instance_id> create video.json`
Trailers: `Job-Type: VIDEO-CREATE@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
