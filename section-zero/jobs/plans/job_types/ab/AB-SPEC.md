---
type_id: AB-SPEC
title: "A/B spec"
group: ab
subgroup: readiness
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
side_chats: ["builder", "reviewer"]
filter_tags: ["ab", "forward", "transcript-or-pdf-ready"]
ready_when: "Hadi prompt recorded with message ref in source"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
inputs: ["Hadi prompt message ref"]
output: "spec file with variants, metric, decision rule and hadi_ref"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["objective", "source", "scope", "target_files", "target_paths", "spec_file", "hadi_ref", "pointer"]
info_flow: "A/B"
compartment: unit
deliverables: [{"kind": "spec", "path": "<spec_file>", "check": "jq -e --arg ref <hadi_ref> '.hadi_ref==$ref and (.variants|length>=2) and (.variants|all(.[];type==\"string\" and length>0)) and (.variants|length==(unique|length)) and (.metric|type==\"string\" and length>=3) and (.decision_rule|type==\"string\" and length>=8) and (.pointer|type==\"string\" and test(\"^/unit/(beats|scenes)/[0-9]+(/|$)\"))' <spec_file>"}, {"kind": "submit_record", "path": "plans/job_instances/<instance_id>.files/submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/job_instances/<instance_id>.files/submit.md --instance <instance_id> --require result"}]
hadi_verdict: false
git_schema: {}  # overrides only; TEMPLATE + groups/<group>.md default
written_by: Ravi
reviewed_by: ""
# ----- instance fields (empty in the type) -----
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
maker_run: ""
held_since: ""
held_minutes: 0
done_at: ""
own_minutes: ""
attempts: 0
spec_file: ""
hadi_ref: ""
pointer: ""
---

# AB-SPEC — A/B spec

## 1. Start
A/B spec (v4, A-1575: the submit record is plans/job_instances/<instance_id>.files/submit.md everywhere — deliverable, step 3 seal and done-check — matching minted target_files/check; v3 named a lead-inbox note the mint never bound. In-flight rounds pin v3 and stand). Ready when: Hadi prompt recorded with message ref in source.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. instance front matter (objective, source pins, scope, spec_file, hadi_ref, pointer, target_files)
2. producer outputs for depends_on_instances; unit transcript/PDF context; Hadi prompt record in source; standards structure group; template/lifecycle

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): `python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane>` on a fresh head; only the worker whose claim commit lands first proceeds, the loser takes other work.
2. Write <spec_file> (4 min): >=2 distinct string variants that differ in what the viewer hears/sees, a measurable metric (a number a checker or scorer can produce, not a taste word), a decision rule that recomputes the winner from the metric, hadi_ref, and pointer at /unit/beats/<i>/... or /unit/scenes/<i>/... where the variant value will live; a unit-wide variant anchors at the first beat/scene it touches and the spec text states the whole-unit scope.
3. Seal (1 min): write the submit record plans/job_instances/<instance_id>.files/submit.md (instance: <instance_id> and result: keys; evidence, not a message to any inbox) -> commit exactly target_files ([<spec_file>, plans/job_instances/<instance_id>.files/submit.md, the job file]) -> read <spec_file> back at the new remote head and confirm its blob sha equals the local one before reporting SUBMITTED.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- spec complete: variants distinct strings, metric measurable, decision rule recomputes the winner, pointer no shallower than /unit/beats/<i> or /unit/scenes/<i>; target_files contains the submit record plans/job_instances/<instance_id>.files/submit.md and no lead-inbox note

## 5. Report + git stamp
Subject: `<instance_id> ab-spec done`
Trailers: `Job-Type: AB-SPEC@v4` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: readiness stage, evidence, claimed_at/done_at

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
