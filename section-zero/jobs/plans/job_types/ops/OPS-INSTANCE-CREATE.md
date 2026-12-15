---
type_id: OPS-INSTANCE-CREATE
title: "Create instances readiness recompute"
group: ops
subgroup: readiness
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "producer instance DONE at sha (type id + instance id in source), or OPS-PLAN-DAY/OPS-PLAN-HOUR plan sealed for the clock tick, or manual order id manual:<dated Hadi/Ravi message id> in source"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [ops, minting, readiness]
side_chats: [builder, reviewer]
inputs: ["trigger record (producer type+instance+sha, sealed plan file, or manual order id)", "catalog at sha (ASSIGNMENT + type files)", "lifecycle state via jobs.py list"]
output: "minted set with dedupe key type+scope+source sha, no duplicates, held_on exact for blocked"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "reviewer samples 5 minted instances, re-evaluates each type ready_when against source at sha, and checks dedupe_key/held_on/target_files; pass only if <=1/5 wrong"
film_or_system: system
skills_to_load: []
standards_groups: [structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, minted_record, trigger_ref, lead_inbox]
compartment: none
info_flow: "ops"
deliverables: [{"kind": "minted", "path": "<minted_record>", "check": "jq -e '. as $root | (.trigger_ref==\"<trigger_ref>\") and (.scanned|type==\"number\" and .>=0 and .==floor) and (.newly_ready|type==\"number\" and .>=0 and .==floor) and ((.minted|length)==.newly_ready) and (.target_files|type==\"array\" and length>0) and (.minted|all(.[];(.dedupe_key|test(\"^[A-Z0-9-]+[+][^+]+[+][0-9a-f]{7,64}$\")) and (.instance_file as $f|$root.target_files|index($f)) and (.target_files|length>0) and (if .blocked then (.held_on|length>0) else (.held_on==\"\" or .held_on==null) end))) and (([.minted[].dedupe_key]|length)==([.minted[].dedupe_key]|unique|length)) and (.invalidated|type==\"array\" and all(.[];(.instance_id|length>0) and (.old_sha|test(\"^[0-9a-f]{7,64}$\")) and (.new_sha|test(\"^[0-9a-f]{7,64}$\")) and (.state_after==\"INVALIDATED\")))' <minted_record>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --contains result && grep -Eq '^result: ([^ ]+ ){4,}[^ ]+' plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -Eq '^minted: [0-9]+$' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# OPS-INSTANCE-CREATE — Create instances readiness recompute
## 1. Start
Create instances readiness recompute. Ready when: producer instance DONE at sha (type id + instance id in source), or OPS-PLAN-DAY/OPS-PLAN-HOUR plan sealed for the clock tick, or manual order id manual:<dated Hadi/Ravi message id> in source. Consumers: every catalog type (minted instances); producer edge named in trigger_ref. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; catalog at sha (ASSIGNMENT, TEMPLATE, type files); lifecycle state; trigger record. No transcript/PDF/ARC.
## 3. Steps
1. Claim via python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker> (first commit wins; second minter stops). target_files must list <minted_record>, every minted instance_file, and the hq note. (~1 min)
2. Scan set = all PENDING/HELD instances plus types whose ready_when the trigger satisfies; run python3 plans/core/jobs/jobs.py readiness (prints one row per scanned instance with ready/blocked + held_on; newly_ready = count of ready rows with no existing dedupe_key, scanned = row count); mint each newly-ready type+scope+source-sha exactly once (dedupe_key = type+scope+source sha) via jobs.py mint --fill, filling target_files/target_paths and scope compartment matching the minted type; blocked instances get held_on naming the exact missing input. Record scanned/newly_ready/minted[] in <minted_record>. (~4 min)
3. Invalidation: run python3 plans/core/jobs/jobs.py invalidate for every transitive dependent of a changed source sha (mode exists, verified in jobs.py mode list); record each in invalidated[] {instance_id, old_sha, new_sha, state_after: INVALIDATED} and mint remakes via step 2. (~2 min)
4. Seal; read back <minted_record> and each minted instance_file at remote head; hq note naming instance_id and result. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- minted count == newly_ready (empty only if newly_ready==0 and scanned recorded); dedupe_key non-null unique; held_on non-empty exactly when blocked; every minted instance_file + hq note in target_files. invalidated[] entries carry old/new sha and state_after INVALIDATED.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:OPS-INSTANCE-CREATE@v4 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
