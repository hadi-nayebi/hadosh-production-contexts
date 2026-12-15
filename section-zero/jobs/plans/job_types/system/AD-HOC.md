---
type_id: AD-HOC
title: "One atomic job that fits no catalog type yet"
group: system
subgroup: adhoc
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["system", "adhoc"]
ready_when: "a concrete atomic outcome is needed, no catalog type covers its shape (catalog search recorded in source), and proof_cmd is resolved at mint to a command that refuses a planted bad deliverable"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "a catalog type covers it (use that type); the outcome is a plan about other jobs; the same ad-hoc shape already ran twice (promote it to a type through condense first)"
inputs: ["the outcome and its evidence @sha", "catalog at sha (ASSIGNMENT + type files, no-fit search)", "standards{} structure group"]
output: "deliverable_file proven by proof_cmd exiting 0, shape_record naming input/output/proof_cmd for condense promotion, submit note bound to instance"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "non-maker reruns proof_cmd on the deliverable and on a planted bad copy (must refuse), confirms no catalog type covered the shape, checks shape_record input/output/proof lines"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.outcome", "source=[evidence @sha, catalog @sha]", "target_files=[<deliverable_file>, <shape_record>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={deliverable_file, shape_record, proof_cmd, lead_inbox}"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "<deliverable_file>", "check": "test -s <deliverable_file> && <proof_cmd> <deliverable_file>"}, {"kind": "shape_record", "path": "<shape_record>", "check": "python3 plans/core/jobs/asset_checks.py note <shape_record> --instance <instance_id> --require input,output,proof --words input:3,output:3,proof:2"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next --words result:3,next:3"}]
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

# AD-HOC — One atomic job that fits no catalog type yet

## 1. Start
Atomic or it is not ad-hoc: one outcome, one proof. The shape note is how a repeat becomes a type.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the outcome, its evidence, the catalog (confirm no type fits)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Confirm no catalog type covers the shape by searching ASSIGNMENT and type files at sha; record the search and name proof_cmd that refuses a planted bad deliverable (2 min).
3. Produce the single named deliverable outcome inside target_files only, applying the resolved standards and nothing beyond the one outcome (6 min).
4. Run proof_cmd on the deliverable and on a planted bad copy; write shape_record input/output/proof lines for condense promotion (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- deliverable exists, proof_cmd exits 0 on it and refuses the planted bad copy
- shape_record names input, output and proof so a repeat can be promoted
- catalog no-fit search recorded in source

## 5. Report + git stamp
Subject: `<instance_id> ad-hoc done`
Trailers: `Job-Type: AD-HOC@v2` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- The work grows past one outcome: stop, split it, and name the catalog types or the new type it needs.
