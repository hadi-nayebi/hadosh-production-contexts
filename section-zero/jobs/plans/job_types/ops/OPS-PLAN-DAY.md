---
type_id: OPS-PLAN-DAY
title: "Propose one day plan inside approved multi-day plan"
group: ops
subgroup: planning
version: 5
status: draft-for-review
kind: atomic
children: []
owner: main
role: lead
default_lane: lead
ready_when: "daily lead day start, previous day DONE, TIME_LEDGER at sha, catalog at sha, approved multi-day plan hadi_ref present (else HELD; lane restart before Hadi yes refused); HELD on catalog type_id checker mode (plan-day catalog check) until built — NOT-A-TYPE refusal is reviewer-sampled until then"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [ops, lead, planning]
side_chats: [lead]
inputs: ["catalog census","measured rates"]
output: "day plan JSON with blocks, owners, roles and rates computed from catalog; seal PROPOSED until hadi_ref present"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "reviewer recomputes capacity sum and watermarks from TIME_LEDGER at catalog_sha and checks every block type_id exists in catalog at that sha; pass only if all match"
film_or_system: system
skills_to_load: []
standards_groups: [structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, catalog_sha, capacity_minutes, day, hadi_ref, lead_inbox, instance_max_min, approval_record, time_ledger]
compartment: none
info_flow: "ops"
deliverables: [{"kind": "day_plan", "path": "plans/hq/plan/<instance_id>-day.json", "check": "jq -e '(.catalog_sha==\"<catalog_sha>\") and (.day==\"<day>\") and (.day|test(\"^[0-9]{4}-[0-9]{2}-[0-9]{2}$\")) and (.hadi_ref==\"<hadi_ref>\") and (.hadi_ref|test(\"^(hadi|msg|plan)-[0-9]{4}-[0-9]{2}-[0-9]{2}-[A-Za-z0-9-]+$\")) and (.blocks|length>0) and ([.blocks[].estimate_minutes]|add<=<capacity_minutes>) and (.blocks|all(.[];(.estimate_minutes|type==\"number\" and .>0 and .==floor and .<=<instance_max_min>) and (.owner|type==\"string\" and length>0) and (.role|IN(\"lead\",\"builder\",\"reviewer\",\"condenser\")) and (.type_id|type==\"string\" and length>0) and (.start|test(\"^[0-9]{2}:[0-9]{2}$\")) and (.end|test(\"^[0-9]{2}:[0-9]{2}$\")) and (.start<.end) and (.unit_order|type==\"number\"))) and ([.blocks[].unit_order]==([.blocks[].unit_order]|sort)) and (.watermarks|type==\"object\" and length>0 and all(.[];type==\"number\"))' plans/hq/plan/<instance_id>-day.json && grep -qF '<hadi_ref>' <approval_record> && test -s <time_ledger>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --contains result && grep -Eq '^result: ([^ ]+ ){4,}[^ ]+' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
hadi_verdict: true
maker_run: ""
held_since: ""
held_minutes: 0
---
# OPS-PLAN-DAY — Propose one day plan inside approved multi-day plan
## 1. Start
Propose one day plan inside approved multi-day plan. Ready when: daily lead day start, previous day DONE, TIME_LEDGER at sha, catalog at sha, approved multi-day plan hadi_ref present (else HELD; lane restart before Hadi yes refused). Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. hadi_verdict true; consumers OPS-PLAN-HOUR/TLDR-MAIN/OPS-DISPATCH/OPS-INSTANCE-CREATE.
## 2. Context
Instance front matter; producer outputs at sha named in ready_when; standards groups [structure] injected whole; template/lifecycle.
## 3. Steps
1. One plan per day: python3 plans/core/jobs/instance_checks.py one-open <instance_id> --key objective (verified mode; objective carries the day) must exit 0; claim via python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>; target_files = [plans/hq/plan/<instance_id>-day.json, plans/hq/<lead_inbox>/<instance_id>-submit.md]. (~1 min)
2. HELD: no plan-vs-actual script exists locally — name/build it before this step can claim scripted actuals. Interim: compute watermarks per role from <time_ledger> at sha by hand-checked jq and record the per-role sums in the day JSON watermarks (reviewer recomputes the same sums as a deliverable until plan-vs-actual script exists), blocks in story order with catalog type ids, estimates within capacity; write hadi_ref in hadi-YYYY-MM-DD-<id> form, present verbatim in <approval_record> (invented refs refuse) into the day JSON; seal stays PROPOSED while hadi_ref empty. (~8 min)
3. Run deliverable checks; seal PROPOSED (trailer Lifecycle:PROPOSED, not SUBMITTED, until hadi_ref non-empty); read back plans/hq/plan/<instance_id>-day.json at remote head; write hq note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only).
- Blocks non-empty, total estimate <= capacity, owner non-empty, role in enum, ISO day and HH:MM start<end, watermarks per-role object, hadi_ref non-empty before seal leaves PROPOSED. HELD: type_id-in-catalog + story order unchecked until catalog checker exists; keyed planning standards (instance_max_min, kill_factor, unit_pdf_to_final_min) absent from standards — capacity is an unbacked fill, missing standard = STOP at mint.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:OPS-PLAN-DAY@v5 Lifecycle:PROPOSED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence and which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED. Review reject makes -R for a different worker.
