---
type_id: TLDR-LIAISON
title: "Lead-to-lead mailbox sweep"
group: tldr
subgroup: lead-wake
version: 1
status: draft-for-review
kind: atomic
children: []
owner: main
default_lane: main
side_chats: ["main"]
filter_tags: ["tldr", "lead", "comms", "noema", "scheduled", "every-30-min"]
ready_when: "schedule: every 30 min"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "no new messages since watermark (report MINIMAL)"
inputs: ["planning email thread", "plans/hq/inbox_noema/", "plans/hq/team_ravi/", "watermark file"]
output: "brief for Ravi-main: oldest unanswered item and age, decisions to land, needs_main list; never sends to Noema or Hadi itself"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: "non-maker"
review_method: "Ravi-main: every item in the brief answered or turned into an instance the same main wake"
film_or_system: system
standards_groups: [structure]
skills_to_load: []
instance_fill: ["scope: comms", "target_files=[plans/hq/team_ravi/liaison-<ts>.md, watermark]", "source=[watermark @sha]"]
deliverables: [{kind: file, path: "plans/hq/team_ravi/liaison-<ts>.md", check: "test -f plans/hq/team_ravi/liaison-<ts>.md"}, {kind: hq_note, path: "plans/hq/<lead_inbox>/<instance_id>-submit.md", check: "test -f plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
done_at: ""
own_minutes: ""
attempts: 0
---

# TLDR-LIAISON — Lead-to-lead mailbox sweep

## 1. Start
Prepare, never send. Ravi-main owns every message to Noema and Hadi; this job only reads and briefs.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. watermark
2. new messages since it (email thread, inbox_noema, team_ravi)
3. open questions list in the last brief

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Read everything newer than the watermark (2 min).
3. Classify: decision to land / question owed by Ravi / question owed by Noema / FYI (1 min).
4. Write the brief with ages, advance the watermark, commit (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- brief file exists with oldest-unanswered age
- watermark advanced to the newest item read
- no message sent by this job

## 5. Report + git stamp
Subject: `<instance_id> liaison <HH:MM>`
Trailers: `Job-Type: TLDR-LIAISON@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 10 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
