---
type_id: OPS-COMMS
title: "Answer the other lead inbox and keep the channel proven"
group: ops
subgroup: comms
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ops", "comms", "inbox"]
ready_when: "the other lead inbox has an unanswered note, or the channel proof (wake cadence, landing) is due"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "nothing unanswered and proof current (a silent pass is not a job); the answer needs a Hadi ruling (name it and hold, never invent his answer)"
inputs: ["other lead inbox @sha", "own queue state"]
output: "one answer note in the own inbox naming what was decided, fixed or queued, with file/commit evidence"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: "non-maker"
review_method: "the note exists in git and answers every unanswered item by id; the other lead confirms receipt next wake"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.wake", "source=[inbox @sha]", "target_files=[plans/hq/<lead_inbox>/<instance_id>-answer.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={lead_inbox}"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/<lead_inbox>/<instance_id>-answer.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-answer.md"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# OPS-COMMS — Answer the other lead inbox and keep the channel proven

## 1. Start
Communication never waits on Hadi and never waits for a reply: answer same wake, then do the next work chunk.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. unanswered inbox notes
2. own queue and last answers

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Read the inbox; list unanswered items by id (1 min).
3. Verify each claim from git before answering it (2 min).
4. Write the answer note with evidence; queue it (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- every unanswered item answered by id with evidence
- silence on a relayed channel reported neutrally until transport is checked

## 5. Report + git stamp
Subject: `<instance_id> inbox answered`
Trailers: `Job-Type: OPS-COMMS@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 10 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Channel broken (notes not landing): fix the transport in code and prove from the receiver side; never blame the teammate for silence.
