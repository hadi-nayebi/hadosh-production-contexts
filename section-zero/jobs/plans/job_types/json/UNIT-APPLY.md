---
type_id: UNIT-APPLY
title: "Apply one unit feedback item"
group: json
subgroup: production
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on UNIT-STAMP80 instance DONE at sha naming itemised feedback entry {item_id,quote,pointer}; pointer is inside target_paths"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["UNIT-STAMP80 DONE at sha with feedback entry {item_id,quote,pointer}"]
output: "feedback item closed; diff only that change; before/after recorded"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure, visual]
instance_fill: [objective, source, scope, target_files, target_paths, unit_file, before_file, standards_file, source_sha, item_id, quote, pointer, pointer_path, close_record, lead_inbox]
compartment: unit
info_flow: "ops"
deliverables: [{"kind": "diff_scope", "path": "<unit_file>", "check": "python3 plans/core/jobs/json_checks.py diff-scope --before <before_file> --after <unit_file> --paths '[\"<pointer>\"]' --require-change"}, {"kind": "item_closed", "path": "<close_record>", "check": "jq -e --arg id <item_id> --arg p <pointer> --arg q <quote> --argjson pp <pointer_path> --slurpfile b <before_file> --slurpfile u <unit_file> '.item_id==$id and .pointer==$p and .quote==$q and .closed==true and .before_value==($b[0]|getpath($pp)) and .after_value==($u[0]|getpath($pp)) and .before_value!=.after_value' <close_record>"}, {"kind": "empty_play", "path": "<unit_file>", "check": "python3 plans/core/jobs/container_checks.py empty-play <unit_file> --standards <standards_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
# UNIT-APPLY — Apply one unit feedback item
## 1. Start
Apply one unit feedback item. Ready when: stamp80 feedback. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
 Mint rule: target_files at mint includes every deliverable path + note path, mint refuses otherwise. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser). Readback: `git show FETCH_HEAD:<path> | cmp - <path>` per target file. Note body carries `instance: <instance_id>` and `result: <...>` lines. before_file and standards_file are instance_fill tokens; before_file is materialised at claim from git show <source_sha>:<unit_file>. quote and pointer_path (jq path array for pointer) are mint tokens copied verbatim from the UNIT-STAMP80 feedback entry. Close record {item_id,pointer,quote,before_value,after_value,closed} is checked against the real before/unit files: before_value must equal getpath(pointer_path) in before_file, after_value the same in unit_file, and they must differ — a self-asserted close record refuses. diff_scope proves no other pointer changed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. Sub-steps: (a) read the feedback entry, confirm quote/pointer match mint tokens (~1 min); (b) snapshot before_file from source_sha, record before_value at pointer_path (~1 min); (c) apply the one change at pointer only, write close_record with after_value (~1 min); (d) run diff_scope + item_closed jq + empty-play verbatim, any non-zero = stop (~1 min). (~4 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- item_closed quote/before/after values verify against real files; diff equals that one pointer change; empty-play passes with standards_file token resolved; note passes asset_checks note gate (result: x refuses).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:UNIT-APPLY@v5 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 10 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
