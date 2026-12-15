---
type_id: REV-CHECK-ALL
title: "Validators to zero"
group: review
subgroup: readiness
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
role: reviewer
default_lane: builder
ready_when: "depends_on JSON-CHECK instance DONE at named head sha"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [review, reviews, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["JSON-CHECK DONE at head sha"]
output: "validator record every named validator run, failures listed or zero, bound to head sha"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: system
skills_to_load: []
standards_groups: [visual, audio]
instance_fill: [objective, source, scope, target_files, target_paths, validator_record, head_sha, validators, lead_inbox]
compartment: none
info_flow: "review"
deliverables: [{"kind": "validators", "path": "<validator_record>", "check": "jq -e --arg sha <head_sha> --argjson v <validators> '.head_sha==$sha and ([.results[].name]|sort)==($v|sort)' <validator_record>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# REV-CHECK-ALL — Validators to zero
## 1. Start
Validators to zero. Ready when: checkpoint. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. run all validators triage failures mint repair. (~7 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- validator outputs zero or failures listed.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:REV-CHECK-ALL@v2 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
