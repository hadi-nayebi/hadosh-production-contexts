---
type_id: UNIT-AUDIO-POLISH
title: "Polish pauses vs visuals 80-99"
group: json
subgroup: readiness
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on UNIT-STAMP80 instance DONE at sha"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["UNIT-STAMP80 DONE at sha"]
output: "pause-only diff; listen proof recorded; no word or clip changed"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure, audio]
instance_fill: [objective, source, scope, target_files, target_paths, unit_file, before_file, lead_inbox]
compartment: unit
info_flow: "assets+PDF->JSON"
deliverables: [{"kind": "pause_only", "path": "<unit_file>", "check": "python3 plans/core/jobs/json_checks.py diff-scope <before_file> <unit_file> pauses"}, {"kind": "listen_proof", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q 'listened:' plans/hq/<lead_inbox>/<instance_id>-submit.md"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# UNIT-AUDIO-POLISH — Polish pauses vs visuals 80-99
## 1. Start
Polish pauses vs visuals 80-99. Ready when: unit80 visuals present. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. tune pauses/pacing against picture onsets data. (~7 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- pause changes listed; listen+watch proof.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:UNIT-AUDIO-POLISH@v2 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
