---
type_id: SYS-LENS
title: "Investigate one system lens and fix what it finds"
group: system
subgroup: lens
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: reviewer
side_chats: ["reviewer"]
filter_tags: ["system", "lens", "audit"]
ready_when: "a lens question is open in the lens ledger and not used in the last six entries"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "the lens only reports (a lens that fixes nothing stays off the report); the same lens ran inside six entries; the fix needs a big-plan yes (proposal only)"
inputs: ["lens ledger", "the files the lens names"]
output: "one ledger entry: investigated, found with numbers, fixed with evidence, next question"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "the entry format gate passes; a non-maker re-runs one number in the entry"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.lens", "source=[ledger @sha]", "target_files=[plans/hq/plan/<instance_id>-lens.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={lead_inbox}"]
info_flow: "review"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/plan/<instance_id>-lens.md", "check": "bash -c \"grep -Eq '^investigated: .+' plans/hq/plan/<instance_id>-lens.md && grep -Eq '^found: .*[0-9]' plans/hq/plan/<instance_id>-lens.md && grep -Eq '^fixed: .+' plans/hq/plan/<instance_id>-lens.md && grep -Eq '^next-question: .+' plans/hq/plan/<instance_id>-lens.md\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# SYS-LENS — Investigate one system lens and fix what it finds

## 1. Start
Investigate for real, fix what it finds. Numbers in the entry are recomputed, never quoted.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the lens ledger and its open question
2. the named files

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Answer the previous next-question with numbers (2 min).
3. Investigate the lens in the real files; recompute every number (5 min).
4. Fix what it finds or name the fix job; write the entry (3 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- found carries recomputed numbers
- fixed names the change or the fix job
- next question is answerable with numbers

## 5. Report + git stamp
Subject: `<instance_id> lens done`
Trailers: `Job-Type: SYS-LENS@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- The lens finds a big-plan question: write the proposal, never implement without Hadi yes.
