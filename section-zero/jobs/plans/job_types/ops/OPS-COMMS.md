---
type_id: OPS-COMMS
title: "Answer the other lead inbox and keep the channel proven"
group: ops
subgroup: comms
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ops", "comms", "inbox"]
ready_when: "the other lead inbox (path pinned at mint) holds notes newer than the pinned last-answered id (which exists in other_inbox or is the pinned genesis id, prefix matching the inbox), or the channel proof is due at the pinned cadence; proof_due pinned yes or no at mint, never empty"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "nothing unanswered and channel proof not due (a silent pass is not a job); an id needs a Hadi ruling (hold ONLY that id on its own held_on line naming the exact question, answer every other id with a resolving citation, never invent his answer)"
inputs: ["other lead inbox @path + sha, last-answered id pinned at mint", "own inbox @path (distinct from other inbox; answers are written only there)", "own queue state @path", "channel-proof cadence and last proof ref pinned at mint"]
output: "one answer note in own_inbox answering every unanswered id on its own line with a citation that resolves under plans/ (no .. traversal), held ids each on their own held_on line, channel-proof line with receiver-side citation resolving outside own_inbox when due, exactly one last_answered: <new watermark> line, plus a distinct submit note in own_inbox naming the answer path and last_answered=<new watermark>"
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "ops_checks comms refuses a last_answered that does not exist in other_inbox and is not the pinned genesis id, a prefix mismatch, note-like files in other_inbox outside the id pattern (other files surfaced in its output), empty proof_due, traversal citations, and channel-proof citations resolving inside own_inbox; it lists every unanswered id newer than last-answered and proves each answered on its own line with a resolving citation or held on its own held_on line, and the answer carries exactly one last_answered watermark line (newest unanswered id, or the pinned id proof-only); the submit note carries answer= and last_answered= on their own lines; the other lead confirms receipt next wake (receiver-side landing)"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["source=[other_inbox @path+sha, last_answered_id, own queue state @path, channel-proof cadence + last proof + proof_due]", "target_files=[plans/job_instances/<instance_id>.md, plans/hq/<own_inbox>/<instance_id>-answer.md, plans/hq/<own_inbox>/<instance_id>-submit.md]", "target_paths=[] and may_create_paths=[] (markdown only)", "resolve={own_inbox, other_inbox, last_answered_id, genesis_id=<pinned genesis id for this inbox, e.g. the first note id or its predecessor>, new_last_answered_id=<newest unanswered id at mint, or last_answered_id on a proof-only pass>, proof_due=yes|no (required, empty refuses), proof_cadence, last_proof, repo_root} with own_inbox explicitly distinct from other_inbox"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/<own_inbox>/<instance_id>-answer.md", "check": "python3 plans/core/jobs/ops_checks.py comms plans/hq/<own_inbox>/<instance_id>-answer.md --own-inbox plans/hq/<own_inbox> --other-inbox plans/hq/<other_inbox> --last-answered <last_answered_id> --genesis-id <genesis_id> --proof-due <proof_due> --proof-cadence <proof_cadence> --last-proof <last_proof> --repo-root <repo_root>"}, {"kind": "hq_note", "path": "plans/hq/<own_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py note plans/hq/<own_inbox>/<instance_id>-submit.md --instance <instance_id> --differs-from plans/hq/<own_inbox>/<instance_id>-answer.md --contains answer=plans/hq/<own_inbox>/<instance_id>-answer.md,last_answered=<new_last_answered_id>"}]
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
2. own queue state, last answers, and proof_due/proof_cadence/last_proof pinned at mint

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. List unanswered items by id from other_inbox past last_answered_id (1 min).
3. Verify each claim from git before answering it; a claim with no file/commit evidence is answered as unverified, never repeated as fact (2 min).
4. Write the answer in own_inbox: every unanswered id on its own line with a citation that resolves (existing plans path or existing commit), channel-proof line with resolving receiver-side citation when proof_due is yes, held ids each on their own `held_on: <id> <exact Hadi question>` line while every other id still gets its cited answer; run ops_checks comms with proof-due/cadence/last-proof; answer ends with exactly one `last_answered: <new_last_answered_id>` watermark line; submit note in own_inbox (not a lead inbox) naming answer=<answer path> and last_answered=<new_last_answered_id> on their own lines (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (own job file, answer note, submit note); markdown only, `target_paths` and `may_create_paths` empty. Answer and submit note are distinct files with distinct content (ops_checks note --differs-from).
- every unanswered id past last_answered_id answered by id on its own line with a resolving citation, or held on its own held_on line; one hold never holds the other ids
- answer inside own_inbox, never other_inbox; whitespace-only, id-free and invented-citation answers refused
- channel proof, when due at the pinned cadence, present with a resolving receiver-side citation even when unanswered notes exist; silence on a relayed channel reported neutrally until transport is checked
- submit note in own_inbox names the answer path and carries last_answered=<new_last_answered_id>; answer carries exactly one last_answered watermark line; last_answered_id exists in other_inbox or is the pinned genesis id with matching prefix (ahead-of-inbox refuses), note-like files outside the id pattern in other_inbox refuse and other files are surfaced, proof_due is required yes|no, citations stay under plans/ after normalisation, channel-proof resolves outside own_inbox

## 5. Report + git stamp
Subject: `<instance_id> inbox answered`
Trailers: `Job-Type: OPS-COMMS@v4` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Channel broken (notes not landing): fix the transport in code and prove from the receiver side; never blame the teammate for silence.
