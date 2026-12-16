---
type_id: JSON-CHECK
title: "Independent JSON check incl empty-play"
group: json
subgroup: review
version: 7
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
inputs: ["producer JSON write DONE-or-SUBMITTED at submitted_sha","standards_file at submitted_sha is the stripped VIDEO-CREATE timing_standards object {schema, standards} (mint STOPs on the standards draft or the unstripped timing file; empty_play jq shape gate refuses either)","maker identity for non-maker comparison"]
output: "verdict file bound to submitted sha with checker evidence (bound/empty-play exit codes, findings count, output sha256); bound+empty-play run the checker/player AND unit/config/standards blobs extracted AT submitted_sha (git archive), never working-tree bytes"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure, visual]
instance_fill: [objective, source, scope, target_files, target_paths, verdict_file, submitted_sha, unit_file, config_file, unit_id, standards_file, producer_record, worker, lead_inbox]
compartment: unit
info_flow: "review"
deliverables: [{"kind": "verdict", "path": "<verdict_file>", "check": "jq -e --arg sha <submitted_sha> '.submitted_sha==$sha and (.verdict==\"pass\" or .verdict==\"fail\") and (.evidence|type==\"object\") and (.evidence.bound_exit|type==\"number\") and (.evidence.empty_play_exit|type==\"number\") and (.evidence.findings|type==\"number\" and .>=0) and (.evidence.output_sha256|test(\"^[0-9a-f]{64}$\")) and (.verdict!=\"pass\" or (.evidence.bound_exit==0 and .evidence.empty_play_exit==0 and .evidence.findings==0)) and (.verdict!=\"fail\" or (.evidence.bound_exit!=0 or .evidence.empty_play_exit!=0 or .evidence.findings>0))' <verdict_file>"}, {"kind": "bound", "path": "<unit_file>", "check": "bash -c \"rm -rf /tmp/jsoncheck-<instance_id> && mkdir -p /tmp/jsoncheck-<instance_id> && git archive <submitted_sha> | tar -x -C /tmp/jsoncheck-<instance_id> && python3 /tmp/jsoncheck-<instance_id>/plans/core/jobs/container_checks.py bound --config /tmp/jsoncheck-<instance_id>/<config_file> --target /tmp/jsoncheck-<instance_id>/<unit_file> --unit-id <unit_id>\""}, {"kind": "empty_play", "path": "<unit_file>", "check": "bash -c \"rm -rf /tmp/jsoncheck-<instance_id>-empty && mkdir -p /tmp/jsoncheck-<instance_id>-empty && git archive <submitted_sha> | tar -x -C /tmp/jsoncheck-<instance_id>-empty && jq -e 'has(\\\"schema\\\") and has(\\\"standards\\\") and (.standards|type==\\\"object\\\")' /tmp/jsoncheck-<instance_id>-empty/<standards_file> >/dev/null && python3 /tmp/jsoncheck-<instance_id>-empty/plans/core/jobs/container_checks.py empty-play /tmp/jsoncheck-<instance_id>-empty/<unit_file> --standards /tmp/jsoncheck-<instance_id>-empty/<standards_file>\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result,verdict,submitted_sha --expect submitted_sha=<submitted_sha> && grep -Eq '^result: ([^ ]+ ){2,}[^ ]+' plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -Eq '^verdict: (pass|fail)$' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
1. Maker compare first: `test "$(jq -r .maker_run <producer_record>)" != "<worker>"` (equal = stop, maker cannot check own work); then claim `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` non-zero = stop; claimed_by/at commit before work. (~1 min)
2. Extract the submitted tree preserving relative paths (`git archive <submitted_sha> | tar -x -C <scratch>`, so config entries resolve to the extracted unit); run the extracted tree's container_checks.py (checker/player at submitted_sha, never the working tree) for bound on the extracted config/unit, then empty-play on the extracted unit with the extracted standards_file after its {schema, standards} shape gate, in that order, capturing each exit code and combined output; write verdict {submitted_sha, verdict, evidence:{bound_exit, empty_play_exit, findings, output_sha256 of combined checker output}} — pass only if both exits 0 and findings 0. Standards S1 (structure compartment shape, bound) and V1 (visual player-safe, empty-play) are the ids consumed. (~6 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; note carries instance/result(>=3 words)/verdict/submitted_sha lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Fake stages without evidence refuse; pass with non-zero exit/findings refuses; checking a later fixed working-tree file cannot seal submitted_sha (checks read blobs at submitted_sha); note result:x refuses.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:JSON-CHECK@v7 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
