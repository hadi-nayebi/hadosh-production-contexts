---
type_id: UNIT-TRANSITION
title: "Unit transition carry in/out"
group: json
subgroup: production
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-FINAL100 instances for this unit and each existing neighbour DONE at source shas; one writer per boundary (carry_out only, next unit copies carry_in at sha); prev/next nullable by rule from video.json order at mint"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["PDF-FINAL100 instances DONE at shas for unit and neighbours", "neighbour unit JSONs at prev_sha/next_sha (git show <sha>:<file>)"]
output: "carry_in equals previous unit carry_out and carry_out equals next unit carry_in at named shas; one-sided at first/last unit"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure, visual]
instance_fill: [objective, source, scope, target_files, target_paths, unit_file, prev_unit_file, next_unit_file, prev_sha, next_sha, lead_inbox]
compartment: unit
info_flow: "assets+PDF->JSON"
deliverables: [{"kind": "carry_in_matches", "path": "<unit_file>", "check": "jq -e --slurpfile prev <prev_unit_file> '.unit.visual.carry_in == $prev[0].unit.visual.carry_out and (.unit.visual.carry_in.node|type==\"string\" and length>0) and (.unit.visual.carry_in.state|type==\"string\" and length>0)' <unit_file>"}, {"kind": "carry_out_matches", "path": "<unit_file>", "check": "jq -e --slurpfile next <next_unit_file> '.unit.visual.carry_out == $next[0].unit.visual.carry_in and (.unit.visual.carry_out.node|type==\"string\" and length>0) and (.unit.visual.carry_out.state|type==\"string\" and length>0)' <unit_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result"}]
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
# UNIT-TRANSITION — Unit transition carry in/out
## 1. Start
Write this unit's carry_in and carry_out so each matches the neighbour at its named sha. Ready only when PDF-FINAL100 instances for this unit and each existing neighbour are DONE at source shas; first unit is one-sided in, last unit one-sided out, by rule. Missing or sha-mismatch: HELD naming the exact instance.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
 Mint rule: target_files at mint includes every deliverable path + note path, mint refuses otherwise. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser). Readback: `git show FETCH_HEAD:<path> | cmp - <path>` per target file. Note body carries `instance: <instance_id>` and `result: <...>` lines. Carry shape is unit.visual.carry_in/carry_out {node,state}; empty/null refused where a neighbour exists (first unit: no carry_in neighbour; last: no carry_out, by video.json order at mint). prev/next files are read at prev_sha/next_sha via git show and compared to the approved PDF panel state. compartments_core prev-carry (C23) has no CLI mode verified at authoring, so the jq checks above are the proof; do not cite a nonexistent mode.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. Read neighbour carry objects at shas; write carry_in equal to previous carry_out and carry_out equal to next carry_in (colours, camera, grammar); one-sided units write only the existing side and record the boundary. (~4 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Carry deliverable checks pass at named shas; planted mismatched carry and empty note refuse.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:UNIT-TRANSITION@v4 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
