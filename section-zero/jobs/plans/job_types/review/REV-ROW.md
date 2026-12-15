---
type_id: REV-ROW
title: "Review one finished job row against its own contract"
group: review
subgroup: row
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: reviewer
side_chats: ["reviewer"]
filter_tags: ["review", "row"]
ready_when: "a job instance is SUBMITTED (or DONE-unreviewed) with its deliverables in git AND the reviewer is not the maker of that run"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "the reviewer made or co-made the run; the row is still RUNNING; the review would need a render or a watch (that is REV-FRAME-PROOF or REV-PHONE-WATCH)"
inputs: ["submitted instance @sha", "its type file", "the deliverable files at the submitted sha"]
output: "one verdict file: effective yes/no, every deliverable check re-run with its exit code, defects named with the fixing type"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "the verdict format gate passes; a second non-maker spot-checks one re-run exit code or the pass"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.instance", "source=[instance @sha, type file @sha]", "target_files=[plans/hq/reviews/<instance_id>-verdict.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={reviewed_instance, lead_inbox}"]
info_flow: "review"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/reviews/<instance_id>-verdict.md", "check": "bash -c \"grep -Eq '^verdict: (effective|not-effective)$' plans/hq/reviews/<instance_id>-verdict.md && grep -Eq '^check [0-9]+: exit [0-9]+$' plans/hq/reviews/<instance_id>-verdict.md && { grep -q '^verdict: effective$' plans/hq/reviews/<instance_id>-verdict.md || grep -Eq '^defect: .+ fix: [A-Z][A-Z-]+$' plans/hq/reviews/<instance_id>-verdict.md; }\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# REV-ROW — Review one finished job row against its own contract

## 1. Start
Re-run the contract, never trust the claim. A done row whose checks do not re-run clean is not effective.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the instance front matter (deliverables, targets, maker_run)
2. the type file
3. structure standards

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Record the fresh head sha; confirm reviewer is not the maker (1 min).
3. Re-run every deliverable check at the submitted sha; record each exit code (4 min).
4. Write verdict effective/not-effective with one defect: line per failure naming the fixing type (3 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- every deliverable check re-run with its exit code recorded
- not-effective names at least one defect with its fixing type
- reviewer is not the maker of the run

## 5. Report + git stamp
Subject: `<instance_id> row reviewed`
Trailers: `Job-Type: REV-ROW@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Deliverable missing at the submitted sha: verdict not-effective, defect names the producing type; never review from the working tree.
