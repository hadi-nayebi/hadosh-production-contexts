---
type_id: SCHEMA-DIAGNOSE
title: "Name the exact schema gap behind a checker refusal or a missing field"
group: json
subgroup: schema
version: 6
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["json", "schema", "diagnose"]
ready_when: "a concrete symptom exists from a named producer: an OPS-QUEUE-REPAIR kill report, a checker refusal, a field a type needs that the schema lacks, or two types disagreeing on one path; the symptom producer instance is named in source"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "no named symptom (speculative schema work); the fix is already diagnosed (that is SCHEMA-CHANGE)"
inputs: ["the symptom verbatim (refusal text / missing path / disagreeing types) with its producing instance", "compartments schema + checker source @sha", "the type files that touch the path"]
output: "one diagnosis note in strict known-key form (symptom, reproduce-cmd, fixture, expected-refusal, head-sha, cause, smallest-change, touched, planted-test, instance-count, cost, verdict; no other line of any markdown form): exact step and cause, the smallest schema change that makes the symptom impossible, every type/file it touches, and what stays unchanged"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "a non-maker reproduces the symptom from the note alone (reproduce-cmd names the pinned fixture and a checker or type path, expected-refusal carries real substance) and confirms the proposed change is the smallest one that removes it; schema-diagnosis and schema-note strict known-key checks exit 0"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["source=[symptom producer instance @sha, checker source @sha, touching type files @sha]", "target_files=[plans/hq/schema/<instance_id>-diagnosis.md, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[] (empty by design: no schema or JSON file changes)", "resolve={lead_inbox, reproduce_cmd=exact command that reproduces the symptom, fixture=path of the fixture it runs on, expected_refusal=exact refusal text expected, head_sha=full 40-hex fresh head sha pinned at mint (diagnosis head-sha: line must equal it); reproduce_cmd/expected_refusal contain no single quote}"]
info_flow: "review"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/schema/<instance_id>-diagnosis.md", "check": "python3 plans/core/jobs/review_checks.py schema-diagnosis plans/hq/schema/<instance_id>-diagnosis.md --head-sha <head_sha> --reproduce-cmd '<reproduce_cmd>' --fixture <fixture> --expected-refusal '<expected_refusal>' --catalog plans/job_types --run-reproduce"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "bash -c \"python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require diagnosis,verdict,result --words result:3 --no-failed --exact-keys && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/<lead_inbox>/<instance_id>-submit.md --equal 'diagnosis=plans/hq/schema/<instance_id>-diagnosis.md' && python3 plans/core/jobs/review_checks.py schema-note plans/hq/<lead_inbox>/<instance_id>-submit.md plans/hq/schema/<instance_id>-diagnosis.md\""}]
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
---

# SCHEMA-DIAGNOSE — Name the exact schema gap behind a checker refusal or a missing field

## 1. Start
Diagnose before fixing: this job changes no schema and no JSON. Its output is the input SCHEMA-CHANGE is minted from.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the checker code path that produced the symptom
2. every type whose deliverables name the path

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Record head_sha; reproduce the symptom with <reproduce_cmd> on <fixture>, capturing the exact refusal text against <expected_refusal>; the command names the pinned fixture and a checker or type path, the expected refusal carries real substance; write symptom:, reproduce-cmd:, fixture:, expected-refusal: and head-sha: lines in the diagnosis, strict known-key lines only (2 min).
3. Trace to the exact step/field against standards S1/S3; name the cause in one cause: line of 6+ distinct words, symptom and planted-test likewise (2 min).
4. Write smallest-change:, touched: (comma-separated catalog type ids, no duplicates, never SCHEMA-DIAGNOSE itself, no trailing comma), planted-test: and verdict: schema-change|type-fix|no-change lines, with canonical integer instance-count: and cost: (minutes, 1..10000) feeding SCHEMA-CHANGE; schema-change touches at least one json type and names the schema or a path in smallest-change, type-fix names a touched type there, no-change carries smallest-change: none with instance-count: 0 and cost: 0 (3 min).
5. Run the checks; hand to the lead with a strict known-key note naming instance, diagnosis path, verdict and a positive result (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Claim commit touches the job file only; submit commit touches exactly `target_files` (job file and inbox note included); no schema or JSON file is written and `target_paths` is empty by design.
- schema-diagnosis exit 0 with mint pins: strict known-key diagnosis (duplicate keys in heading/table/checkbox/bold/equals/indented/capitalised/quoted/zero-width forms and unknown/status/prose lines refuse), head-sha/reproduce-cmd/fixture/expected-refusal equal resolve, head-sha full 40-hex, fixture exists and is named by reproduce-cmd beside a checker or type path, expected-refusal substantive, touched are distinct catalog types never SCHEMA-DIAGNOSE itself, verdict consistent with touched/smallest-change/counts, instance-count/cost canonical bounded integers, --run-reproduce exits non-zero with expected-refusal in output; banana pins and fake echo reproductions refuse
- submit note strict known keys at <instance_id>-submit.md: verdict equals diagnosis verdict (schema-note), names instance and <instance_id>-diagnosis.md with a positive negation-aware 3+ word result, asset_checks note --no-failed --exact-keys exit 0; whitespace-only and FAILED/negated/banana results refuse
- instance count and cost feed SCHEMA-CHANGE ready_when

## 5. Report + git stamp
Subject: `<instance_id> schema diagnosed`
Trailers: `Job-Type: SCHEMA-DIAGNOSE@v6` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- cause is in a type, not the schema: say so; the fix is a type edit, no SCHEMA-CHANGE minted.
