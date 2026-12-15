---
type_id: UNIT-AUDIO-POLISH
title: "Polish pauses vs visuals 80-99"
group: json
subgroup: production
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on UNIT-STAMP80, BEAT-CHOREO-ADD and BEAT-VISUAL-ADD instances DONE at shas"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["UNIT-STAMP80 DONE at sha","BEAT-CHOREO-ADD and BEAT-VISUAL-ADD DONE at shas"]
output: "pause-only diff; listen proof recorded; no word or clip changed"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure, audio]
instance_fill: [objective, source, scope, target_files, target_paths, unit_file, before_file, pause_record, lead_inbox]
compartment: unit
info_flow: "assets+PDF->JSON"
deliverables: [{"kind": "pause_only", "path": "<unit_file>", "check": "python3 plans/core/jobs/json_checks.py diff-scope --before <before_file> --after <unit_file> --paths '[\"/unit/beats\"]' --require-change"}, {"kind": "pause_record", "path": "<pause_record>", "check": "jq -e 'type==\"array\" and length>0 and all(.[]; has(\"beat\") and has(\"before\") and has(\"after\") and has(\"picture_event\") and has(\"gap_s\"))' <pause_record>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result"}]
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
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
 Mint rule: target_files at mint includes every deliverable path + note path, mint refuses otherwise. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser). Readback: `git show FETCH_HEAD:<path> | cmp - <path>` per target file. Note body carries `instance: <instance_id>` and `result: <...>` lines. Pause fields are /unit/beats/*/audio/lead_s and tail_s (SCHEMA-CHANGE pause_after_s alias must align before mint). HELD on pause_min_s/pause_max_s audio standards and on gap-recompute checker (plan jobs): pause_record {beat,before,after,picture_event,gap_s} shape check above is not recomputation, and listened: grep is deleted. Anchor re-check against BEAT-CHOREO-ADD/BEAT-VISUAL-ADD outputs is a review step until the gap checker lands.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. tune pauses/pacing against picture onsets data. (~7 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- pause changes listed; listen+watch proof.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:UNIT-AUDIO-POLISH@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
