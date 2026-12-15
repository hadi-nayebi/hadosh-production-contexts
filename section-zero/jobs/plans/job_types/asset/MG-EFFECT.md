---
type_id: MG-EFFECT
title: "Effect preset pulse/halo/glow/mask"
group: asset
subgroup: tldr
version: 1
status: draft-for-review
kind: atomic
children: []
owner: main
default_lane: builder
ready_when: "ASSET-PLAN"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN"
do_not_pick_when: "production paused without Hadi consent to implement plan"
filter_tags: [asset, main]
side_chats: [builder]
inputs: ["ASSET-PLAN"]
output: "blend declared mask feather measured"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims; pass <=1/5 wrong with evidence"
film_or_system: system
skills_to_load: []
standards_groups: [visual]
instance_fill: [objective, source, scope, target_files, target_paths]
compartment: scene
info_flow: "PDF->assets"
deliverables: [{"kind": "file", "path": "<target>", "check": "python3 plans/core/jobs/jobs.py check <instance_id> --changed <target> --before-dir $BEFORE_DIR --after-dir $AFTER_DIR"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -f plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# MG-EFFECT — Effect preset pulse/halo/glow/mask
## 1. Start
Effect preset pulse/halo/glow/mask. Ready when ASSET-PLAN. No quiet wake: minimal prefixed response always.
## 2. Context
Previous TLDRs, owed list with ages, fresh lead inbox, lane queues/backlog/lag dials, assignment/template state.
## 3. Steps
1. Run orch_wake/lane_wake scripts filter/pick/inject; kill-scan readiness. (~2 min)
2. preset blend/mask feather variant pack invariant checks. (~3 min)
3. Report last: prefixed TLDR + newly generated audio spoken for listening, written links/ids. (~1 min)
## 4. Done-check
- Commit touches exactly target_files; blend declared mask feather measured.
## 5. Report + git stamp
Trailers Job-Type:MG-EFFECT@v1 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1
## 6. Failure
Kill at 20 min never merge partial; change something reactivate; twice escalate. Blocked exact blocker + alternative work same wake.
