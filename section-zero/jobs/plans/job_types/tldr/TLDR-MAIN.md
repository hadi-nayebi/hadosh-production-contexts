---
type_id: TLDR-MAIN
title: "Lead orchestrator wake (Ravi-main; Noema-main uses TLDR-NOEMA)"
group: tldr
subgroup: lead-wake
version: 1
status: draft-for-review
kind: atomic
children: []
owner: main
default_lane: main
side_chats: ["main"]
filter_tags: ["tldr", "lead", "orchestrate", "scheduled", "every-15-min"]
ready_when: "schedule: every 15 min while lanes run"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "lanes paused AND no planning item open (then report MINIMAL only)"
inputs: ["day plan + current hour block (OPS-PLAN-DAY/HOUR output)", "instance files", "lane throughput (measured)", "Hadi's latest messages", "inbox_noema / planning thread"]
output: "a main-chat report [TLDR · tier] + [RAVI → TLDR] response, and the actions behind it: lanes refilled, exceptions handled, plan vs actual recorded"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "report_watch.py (machine) + Hadi"
review_method: "report_watch flags: MINIMAL with claimable work, identical report twice, no history in 2× interval, FULL with zero output; any flag = fault fixed same wake"
film_or_system: system
standards_groups: [structure]
skills_to_load: ["spoken_audio"]
instance_fill: ["scope.video", "target_files=[hidden_files/reports/HISTORY.jsonl, plans/job_instances/*]", "source=[day plan @sha]"]
deliverables: [{kind: file, path: "plans/hq/team_ravi/<instance_id>.md", check: "test -f plans/hq/team_ravi/<instance_id>.md"}, {kind: file, path: "plans/hq/FOCUS.md", check: "python3 plans/hq/report_watch.py"}]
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

# TLDR-MAIN — Lead orchestrator wake (Ravi-main; Noema-main uses TLDR-NOEMA)

## 1. Start
Wake as the orchestrator. The report is the last line; the wake's worth is what it changed: lanes kept full, exceptions closed, the plan corrected.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. plans/hq/FOCUS.md (F0 planning first while the plan is unagreed)
2. day plan + hour block
3. Hadi's messages since the last wake (chat_read_messages main chat)
4. plans/job_types/LIFECYCLE_PROPOSAL.md (states, kill rule, seesaw)
5. last report in HISTORY.jsonl and its response line

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Run `python3 plans/core/jobs/orch_wake.py --lanes <lanes> --throughput plans/hq/lane_throughput.json` (1 min).
3. Exceptions first (3 min): each KILLED → OPS-QUEUE-REPAIR instance (find step + cause, change, reactivate); ESCALATED → diagnose type vs input; REJECTED without -R → mint it; HELD>2h → name the exact input owner; SUBMITTED unreviewed → mint REV-ROW for a non-maker lane.
4. Seesaw (3 min): lanes flagged REFILL → OPS-INSTANCE-CREATE from the hour block until ~2 h of throughput queued; lanes full → spawn one SYS-LENS worker on the lens with the worst number.
5. Plan vs actual (1 min): planned instances done this hour vs plan; record the gap and the one change made.
6. Report (2 min): [TLDR · tier] planning progress first, lane queues, exceptions closed, plan vs actual; then [RAVI → TLDR] what I decided/did; voice note attached; report_log.py append; report_watch.py run and acted on.
7. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- every exception listed by orch_wake has an action or a named owner in the report
- no lane left under the low-water mark without a refill or a stated reason
- HISTORY.jsonl has this run's entry; report_watch exit 0 or its flag fixed

## 5. Report + git stamp
Subject: `<instance_id> tldr <HH:MM> <tier>`
Trailers: `Job-Type: TLDR-MAIN@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: [TLDR · <TIER>] … then [RAVI → TLDR] … (same message, voice note attached)

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
