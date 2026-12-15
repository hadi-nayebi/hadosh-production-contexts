---
type_id: AB-FORK
title: "Fork alternate"
group: ab
subgroup: readiness
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on AB-SPEC instance DONE at sha and parent_instance is an AB-BUILD instance naming this variant"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [ab, forward, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["AB-SPEC DONE at sha", "parent AB-BUILD instance", "spec_file at sha"]
output: "fork file differs only at spec pointer; base sha256 unchanged"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure]
instance_fill: [objective, source, scope, target_files, target_paths, base_file, fork_file, base_sha256, pointer, spec_file, variant, parent_instance, lead_inbox]
compartment: unit
info_flow: "A/B"
deliverables: [{"kind": "base_unchanged", "path": "<base_file>", "check": "bash -c \"echo '<base_sha256>  <base_file>' | sha256sum -c -\""}, {"kind": "diff_scope", "path": "<fork_file>", "check": "bash -c \"test '<base_file>' != '<fork_file>' && [[ '<pointer>' =~ ^/unit/(beats|scenes)/[0-9]+(/.*)?$ ]] && ! cmp -s <base_file> <fork_file> && jq -e --arg p '<pointer>' '.pointer==\\$p and (.variants|index(\\\"<variant>\\\"))!=null' <spec_file> && python3 plans/core/jobs/json_checks.py diff-scope --before <base_file> --after <fork_file> --paths <pointer> --require-change --min-depth 3\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
# AB-FORK — Fork alternate
## 1. Start
Fork alternate. Ready when: AB-SPEC. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane>` on a fresh head; only the worker whose claim commit lands first proceeds, the loser takes other work. (~1 min)
2. Fork = byte copy of <base_file> to <fork_file> with only the AB-SPEC variant value for <variant> written at <pointer> (= <spec_file>.pointer, no shallower than /unit/beats/<i> or /unit/scenes/<i>); base file untouched. The fork is scored by the parent AB-BUILD (ab_checks build: numeric score per spec variant) for AB-PICK; a fork with no score blocks AB-BUILD close. (~3 min)
3. Seal: commit exactly target_files ([<fork_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md], note carrying `instance: <instance_id>` and `result:` keys), push, read <fork_file> back at the new remote head and confirm its blob sha equals the local one before reporting SUBMITTED. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- fork isolated and non-identical: fork_file != base_file, pointer = spec pointer at beat/scene depth or deeper, diff only at/below pointer, variant named in spec; base sha256 unchanged; target_files contains the hq note path and not base_file.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:AB-FORK@v4 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 10 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
