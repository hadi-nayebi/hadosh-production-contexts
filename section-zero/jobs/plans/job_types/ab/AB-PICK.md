---
type_id: AB-PICK
title: "Pick the A/B winner by the spec decision rule and Hadi verdict"
group: ab
subgroup: pick
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ab", "pick", "verdict"]
ready_when: "AB-BUILD DONE at the source sha with every variant scored"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "any variant unscored or BLOCKED; the decision rule in the spec does not cover the scores; Hadi verdict not yet given (HELD on Hadi)"
inputs: ["AB-BUILD build record @sha", "AB-SPEC decision rule @sha", "Hadi verdict"]
output: "pick record: winner path, loser paths, both scores, the decision rule applied, Hadi verdict reference"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: "non-maker"
review_method: "the pick record names the rule and both scores; the other lead re-applies the rule to the scores"
film_or_system: film
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.spec_instance", "source=[AB-BUILD @sha, AB-SPEC @sha]", "target_files=[<pick_record>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={pick_record, lead_inbox}"]
info_flow: "A/B"
compartment: video
deliverables: [{"check": "grep -q '^winner: ' <pick_record> && grep -q '^rule: ' <pick_record> && grep -q '^hadi_ref: ' <pick_record>", "kind": "file", "path": "<pick_record>"}, {"check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md", "kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
hadi_verdict: true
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

# AB-PICK — Pick the A/B winner by the spec decision rule and Hadi verdict

## 1. Start
The rule decides, Hadi confirms. A pick that cannot cite the rule and both scores is not a pick.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the build record scores
2. the spec decision rule at sha
3. Hadi verdict on the variants

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Apply the spec decision rule to the scores; name the winner and losers (2 min).
3. Wait HELD on Hadi verdict; the kill clock excludes the wait (0 own min).
4. Write the pick record with winner, losers, scores, rule and hadi_ref; submit (3 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- pick record names winner, every loser, both scores, the rule applied and the Hadi reference
- AB-RETIRE is claimable for the losers

## 5. Report + git stamp
Subject: `<instance_id> ab-pick done`
Trailers: `Job-Type: AB-PICK@v2` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 10 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Scores tie or the rule does not cover them: HELD on Hadi with both scores named; never pick by taste.
