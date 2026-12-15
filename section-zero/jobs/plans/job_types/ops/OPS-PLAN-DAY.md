---
type_id: OPS-PLAN-DAY
title: "Plan day blocks"
group: ops
subgroup: readiness
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "catalog clean round reached and measured rates available"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [ops, learning, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["catalog census","measured rates"]
output: "day plan with blocks, workforce and rates computed from catalog; Hadi consent required before implement"
estimated_minutes: 15
size_bucket: 20
kill_at_minutes: 40
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: system
skills_to_load: []
standards_groups: []
instance_fill: [objective, source, scope, target_files, target_paths, plan_file, lead_inbox]
compartment: none
info_flow: "ops"
deliverables: [{"kind": "plan", "path": "<plan_file>", "check": "grep -q '[^[:space:]]' <plan_file> && grep -qi 'workforce' <plan_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# OPS-PLAN-DAY — Plan day blocks
## 1. Start
Plan day blocks. Ready when: clock day start. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. day plan lanes water marks plan vs actual previous. (~13 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- plan published; blocks owners named.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:OPS-PLAN-DAY@v2 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 40 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
