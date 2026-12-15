---
type_id: SCHEMA-MIGRATE
title: "Migrate one unit schema"
group: json
subgroup: production
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on SCHEMA-CHANGE instance DONE at sha with migration_plan naming this instance"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["SCHEMA-CHANGE DONE at sha with migration_plan"]
output: "diff report with before/after shas, values survive or named drops, rollback restores before sha"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure, visual]
instance_fill: [objective, source, scope, target_files, target_paths, diff_report, before_file, after_file, before_sha, after_sha, lead_inbox]
compartment: unit
info_flow: "assets+PDF->JSON"
deliverables: [{"kind": "diff_report", "path": "<diff_report>", "check": "jq -e --arg b <before_sha> --arg a <after_sha> '.before_sha==$b and .after_sha==$a and (.drops|type==\"array\") and (.survived|type==\"array\")' <diff_report>"}, {"kind": "value_survival", "path": "<after_file>", "check": "bash -c \"jq -e -n --slurpfile b <before_file> --slurpfile a <after_file> --slurpfile r <diff_report> '([$b[0]|paths(scalars)] - [$a[0]|paths(scalars)] - [$r[0].drops[]])|length==0'\""}, {"kind": "rollback", "path": "<before_file>", "check": "bash -c \"git show <before_sha>:<unit_file> | cmp - <before_file>\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result"}]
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
# SCHEMA-MIGRATE — Migrate one unit schema
## 1. Start
Migrate one unit schema. Ready when: schema change. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
 Mint rule: target_files at mint includes every deliverable path + note path, mint refuses otherwise. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser). Readback: `git show FETCH_HEAD:<path> | cmp - <path>` per target file. Note body carries `instance: <instance_id>` and `result: <...>` lines. Value survival: every before scalar path exists after or is named in drops (check reads before/after). Rollback proof: restoring before_sha reproduces before_file byte-identical. Compartment video->unit; estimate 10/bucket 10/kill 20 (was 15/20/40).
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. dry-run copy diff receiver proof rollback migrate unit. (~13 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- diff report; rollback path; receiver sha.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:SCHEMA-MIGRATE@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 40 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
