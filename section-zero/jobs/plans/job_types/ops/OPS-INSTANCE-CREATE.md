---
type_id: OPS-INSTANCE-CREATE
title: "OPS-INSTANCE-CREATE"
group: ops
subgroup: readiness
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: Learning
ready_when: "input landed/manual/clock"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [ops, learning, transcript-or-pdf-ready]
side_chats: [Learning, Reviews]
inputs: ["input landed/manual/clock"]
output: "no duplicates; target_files filled; held_on exact"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: system
skills_to_load: []
standards_groups: []
instance_fill: [objective, source, scope, target_files, target_paths]
info_flow: "system->ops"
git_schema:
  claim: {commits: [job_file], trailers: [Job-Type, Category]}
  blocked: {commits: [job_file, inbox_file], requires: [held_on, blocker_owner]}
  submit: {commits: [job_file, target_files, inbox_file], refuses: [extra_files, missing_targets, illegal_status_jump], timing: submit_minus_claim_minus_held}
  review: {commits: [job_file, inbox_file], reviewer: non_maker}
  guards: [target_without_job_scoped_to_live_instances, inbox_seal_allowlisted, minutes_from_queue_receipt_time, warn_only_planning_until_clean_round]
  conditional: {if_depends_on: depends_on_instances_done, if_hq_required: inbox_file_in_submit}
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
# OPS-INSTANCE-CREATE — Create instances readiness recompute
## 1. Start
Create instances readiness recompute. Ready when: input landed/manual/clock. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. mint/unlock newly pickable instances exactly once fill target fields. (~6 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- no duplicates; target_files filled; held_on exact.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:OPS-INSTANCE-CREATE@v1 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
