---
type_id: OPS-PLAN-DAY
title: "Propose one day plan inside approved multi-day plan"
group: ops
subgroup: planning
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
owner: main
role: lead
default_lane: lead
ready_when: "daily lead day start, previous day DONE, TIME_LEDGER at sha, catalog at sha, approved multi-day plan hadi_ref present (else HELD; lane restart before Hadi yes refused)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [lead, reviewer]
side_chats: [lead]
inputs: ["catalog census","measured rates"]
output: "day plan with blocks, workforce and rates computed from catalog; Hadi consent required before implement"
estimated_minutes: 15
size_bucket: 20
kill_at_minutes: 40
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: system
skills_to_load: []
standards_groups: [structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, day_file, catalog_sha, capacity_minutes, lead_inbox]
compartment: none
info_flow: "ops"
deliverables: [{"kind": "day_plan", "path": "<day_file>", "check": "jq -e '(.catalog_sha==\"<catalog_sha>\") and (.blocks|length>0) and ([.blocks[].estimate_minutes]|add<=<capacity_minutes>) and (.blocks|all(.[];(.owner!=null) and (.type_id!=null) and (.start<.end))) and (.watermarks!=null)' <day_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q <instance_id> plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
deliverables: [{"kind": "day_plan", "path": "<day_file>", "check": "jq -e '(.catalog_sha==\"<catalog_sha>\") and (.blocks|length>0) and ([.blocks[].estimate_minutes]|add<=<capacity_minutes>) and (.blocks|all(.[];(.owner!=null) and (.type_id!=null) and (.start<.end))) and (.watermarks!=null)' <day_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work; resolve placeholders, target_files includes hq note. (~1 min)
2. Script plan-vs-actual from TIME_LEDGER, watermarks per role, blocks in story order with type ids in catalog, estimates within capacity; seal PROPOSED until Hadi yes by message id or inside approved plan. (~8 min)
3. Run checks, seal, readback, note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only).
- Blocks non-empty, total estimate <= capacity, owners/types/start<end present; word-only plan refused (r-782 grep workforce defect removed).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:OPS-PLAN-DAY@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence and which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED. Review reject makes -R for a different worker.
