---
type_id: TLDR-MANIFESTO
title: "Hourly lead review: plan the next hour, time-of-day, rules"
group: tldr
subgroup: lead-wake
version: 1
status: draft-for-review
kind: atomic
children: []
owner: main
default_lane: main
side_chats: ["main"]
filter_tags: ["tldr", "lead", "plan-hour", "hourly", "scheduled"]
ready_when: "schedule: top of every hour"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "never skipped; MINIMAL tier when nothing changed"
inputs: ["day plan", "last hour's instances (done, killed, rejected)", "TIME_LEDGER.json", "Hadi rulings since last hour"]
output: "next hour's block (OPS-PLAN-HOUR) written, one time-of-day change applied, rulings consolidated into SOUL/IDENTITY/AGENTS, [MANIFESTO · tier] + [RAVI → MANIFESTO]"
estimated_minutes: 20
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "Hadi + report_watch; next manifesto judges whether last hour's change worked"
film_or_system: system
standards_groups: [structure]
skills_to_load: ["spoken_audio"]
instance_fill: ["scope.video", "target_files=[plans/manifesto/<date>-<HH>.md, day plan]", "source=[day plan @sha, TIME_LEDGER @sha]"]
deliverables: [{kind: file, path: "plans/manifesto/<date>-<HH>.md", check: "test -f plans/manifesto/<date>-<HH>.md"}, {kind: hq_note, path: "plans/hq/<lead_inbox>/<instance_id>-submit.md", check: "test -f plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# TLDR-MANIFESTO — Hourly lead review: plan the next hour, time-of-day, rules

## 1. Start
Once an hour, step back from the 15-minute loop: plan the next hour, measure where main's own time went, and make what Hadi ruled durable.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. day plan + last hour block
2. time_of_day.py output for the last hour vs day
3. Hadi's messages in the last hour
4. plans/hq/RAVI_MISTAKES.md new entries
5. LIFECYCLE_PROPOSAL.md condensed stats per type

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Plan vs actual for the hour from instance stamps (3 min).
3. Write the next hour block: which types, how many instances, which lanes, in dependency order (6 min).
4. time_of_day.py: name the biggest non-film/system bucket and apply one concrete change (3 min).
5. Consolidate rulings/mistakes into SOUL/IDENTITY/AGENTS, removing superseded lines in the same edit (5 min).
6. Report with voice note + response line (3 min).
7. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- next hour block exists with instance counts per lane
- one time-of-day change named with its file diff
- report + response present in history

## 5. Report + git stamp
Subject: `<instance_id> manifesto <date>-<HH>`
Trailers: `Job-Type: TLDR-MANIFESTO@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
