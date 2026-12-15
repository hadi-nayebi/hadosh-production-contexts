---
type_id: REV-CHECK-ALL
title: "Validators to zero"
group: review
subgroup: readiness
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
role: reviewer
default_lane: reviewer
ready_when: "every unit's JSON-CHECK DONE at one head_sha, pinned at claim; video_config present at head_sha (HELD on JSON-CHECK until its check can pass: check_all.py requires --config, it has no --unit flag)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [review, reviews]
side_chats: [reviewer]
inputs: ["every unit's JSON-CHECK DONE at head_sha","video_config","validators JSON-array string, mint rule: exactly [\"compartments\"] until another validator has a re-run command in this check — invented names refuse"]
output: "validator record bound to head_sha: every named validator with exit and findings; zero findings, or findings>0 only with repairs listing minted child instance ids"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "non-maker re-runs check_all.py --config <video_config> at head_sha; pass only if exit and findings count match the record"
film_or_system: system
skills_to_load: []
standards_groups: [structure, visual, audio]
instance_fill: [objective, source, scope, target_files, target_paths, validator_record, head_sha, validators, video_config, lead_inbox]
compartment: video
info_flow: "review"
deliverables: [{"kind": "validators", "path": "<validator_record>", "check": "jq -e --arg sha '<head_sha>' --argjson v '<validators>' '$v==[\"compartments\"] and .head_sha==$sha and (([.results[].name]|sort)==($v|sort)) and (all(.results[]; (.exit|type==\"number\") and (.findings|type==\"number\" and .>=0) and ((.findings==0)==(.exit==0)))) and (.repairs|type==\"array\") and (if ([.results[].findings]|add)>0 then (.repairs|length>0) else true end)' <validator_record> && { python3 plans/core/compartments/check_all.py --config <video_config> --summary 2>/tmp/check_all_summary.json; rc=$?; total=$(python3 -c \"import json,sys; print(json.load(open('/tmp/check_all_summary.json'))['summary']['findings'])\" 2>/dev/null || echo -1); jq -e --argjson total \"$total\" '([.results[].findings]|add)==$total' <validator_record> >/dev/null || exit 1; { test $rc -eq 0 && jq -e '([.results[].findings]|add)==0' <validator_record>; } || { test $rc -eq 1 && jq -e '([.results[].findings]|add)>0 and (.repairs|length>0)' <validator_record>; }; } && { jq -e '([.results[].findings]|add)==0' <validator_record> >/dev/null || for id in $(jq -r '.repairs[]' <validator_record>); do python3 plans/core/jobs/jobs.py children <instance_id> | grep -q \"^$id \" || exit 1; done; }"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result"}]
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
# REV-CHECK-ALL — Validators to zero
## 1. Start
Validators to zero over one video. Ready when: every unit's JSON-CHECK DONE at one head_sha and video_config present at that sha. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. Mint refuses unless target_files contains <validator_record> and plans/hq/<lead_inbox>/<instance_id>-submit.md, and validators is exactly ["compartments"] (known re-run set; other validators added only with their re-run command in deliverable 1).
## 2. Context
Instance front matter; video_config and unit files at head_sha; injected structure/visual/audio standards (S1 S2 S3 core); template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: python3 plans/core/jobs/jobs.py claim <instance_id> --by <your run id> on fresh head; pin head_sha in the claim commit — if the head moves, the run is stale and re-pins or HELD. (~1 min)
2. Run every validator in <validators> at head_sha (compartments: python3 plans/core/compartments/check_all.py --config <video_config>), record exit and findings per validator; findings total must equal check_all --summary findings count exactly on both rc 0 and rc 1; on findings>0 mint repair instances as children of <instance_id> and list their ids in repairs — findings triaged into nothing do not seal. (~7 min)
3. Seal: python3 plans/core/jobs/jobs.py seal <instance_id> --output <validator_record>; write hq note with `instance: <instance_id>` and `result:` keys naming validator outcome; read both files back at the new remote head before reporting. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files, which must contain <validator_record> and the hq note; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable check re-runs check_all.py --config <video_config>: exit 0 seals; exit 1 seals only with findings>0 in the record and every repairs id confirmed by jobs.py children <instance_id>; exit 2/3 never seals.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:REV-CHECK-ALL@v5 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
