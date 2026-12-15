---
type_id: JSON-CHECK
title: "Independent JSON check incl empty-play"
group: json
subgroup: review
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: reviewer
ready_when: "depends_on producer JSON-write instance DONE-or-SUBMITTED at submitted_sha; checker is not maker (maker field compared at claim)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["producer JSON write DONE-or-SUBMITTED at submitted_sha","maker identity for non-maker comparison"]
output: "verdict file bound to submitted sha; check_all and empty-play pass per stage"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure, visual]
instance_fill: [objective, source, scope, target_files, target_paths, verdict_file, submitted_sha, unit_file, config_file, unit_id, standards_file, lead_inbox]
compartment: unit
info_flow: "review"
deliverables: [{"kind": "verdict", "path": "<verdict_file>", "check": "jq -e --arg sha <submitted_sha> '.submitted_sha==$sha and (.verdict==\"pass\" or .verdict==\"fail\") and (.stages|type==\"object\") and (.stages.bound|type==\"string\") and (.stages.empty_play|type==\"string\") and (.verdict!=\"pass\" or (.stages.bound==\"pass\" and .stages.empty_play==\"pass\"))' <verdict_file>"}, {"kind": "bound", "path": "<unit_file>", "check": "python3 plans/core/jobs/container_checks.py bound --config <config_file> --target <unit_file> --unit-id <unit_id>"}, {"kind": "empty_play", "path": "<unit_file>", "check": "python3 plans/core/jobs/container_checks.py empty-play <unit_file> --standards <standards_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result"}]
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
# JSON-CHECK — Independent JSON check incl empty-play
## 1. Start
Independent JSON check incl empty-play. Ready when: submitted JSON write. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
 Mint rule: target_files at mint includes every deliverable path + note path, mint refuses otherwise. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser). Readback: `git show FETCH_HEAD:<path> | cmp - <path>` per target file. Note body carries `instance: <instance_id>` and `result: <...>` lines. Pass requires bound AND empty-play, per-stage results recorded in verdict.stages; evidence-free pass is refused by the verdict check. verdict_file and note are in target_files at mint.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. validator target_paths EMPTY-PLAY stages contiguous scene ranges. (~6 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- verdict evidence; empty-play pass each stage.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:JSON-CHECK@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
