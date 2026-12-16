---
type_id: SCHEMA-CHANGE
title: "Schema change after Hadi yes"
group: json
subgroup: production
version: 9
ab_role: none
ab_existing: replace
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on SCHEMA-DIAGNOSE instance DONE at sha with Hadi approval ref, instance count and cost"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["SCHEMA-DIAGNOSE DONE at sha","Hadi approval ref"]
output: "new schema accepts new shape and refuses planted old shape; migration instances counted; Hadi ref recorded"
estimated_minutes: 17
size_bucket: 20
kill_at_minutes: 40
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: system
skills_to_load: []
standards_groups: [structure]
instance_fill: [objective, source, scope, target_files, target_paths, schema_file, new_shape_file, old_shape_file, new_schema_id, migration_plan, hadi_ref, lead_inbox]
compartment: video
info_flow: "ops"
deliverables: [{"kind": "schema_version", "path": "<schema_file>", "check": "python3 plans/core/jobs/json_checks.py eq <new_shape_file> /schema <new_schema_id> && python3 plans/core/jobs/json_checks.py validate <schema_file> <new_shape_file> --schema-id <new_schema_id> && python3 plans/core/jobs/json_checks.py validate <schema_file> <old_shape_file> --schema-id <new_schema_id> --expect-refuse && jq -e --arg id <new_schema_id> '.schema!=$id' <old_shape_file>"}, {"kind": "migration_plan", "path": "<migration_plan>", "check": "jq -e '((.instances|type)==\"array\" and (.instances|length)>0 and (.instances|all(.[];type==\"string\" and test(\"^[A-Z][A-Z0-9-]*-[0-9]+$\")))) and (.count==(.instances|length)) and ((.instances|unique|length)==(.instances|length)) and ((.fixtures|type)==\"array\" and (.fixtures|length)>=2 and (.fixtures|all(.[];type==\"string\" and test(\"\\\\.json$\"))))' <migration_plan> && for f in $(jq -r '.fixtures[]' <migration_plan>); do test -f \"$f\" || exit 1; done && for i in $(jq -r '.instances[]' <migration_plan>); do awk 'NR==1 && $0==\"---\"{f=1;next} f && $0==\"---\"{exit} f' \"plans/job_instances/$i.md\" | grep -qx \"type_id: SCHEMA-MIGRATE\" || exit 1; done"}, {"kind": "hadi_ref", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result,hadi_ref --expect hadi_ref=<hadi_ref> && grep -Eq '^result: ([^[:space:]]+ ){4,}[^[:space:]]+' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# SCHEMA-CHANGE — Schema change after Hadi yes
## 1. Start
Schema change after Hadi yes. Ready when: diagnose+Hadi yes instance count cost. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
 Mint rule: target_files at mint includes every deliverable path + note path, mint refuses otherwise. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser). Readback: `git show FETCH_HEAD:<path> | cmp - <path>` per target file. Note body carries `instance: <instance_id>` and `result: <...>` lines. Structural proof is json_checks validate (built wake1948, plants: new shape exit 0, old shape --expect-refuse exit 0, missing file exit 2 never proves refusal, unpinned schema id exit 2): deliverable 1 binds <schema_file> to <new_schema_id> via --schema-id, validates <new_shape_file> against it, and proves <old_shape_file> refused by structure, not only by id. A/B (Hadi 2026-12-15 21:07, AB_MODEL row): ab_role none, ab_existing replace — the new schema applies to base and every alt alike; an open variant fork does not block the schema replace, but the migration plan must name SCHEMA-MIGRATE instances covering alt entries too, never base only, and alt entries left on the old shape refuse at SCHEMA-MIGRATE. migration_plan {instances,count,fixtures} bound to the SCHEMA-DIAGNOSE delta, consumed by SCHEMA-MIGRATE; version bump is checked in the plan.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. Write new schema to <schema_file> with schema=<new_schema_id> (minted, never maker-invented). (~5 min)
3. Fixtures: <new_shape_file> carries /schema=<new_schema_id> and validates structurally against <schema_file> (validate --schema-id exits 0); <old_shape_file> carries the previous id and is refused by structure (validate --expect-refuse exits 0; a missing or unreadable old fixture exits 2 and proves nothing). (~5 min)
4. Migration plan: instances = real SCHEMA-MIGRATE instance ids whose files exist in plans/job_instances/, count = length with instances distinct (a duplicate id refuses), each named instance front-matter type_id exactly SCHEMA-MIGRATE (a body-quoted type_id line does not count), fixtures = existing .json paths (new+old). Banana ids/paths refuse in deliverable 2. (~5 min)
5. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- schema valid; migration instances counted.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:SCHEMA-CHANGE@v9 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 40 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
