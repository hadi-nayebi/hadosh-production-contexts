---
type_id: UNIT-SYNC-PDF
title: "Sync unit JSON vs PDF diff"
group: json
subgroup: production
version: 3
status: draft-for-review
kind: composite
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-FINAL100 instance DONE at new_pdf_sha and SCHEMA-CHANGE/SCHEMA-MIGRATE instances DONE at shas; old PDF sha recorded"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["PDF-FINAL100 DONE at new_pdf_sha","SCHEMA-CHANGE and SCHEMA-MIGRATE DONE at shas","old PDF at old_pdf_sha"]
output: "unit fields match approved PDF panels; diff list set equals panel list"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure, visual]
instance_fill: [objective, source, scope, target_files, target_paths, unit_file, panel_ids_file, old_pdf_sha, new_pdf_sha, diff_record, lead_inbox]
compartment: unit
info_flow: "assets+PDF->JSON"
deliverables: [{"kind": "panel_order", "path": "<unit_file>", "check": "python3 plans/core/jobs/json_checks.py ids <unit_file> /unit/scenes --equal <panel_ids_file>"}, {"kind": "diff_record", "path": "<diff_record>", "check": "jq -e --arg o <old_pdf_sha> --arg n <new_pdf_sha> '.old_sha==$o and .new_sha==$n and (.changed_panels|type==\"array\") and (.minted|type==\"array\")' <diff_record>"}, {"kind": "children_done", "path": "<unit_file>", "check": "python3 plans/core/jobs/jobs.py children <instance_id> --all-done --expect-types <child_types>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result"}]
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
# UNIT-SYNC-PDF — Sync unit JSON vs PDF diff
## 1. Start
Sync unit JSON vs PDF diff. Ready when: PDF change. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
 Mint rule: target_files at mint includes every deliverable path + note path, mint refuses otherwise. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser). Readback: `git show FETCH_HEAD:<path> | cmp - <path>` per target file. Note body carries `instance: <instance_id>` and `result: <...>` lines. Diff record pdf_sync_<new_sha>.json {old_sha,new_sha,changed_panels[],minted[]} is HELD on panel-diff checker (plan job) if pdf_checks lacks it — verified at authoring: pdf_checks modes are segments/changes/assembled/apply-diff, no panel-diff, so the record check above is shape-only and the type stays HELD until the checker lands. Children are declared at mint; scene->panel mapping is ordered via panel_ids_file, never a sorted set. UNIT-STAMP80 dependency dropped.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. diff PDF vs unit open only differing jobs composite own integration. (~6 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- diff list complete; only differing instances minted.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:UNIT-SYNC-PDF@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
