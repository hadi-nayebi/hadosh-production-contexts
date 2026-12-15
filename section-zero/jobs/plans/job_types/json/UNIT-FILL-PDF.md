---
type_id: UNIT-FILL-PDF
title: "Fill unit visual from PDF"
group: json
subgroup: readiness
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-FINAL100 instance DONE at source sha; unit file and approved PDF panels present at sha"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["PDF-FINAL100 instance DONE at sha", "approved PDF panel map at sha", "unit JSON at sha"]
output: "every scene/visual field either matches its mapped PDF panel or is a named placeholder citing that panel; no field outside target_paths changed"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure, visual]
instance_fill: [objective, source, scope, target_files, target_paths, unit_file, panel_map, scene_count]
compartment: unit
info_flow: "assets+PDF->JSON"
deliverables: [{"kind": "panel_fields", "path": "<unit_file>", "check": "jq -e --slurpfile map <panel_map> '[.scenes[] | .id as $id | select(($map[0][$id].setting // null) != null and .setting != $map[0][$id].setting)] | length==0' <unit_file>"}, {"kind": "placeholders_named", "path": "<unit_file>", "check": "jq -e '[.scenes[] | select(.state==\"placeholder\") | select((.placeholder_for // \"\") == \"\")] | length==0' <unit_file>"}, {"kind": "hq_note", "path": "plans/hq/inbox_noema/<instance_id>-submit.md", "check": "test -s plans/hq/inbox_noema/<instance_id>-submit.md && grep -q '[^[:space:]]' plans/hq/inbox_noema/<instance_id>-submit.md"}]
git_schema: {}
written_by: Noema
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
writer: Noema
reviewer_writer: Ravi
---
# UNIT-FILL-PDF — Fill unit visual from PDF
## 1. Start
Fill unit visual fields from the approved PDF. Ready only when the depends_on PDF-FINAL100 instance is DONE at the source sha and the panel map is present at sha; otherwise HELD naming that instance, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. For each scene in panel_map order: set setting/background state from its mapped panel; where the panel names no asset yet, set state placeholder with placeholder_for citing the panel id. Sized per scene: if scene_count makes this exceed the bucket, stop and split by scene range instead of rushing. (~7 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Every deliverable check passes; planted field contradicting its panel, unnamed placeholder and empty note each refuse.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:UNIT-FILL-PDF@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
