---
type_id: RUNTIME-TRIM
title: "Trim runtime/size budget"
group: delivery
subgroup: readiness
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on LIVE-PROMOTE DONE at sha and measured size over budget_bytes standard; HELD if no budget standard"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [delivery, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["LIVE-PROMOTE DONE at sha","budget_bytes standard"]
output: "trimmed size at or under budget; quality record complete"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual, audio]
instance_fill: [objective, source, scope, target_files, target_paths, runtime_dir, budget_bytes, quality_record, lead_inbox]
compartment: video
info_flow: "JSON->live"
deliverables: [{"kind": "size", "path": "<runtime_dir>", "check": "test $(du -sb <runtime_dir> | cut -f1) -le <budget_bytes>"}, {"kind": "quality", "path": "<quality_record>", "check": "grep -q '[^[:space:]]' <quality_record>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# RUNTIME-TRIM — Trim runtime/size budget
## 1. Start
Trim runtime/size budget. Ready when: pack over budget. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. trim assets preload order size budget recheck quality. (~6 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- size under budget; quality check pass.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:RUNTIME-TRIM@v2 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
