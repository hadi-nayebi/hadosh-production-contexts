---
type_id: AB-BUILD
title: "Build every variant the spec names, isolated from the base"
group: ab
subgroup: build
version: 2
status: draft-for-review
kind: composite
children: ["AB-FORK"]
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ab", "build", "composite"]
ready_when: "AB-SPEC DONE at the source sha and no AB-BUILD instance open for the same spec"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "the spec is not DONE at this sha; another AB-BUILD is open for the same spec; a variant would write outside its fork"
inputs: ["AB-SPEC instance DONE @sha: decision rule, variants, scope", "base at sha"]
output: "one fork per variant, each built and scored under the spec decision rule; the base untouched"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "every variant named in the spec has a fork and a score record; the other lead re-scores one variant"
film_or_system: film
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.spec_instance", "scope.variants=[<variant_name>, ...]", "source=[AB-SPEC @sha]", "target_files=[<build_record>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={build_record, lead_inbox}"]
info_flow: "A/B"
compartment: video
deliverables: [{"check": "python3 plans/core/jobs/jobs.py children <instance_id> --all-done --expect-types AB-FORK", "kind": "file", "path": "<build_record>"}, {"check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md", "kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# AB-BUILD — Build every variant the spec names, isolated from the base

## 1. Start
The parent never writes a variant and never picks: it forks, waits, and closes after the last fork by reading the scores. The pick is AB-PICK.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the AB-SPEC instance at sha: decision rule, variant list, scope
2. standards{} structure group

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Mint one AB-FORK child per variant named in the spec, each scoped to its own fork (2 min).
3. Wait HELD on children; the kill clock excludes the wait (0 own min).
4. Read each fork score record; write the build record listing every variant, fork path and score (3 min).
5. Run the children check with expected types; submit (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- every variant in the spec has a DONE AB-FORK child and a score in the build record
- the base at the source sha is unchanged

## 5. Report + git stamp
Subject: `<instance_id> ab-build done`
Trailers: `Job-Type: AB-BUILD@v2` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A variant cannot be built inside its fork: that fork seals BLOCKED with the exact cause; the parent stays HELD, never picks from a partial set.
