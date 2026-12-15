---
type_id: BEAT-CREATE
title: "Create the beat containers for one unit"
group: json
subgroup: containers-A1
version: 3
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]  # role; each lead's lanes.yaml maps roles to its own side chats
filter_tags: ["json", "container", "beat", "atomic", "transcript-ready"]
ready_when: "unit file exists AND the unit's beat map at transcript lock"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "transcript not locked; beats already present"
inputs: ["unit-NN.json", "locked transcript beat map"]
output: "ordered beats[] with ids, empty audio/text/visual/choreo/metadata fields, state: empty, scene_id = default void scene"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: "non-maker"
review_method: "python3 plans/core/jobs/json_checks.py ids <unit file> /unit/beats --equal <beat map list> exits 0, then a non-maker plays the empty unit and records yes/no"
film_or_system: film
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.unit", "target_files=[unit-NN.json]", "may_create_paths=[/unit/beats/*]", "source=[unit file @sha, TRANSCRIPT_LOCKED @sha]", "resolve={video config, unit file, video json, lead inbox, beat map list, unit ids not yet created, and every index token}"]
info_flow: "transcript"
compartment: unit
deliverables: [{kind: json_path, path: "<unit file>#/unit/beats", check: "python3 plans/core/jobs/json_checks.py ids <unit file> /unit/beats --equal <beat map list>"}, {kind: file, path: "<unit file>", check: "python3 plans/core/compartments/check_all.py --config <video config> --allow-missing <unit ids not yet created>"}, {kind: hq_note, path: "plans/hq/<lead inbox>/<instance_id>-submit.md", check: "test -f plans/hq/<lead inbox>/<instance_id>-submit.md"}]
instance_fill: ["scope.unit", "target_files=[unit-NN.json]", "may_create_paths=[/unit/beats/*]", "source=[unit file @sha, TRANSCRIPT_LOCKED @sha]", "resolve={video config, unit file, video json, lead inbox, beat map list, and every index token}"]
info_flow: "transcript"
compartment: unit
deliverables: [{kind: json_path, path: "<unit file>#/unit/beats", check: "python3 plans/core/jobs/json_checks.py ids <unit file> /unit/beats --equal <beat map list>"}, {kind: file, path: "<unit file>", check: "python3 plans/core/compartments/check_all.py --config <video config> --allow-missing <unit ids not yet created>"}, {kind: hq_note, path: "plans/hq/<lead inbox>/<instance_id>-submit.md", check: "test -f plans/hq/<lead inbox>/<instance_id>-submit.md"}]
hadi_verdict: false
git_schema: {submit: {requires: [may_create_paths], refuses: [audio_or_visual_filled]}}  # empty beat containers only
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

# BEAT-CREATE — Create the beat containers for one unit

## 1. Start
Create every beat container for one unit in one job (beats are cheap and must be ordered together). No values are filled here.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the unit's TRANSCRIPT_LOCKED.md (beat map only)
2. unit-NN.json at head
3. COMPARTMENT_HIERARCHY.md beat rules

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Read the beat ids in order from the locked transcript (1 min).
3. Append one container per beat: {id, scene_id: <default void>, state: empty, text:{}, audio:{}, visual:[], choreo:[], meta:{}} (2 min).
4. check_all.py + empty-play (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths` plus `may_create_paths`.
- beat ids and order == beat map
- every beat has exactly one scene_id
- check_all.py exit 0

## 5. Report + git stamp
Subject: `<instance_id> create beats for unit-NN`
Trailers: `Job-Type: BEAT-CREATE@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 10 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
