---
type_id: UNIT-AUDIO-PASS
title: "Own one unit's audio line to an audio-only unit"
group: json
subgroup: audio-line
version: 2
status: draft-for-review
kind: composite
children: ["BEAT-TEXT-FILL", "BEAT-AUDIO-LINK", "UNIT-AUDIO-FEEL", "JSON-CHECK"]
owner: main
default_lane: builder
side_chats: ["builder"]  # role; each lead's lanes.yaml maps roles to its own side chats
filter_tags: ["json", "audio-line", "unit", "composite", "transcript-ready"]
ready_when: "unit beats created and transcript locked"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "children still open"
inputs: ["unit file with beat containers"]
output: "a playable audio-only unit (text, takes, onsets, pauses) staged"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/jobs/jobs.py children <instance_id> --all-done and python3 plans/core/compartments/check_all.py --config <video_config> both exit 0, then a non-maker plays the unit end to end and records yes/no"
film_or_system: film
skills_to_load: []
standards_groups: ["audio", "structure"]
instance_fill: ["scope.unit", "target_files=[unit-NN.json]", "target_paths=[/unit/audio_line_status]  # parent writes only its own status; beat paths belong to the children", "depends_on_instances=<all children>", "resolve={video config, unit file, video json, lead inbox, beat map list, and every index token}"]
info_flow: "assets->JSON"
compartment: unit
deliverables: [{kind: json_path, path: "<unit_file>#/unit/audio_line_status", check: "python3 plans/core/jobs/jobs.py children <instance_id> --all-done"}, {kind: file, path: "<unit_file>", check: "python3 plans/core/compartments/check_all.py --config <video_config>"}, {kind: hq_note, path: "plans/hq/<lead_inbox>/<instance_id>-submit.md", check: "test -f plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
hadi_verdict: false
git_schema: {submit: {after: every_child_DONE, refuses: [child_paths_written]}}  # composite: writes only its own /audio_line_status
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

# UNIT-AUDIO-PASS — Own one unit's audio line to an audio-only unit

## 1. Start
Parent for one unit's audio line. Creates the children at transcript lock and closes when all are DONE. Own work is only the wrap-up.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. children's instance files and their review verdicts
2. unit-NN.json at head

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Confirm every child is DONE with a review yes (2 min).
3. Stage the unit via stage_writer and confirm the staging head plays it (3 min).
4. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- all children DONE
- staging head contains the unit sha
- player loads the unit

## 5. Report + git stamp
Subject: `<instance_id> audio line done unit-NN`
Trailers: `Job-Type: UNIT-AUDIO-PASS@v2` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
