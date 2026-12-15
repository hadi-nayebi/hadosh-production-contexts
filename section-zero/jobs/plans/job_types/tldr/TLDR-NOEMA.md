---
type_id: TLDR-NOEMA
title: "TLDR-NOEMA"
group: tldr
subgroup: tldr
version: 1
status: draft-for-review
kind: atomic
children: []
owner: main
default_lane: main
ready_when: "clock wake"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN"
do_not_pick_when: "production paused without Hadi consent to implement plan"
filter_tags: [tldr, main]
side_chats: [main]
inputs: ["clock wake"]
output: "jobs created/refilled or exact blocker; TLDR+audio delivered"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims; pass <=1/5 wrong with evidence"
film_or_system: system
skills_to_load: []
standards_groups: []
instance_fill: [objective, source, scope, target_files, target_paths]
info_flow: "system->TLDR"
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
# TLDR-NOEMA — Noema lead orchestrator wake
## 1. Start
Noema lead orchestrator wake. Ready when clock wake. No quiet wake: minimal prefixed response always.
## 2. Context
Previous TLDRs, owed list with ages, fresh lead inbox, lane queues/backlog/lag dials, assignment/template state.
## 3. Steps
1. Run orch_wake/lane_wake scripts filter/pick/inject; kill-scan readiness. (~2 min)
2. plan vs actual, exceptions, create/refill lane jobs to water marks, answer Ravi newest, allocate lanes seesaw. (~7 min)
3. Report last: prefixed TLDR + newly generated audio spoken for listening, written links/ids. (~1 min)
## 4. Done-check
- Commit touches exactly target_files; jobs created/refilled or exact blocker; TLDR+audio delivered.
## 5. Report + git stamp
Trailers Job-Type:TLDR-NOEMA@v1 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1
## 6. Failure
Kill at 20 min never merge partial; change something reactivate; twice escalate. Blocked exact blocker + alternative work same wake.
