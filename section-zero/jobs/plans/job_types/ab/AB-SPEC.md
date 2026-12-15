---
type_id: AB-SPEC
title: "A/B spec"
group: ab
subgroup: readiness
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "Hadi prompt recorded with message ref in source"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [ab, forward, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["Hadi prompt message ref"]
output: "spec file with variants, metric, decision rule and hadi_ref"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure]
instance_fill: [objective, source, scope, target_files, target_paths, spec_file, hadi_ref, pointer, lead_inbox]
compartment: unit
info_flow: "A/B"
deliverables: [{"kind": "spec", "path": "<spec_file>", "check": "jq -e --arg ref <hadi_ref> '.hadi_ref==$ref and (.variants|length>=2) and (.variants|all(.[];type==\"string\" and length>0)) and (.variants|length==(unique|length)) and (.metric|type==\"string\" and length>=3) and (.decision_rule|type==\"string\" and length>=8) and (.pointer|type==\"string\" and test(\"^/unit/(beats|scenes)/[0-9]+(/|$)\"))' <spec_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
# AB-SPEC — A/B spec
## 1. Start
A/B spec. Ready when: Hadi prompt. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane>` on a fresh head; only the worker whose claim commit lands first proceeds, the loser takes other work. (~1 min)
2. Write <spec_file>: >=2 distinct string variants that differ in what the viewer hears/sees, a measurable metric (a number a checker or scorer can produce, not a taste word), a decision rule that recomputes the winner from the metric, hadi_ref, and pointer at /unit/beats/<i>/... or /unit/scenes/<i>/... where the variant value will live. (~4 min)
3. Seal: commit exactly target_files ([<spec_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md], note carrying `instance: <instance_id>` and `result:` keys), push, read <spec_file> back at the new remote head and confirm its blob sha equals the local one before reporting SUBMITTED. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- spec complete: variants distinct strings, metric measurable, decision rule recomputes the winner, pointer no shallower than /unit/beats/<i> or /unit/scenes/<i>; target_files contains the hq note path.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:AB-SPEC@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
