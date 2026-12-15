---
type_id: AB-RETIRE
title: "Retire loser alternate"
group: ab
subgroup: tldr
version: 2
status: draft-for-review
kind: atomic
children: []
owner: main
default_lane: builder
ready_when: "depends_on AB-PICK instance DONE at sha naming loser"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN"
do_not_pick_when: "production paused without Hadi consent to implement plan"
filter_tags: [ab, main]
side_chats: [builder, reviewer]
inputs: ["AB-PICK DONE at sha"]
output: "loser unreachable from pointers; dependents and evidence record complete"
estimated_minutes: 4
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: "sample 5 claims; pass <=1/5 wrong with evidence"
film_or_system: system
skills_to_load: []
standards_groups: []
instance_fill: [objective, source, scope, target_files, target_paths, pointer_file, loser_id, record_file, lead_inbox]
compartment: unit
info_flow: "A/B"
deliverables: [{"kind": "loser_unreachable", "path": "<pointer_file>", "check": "jq -e --arg loser <loser_id> '[..|strings|select(.==$loser)]|length==0' <pointer_file>"}, {"kind": "record", "path": "<record_file>", "check": "jq -e '(.dependents|type==\"array\") and (.evidence|length>0)' <record_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# AB-RETIRE — Retire loser alternate
## 1. Start
Retire loser alternate. Ready when AB-PICK. No quiet wake: minimal prefixed response always.
## 2. Context
Previous TLDRs, owed list with ages, fresh lead inbox, lane queues/backlog/lag dials, assignment/template state.
## 3. Steps
1. Run orch_wake/lane_wake scripts filter/pick/inject; kill-scan readiness. (~2 min)
2. retire loser, invalidate dependents, archive evidence. (~1 min)
3. Report last: prefixed TLDR + newly generated audio spoken for listening, written links/ids. (~1 min)
## 4. Done-check
- Commit touches exactly target_files; loser unreachable dependents listed.
## 5. Report + git stamp
Trailers Job-Type:AB-RETIRE@v2 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1
## 6. Failure
Kill at 10 min never merge partial; change something reactivate; twice escalate. Blocked exact blocker + alternative work same wake.
