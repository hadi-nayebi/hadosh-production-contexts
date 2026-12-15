---
type_id: ASSET-REGISTER
title: "ASSET-REGISTER"
group: asset
subgroup: readiness
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: Execute
ready_when: "asset produced"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [asset, execute, transcript-or-pdf-ready]
side_chats: [Execute, Reviews]
inputs: ["asset produced"]
output: "manifest complete; sha verified receiver-side"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual]
instance_fill: [objective, source, scope, target_files, target_paths]
info_flow: "PDF->assets"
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
# ASSET-REGISTER — Register asset manifest/provenance
## 1. Start
Register asset manifest/provenance. Ready when: asset produced. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. manifest fields anchor/scale/alpha/colour/variant/fallback/hash; library id. (~3 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- manifest complete; sha verified receiver-side.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:ASSET-REGISTER@v1 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 10 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
