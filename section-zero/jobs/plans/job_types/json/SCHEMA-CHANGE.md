---
type_id: SCHEMA-CHANGE
title: "Schema change after Hadi yes"
group: json
subgroup: readiness
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on SCHEMA-DIAGNOSE instance DONE at sha with Hadi approval ref, instance count and cost"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["SCHEMA-DIAGNOSE DONE at sha","Hadi approval ref"]
output: "new schema accepts new shape and refuses planted old shape; migration instances counted; Hadi ref recorded"
estimated_minutes: 20
size_bucket: 20
kill_at_minutes: 40
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure, visual]
instance_fill: [objective, source, scope, target_files, target_paths, schema_file, new_shape_file, old_shape_file, hadi_ref, lead_inbox]
compartment: video
info_flow: "assets+PDF->JSON"
deliverables: [{"kind": "schema_accepts", "path": "<schema_file>", "check": "python3 plans/core/jobs/json_checks.py validate <new_shape_file> --schema <schema_file>"}, {"kind": "schema_refuses_old", "path": "<schema_file>", "check": "bash -c \"! python3 plans/core/jobs/json_checks.py validate <old_shape_file> --schema <schema_file>\""}, {"kind": "hadi_ref", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q <hadi_ref> plans/hq/<lead_inbox>/<instance_id>-submit.md"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# SCHEMA-CHANGE — Schema change after Hadi yes
## 1. Start
Schema change after Hadi yes. Ready when: diagnose+Hadi yes instance count cost. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. change schema version bump migration plan. (~18 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- schema valid; migration instances counted.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:SCHEMA-CHANGE@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 40 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
