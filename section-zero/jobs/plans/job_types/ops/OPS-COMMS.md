---
type_id: OPS-COMMS
title: "Answer the other lead inbox and keep the channel proven"
group: ops
subgroup: comms
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ops", "comms", "inbox"]
ready_when: "the other lead inbox (path pinned at mint) holds notes newer than the pinned last-answered id, or the channel proof is due at the pinned cadence"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "nothing unanswered and channel proof current (a silent pass is not a job); the answer needs a Hadi ruling (write the held_on hold naming the exact question, never invent his answer)"
inputs: ["other lead inbox @path + sha, last-answered id pinned at mint", "own inbox @path (distinct from other inbox; answers are written only there)", "own queue state @path", "channel-proof cadence and last proof ref pinned at mint"]
output: "one answer note in own_inbox answering every unanswered id with a file/commit citation on its line (or a held_on hold naming the exact Hadi question), plus a distinct submit note"
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "ops_checks comms lists every unanswered id newer than last-answered at the source inbox and proves each id is answered with a citation (or held with the exact question), answer inside own_inbox, whitespace/id-free refused; the other lead confirms receipt next wake (receiver-side landing)"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["source=[other_inbox @path+sha, last_answered_id, own queue state @path, channel-proof cadence + last proof]", "target_files=[plans/job_instances/<instance_id>.md, plans/hq/<own_inbox>/<instance_id>-answer.md, plans/hq/<own_inbox>/<instance_id>-submit.md]", "target_paths=[] and may_create_paths=[] (markdown only)", "resolve={own_inbox, other_inbox, last_answered_id} with own_inbox explicitly distinct from other_inbox"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/<own_inbox>/<instance_id>-answer.md", "check": "python3 plans/core/jobs/ops_checks.py comms plans/hq/<own_inbox>/<instance_id>-answer.md --own-inbox plans/hq/<own_inbox> --other-inbox plans/hq/<other_inbox> --last-answered <last_answered_id>"}, {"kind": "hq_note", "path": "plans/hq/<own_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py note plans/hq/<own_inbox>/<instance_id>-submit.md --instance <instance_id> --differs-from plans/hq/<own_inbox>/<instance_id>-answer.md --contains <last_answered_id>"}]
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
Communication never waits on Hadi and never waits for a reply: answer same wake, then do the next work chunk. The answer is written in own_inbox only; the other lead inbox is create-only for its owner and is never written here.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. unanswered notes in other_inbox newer than the pinned last-answered id
2. own queue state, last answers, and whether channel proof is due at the pinned cadence

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. List unanswered items by id from other_inbox past last_answered_id (1 min).
3. Verify each claim from git before answering it; a claim with no file/commit evidence is answered as unverified, never repeated as fact (2 min).
4. Write the answer in own_inbox: every unanswered id on a line with its file/commit citation, channel-proof line with receiver-side landing citation when due, or a held_on line naming the exact Hadi question instead of an invented answer; run ops_checks comms (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (own job file, answer note, submit note); markdown only, `target_paths` and `may_create_paths` empty. Answer and submit note are distinct files with distinct content (ops_checks note --differs-from).
- every unanswered id past last_answered_id answered by id with a citation on its line, or held with the exact Hadi question in held_on
- answer inside own_inbox, never other_inbox; whitespace-only and id-free answers refused
- channel proof, when due, carries a receiver-side landing citation; silence on a relayed channel reported neutrally until transport is checked

## 5. Report + git stamp
Subject: `<instance_id> inbox answered`
Trailers: `Job-Type: OPS-COMMS@v2` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Channel broken (notes not landing): fix the transport in code and prove from the receiver side; never blame the teammate for silence.
