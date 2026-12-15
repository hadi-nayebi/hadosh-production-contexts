---
type_id: OPS-QUEUE-REPAIR
title: "Diagnose and repair one stuck queue state"
group: ops
subgroup: queue
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ops", "queue", "repair"]
ready_when: "a queue state is stuck with evidence: an instance claimed past its kill time, a dependency cycle, an orphan, or a commit the queue refused"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "the state is merely slow inside its bucket; the repair would edit an identity field after claim (kill/reactivate or a -R instead); no evidence named"
inputs: ["stuck instance rows @sha", "queue log", "lifecycle rules"]
output: "one repair record: exact step and cause, the change made, and the instance state after; never a rerun unchanged"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "the record format gate passes; a non-maker re-reads the instance state in git and confirms it matches"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.instance", "source=[instance @sha, queue log]", "target_files=[plans/hq/plan/<instance_id>-repair.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={lead_inbox}"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/plan/<instance_id>-repair.md", "check": "bash -c \"grep -Eq '^cause: .+' plans/hq/plan/<instance_id>-repair.md && grep -Eq '^change: .+' plans/hq/plan/<instance_id>-repair.md && grep -Eq '^state-after: (PENDING|HELD|FROZEN|CLAIMABLE|CANCELLED|INVALIDATED)$' plans/hq/plan/<instance_id>-repair.md\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# OPS-QUEUE-REPAIR — Diagnose and repair one stuck queue state

## 1. Start
Diagnose before touching: exact step, exact cause, from the stamps. A bigger limit only when real work was running at the cutoff.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the instance stamps and queue log
2. the lifecycle and kill rules

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Reconstruct the timeline from stamps; name the step where it stuck (3 min).
3. Apply the smallest change that removes the cause (4 min).
4. Write the repair record with state-after; verify in git (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- cause and change named, state-after is a legal lifecycle state
- no identity field edited after claim; partial work never merged

## 5. Report + git stamp
Subject: `<instance_id> queue repaired`
Trailers: `Job-Type: OPS-QUEUE-REPAIR@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Cause is in the type, not the instance: escalate to a type fix with the evidence; never patch instances one by one.
