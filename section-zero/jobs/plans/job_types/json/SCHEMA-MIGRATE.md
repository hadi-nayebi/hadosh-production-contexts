---
type_id: SCHEMA-MIGRATE
title: "Migrate one unit schema"
group: json
subgroup: production
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on SCHEMA-CHANGE instance DONE at sha with migration_plan naming this instance"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["SCHEMA-CHANGE DONE at sha with migration_plan"]
output: "diff report with before/after shas, values survive or named drops, rollback restores before sha"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure, visual]
instance_fill: [objective, source, scope, target_files, target_paths, unit_file, diff_report, before_file, after_file, before_sha, after_sha, lead_inbox]
compartment: unit
info_flow: "ops"
deliverables: [{"kind": "diff_report", "path": "<diff_report>", "check": "git cat-file -e <before_sha>^{commit} && git cat-file -e <after_sha>^{commit} && d=$(mktemp -d) && git show <after_sha>:<unit_file> > $d/after && cmp $d/after <after_file> && jq -e --arg b <before_sha> --arg a <after_sha> '.before_sha==$b and .after_sha==$a and (.drops|type==\"array\" and all(.[];type==\"array\")) and (.additions|type==\"array\" and all(.[];type==\"array\")) and (.survived|type==\"array\" and all(.[];type==\"array\"))' <diff_report>"}, {"kind": "value_survival", "path": "<after_file>", "check": "jq -e -n --slurpfile b <before_file> --slurpfile a <after_file> --slurpfile r <diff_report> '($r[0].drops) as $drops | ($r[0].additions // []) as $adds | all($drops[]; type==\"array\" and all(.[]; type==\"string\" or type==\"number\")) and all($adds[]; type==\"array\") and (([$b[0]|paths] - [$a[0]|paths] - $drops)|length==0) and (([$a[0]|paths] - [$b[0]|paths] - $adds)|length==0) and all([$b[0]|paths(scalars)][] | select(. as $p | ($drops|map(.==$p)|any|not)); . as $p | ($b[0]|getpath($p)) == ($a[0]|getpath($p)))'"}, {"kind": "rollback", "path": "<before_file>", "check": "bash -c \"d=\\$(mktemp -d); git show <before_sha>:<unit_file> > \\$d/restored && cmp \\$d/restored <before_file>\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
# SCHEMA-MIGRATE — Migrate one unit schema
## 1. Start
Migrate one unit schema. Ready when: schema change. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
 Mint rule: target_files at mint includes every deliverable path + note path, mint refuses otherwise. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser). Readback: `git show FETCH_HEAD:<path> | cmp - <path>` per target file. Note body carries `instance: <instance_id>` and `result: <...>` lines. diff_report schema {before_sha,after_sha,drops:[[path...]],additions:[[path...]],survived:[[path...]]} — drops/additions/survived are arrays of jq path arrays, never bare strings. Value survival: every before path (scalar and non-scalar, incl. empty object/array) exists after with the SAME value (getpath equality) or is named in drops; every added after path is named in additions; a changed value at a surviving path refuses. diff_report shas must be real commits (git cat-file). Rollback proof: git show <before_sha>:<unit_file> restored into a scratch dir cmps byte-identical to before_file; unit_file is an instance_fill token. Compartment video->unit; estimate 10/bucket 10/kill 20 (was 15/20/40).
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. Sub-steps: (a) copy unit_file to before_file, record before_sha (git rev-parse HEAD) (~1 min); (b) dry-run migration on a scratch copy, write diff_report drops/additions/survived path arrays (~2 min); (c) receiver proof: run value_survival jq verbatim on scratch, non-zero = stop (~1 min); (d) apply migration to unit_file, record after_sha after commit (~2 min); (e) rollback proof: restore before_sha blob into scratch, cmp before_file (~1 min); (f) JSON-CHECK on migrated unit (~1 min). (~8 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- diff_report shas are real commits; value_survival compares values, not only paths; added paths only via additions; rollback scratch-restore cmp passes; note passes asset_checks note gate (result: x refuses).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:SCHEMA-MIGRATE@v4 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
