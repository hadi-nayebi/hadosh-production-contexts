---
type_id: AD-HOC
title: "One atomic job that fits no catalog type yet"
group: system
subgroup: adhoc
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["system", "adhoc"]
ready_when: "a concrete atomic outcome is needed, no catalog type covers its shape (catalog search recorded in source), proof_cmd is resolved at mint as a single command with args and mint ran it against a planted bad deliverable (one stray byte) and it refused (exit nonzero; a bare true/test -s/exit-0 proof refuses the mint), and standards_groups are resolved per outcome at mint"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "a catalog type covers it (use that type); the outcome is a plan about other jobs; the same ad-hoc shape already ran twice (promote it to a type through condense first)"
inputs: ["the outcome and its evidence @sha", "catalog at sha (ASSIGNMENT + type files, no-fit search)", "standards{} groups resolved per outcome at mint (structure always; transcript/audio/visual added when the outcome touches that medium)"]
output: "deliverable_file proven by proof_cmd exiting 0 on it and refusing a planted one-byte bad copy, shape_record naming input/output/proof_cmd for condense promotion, submit note bound to instance"
estimated_minutes: 12
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "non-maker reruns proof_cmd on the deliverable and on a planted bad copy (must refuse), confirms no catalog type covered the shape, and reads shape_record and submit note against the deliverable: their truth is reviewer-only, the note checks prove presence, instance binding and distinct word bounds only and distinct gibberish passes them mechanically"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["objective=<the one outcome sentence; scope fields filled for the compartment the outcome touches, else empty>", "source=[evidence @sha, catalog @sha with no-fit search (types considered and why none fits)]", "standards_groups resolved per outcome at mint, replacing the template default: structure always, plus transcript/audio/visual when the outcome touches that medium; a missing standard in a resolved group = STOP", "target_files=[<deliverable_file>, <shape_record>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[] when no JSON is written, else the JSON pointers the outcome may change; may_create_paths=[] or the new paths it may create", "resolve={deliverable_file, shape_record, proof_cmd=<single command with args, run by mint against a planted one-byte bad deliverable and refused exit nonzero before minting; trivial proof_cmd (bare true, test -s, unconditional exit 0) refuses the mint>, lead_inbox, claimed_head=<fresh head sha checked at claim, written by step 2 into job-file front-matter field claimed_head beside claimed_by/claimed_at>}"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "<deliverable_file>", "check": "bash -c \"test -s <deliverable_file> && <proof_cmd> <deliverable_file> && d=\\$(mktemp) && printf x > \\$d && ! <proof_cmd> \\$d; r=\\$?; rm -f \\$d; exit \\$r\""}, {"kind": "shape_record", "path": "<shape_record>", "check": "python3 plans/core/jobs/asset_checks.py note <shape_record> --instance <instance_id> --require input,output,proof --words input:3,output:3,proof:2"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next --words result:3,next:3"}]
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
Atomic or it is not ad-hoc: one outcome, one proof. The shape note is how a repeat becomes a type. A proof that cannot refuse a planted bad deliverable proves nothing and refuses the mint.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the outcome, its evidence, the catalog (confirm no type fits), the standards groups resolved for this outcome

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Write claimed_head (the fresh head checked at claim) into the job file beside claimed_by/claimed_at; confirm no catalog type covers the shape by searching ASSIGNMENT and type files at sha and record the search in source; confirm proof_cmd refused the planted bad deliverable at mint (2 min).
3. Produce the single named deliverable outcome inside target_files only (JSON diff inside target_paths/may_create_paths), applying every standards group resolved for this outcome and nothing beyond the one outcome (6 min).
4. Run proof_cmd on the deliverable and on a planted bad copy and record both exit codes in shape_record proof line; write shape_record input/output/proof lines for condense promotion (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- deliverable exists, proof_cmd exits 0 on it and refuses the planted one-byte bad copy (deliverable 1 check runs both; a trivial exit-0 proof fails the check)
- claimed_head written in the job file; job instance file is in target_files
- shape_record names input, output and proof with both proof exit codes so a repeat can be promoted; shape and submit-note truth is reviewer-only (checks prove presence and word bounds only)
- catalog no-fit search recorded in source; standards groups resolved per outcome applied

## 5. Report + git stamp
Subject: `<instance_id> ad-hoc done`
Trailers: `Job-Type: AD-HOC@v3` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- The work grows past one outcome: stop, split it, and name the catalog types or the new type it needs.
