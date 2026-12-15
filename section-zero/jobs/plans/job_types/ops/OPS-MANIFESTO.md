---
type_id: OPS-MANIFESTO
title: "Hourly manifesto: time-of-day account, chart, voice"
group: ops
subgroup: reporting
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lead
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ops", "reporting", "hourly"]
ready_when: "clock hour boundary reached AND the previous hour's report history and activity stamps are present at their source shas; missing standard (report tier rules, chart columns, voice path) = STOP"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "the hour has no activity stamps and no report history (nothing to account for is itself reported by OPS-TLDR, not a manifesto); a manifesto for this hour already sealed"
inputs: ["report history @sha (report_log lines for the hour)", "activity stamps @sha (start/end per run)", "focus file @sha (current critical path)", "structure standards (report tiers, chart columns)"]
output: "manifesto report file: tier header first, links line, time-of-day account of where lead hours went, two-column chart legible without zoom, voice note attached; history line appended"
estimated_minutes: 25
size_bucket: 30
kill_at_minutes: 60
reviewer: "non-maker"
review_method: "non-maker recomputes the hour's active minutes from the raw activity stamps and report history (never the manifesto's own numbers) and records match/mismatch; chart opened at phone width"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.hour", "source=[<report_history> @sha, <activity_stamps> @sha, <focus_file> @sha]", "target_files=[<manifesto_file>, <chart_file>, <voice_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={report_history, activity_stamps, focus_file, manifesto_file, chart_file, voice_file, lead_inbox, hour_start, hour_end}"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "report", "path": "<manifesto_file>", "check": "bash -c \"head -1 <manifesto_file> | grep -qE '^\\\\[MANIFESTO.*(MINIMAL|STANDARD|FULL)\\\\]' && grep -q '[^[:space:]]' <manifesto_file>\""}, {"kind": "record", "path": "<manifesto_file>", "check": "bash -c \"grep -qE 'active_minutes: [0-9]+' <manifesto_file> && grep -qE 'hour: <hour_start>' <manifesto_file>\""}, {"kind": "chart", "path": "<chart_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <chart_file> --min-w 800 --min-h 400"}, {"kind": "voice", "path": "<voice_file>", "check": "python3 plans/core/jobs/asset_checks.py duration <voice_file> --min 5 --max 600"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# OPS-MANIFESTO — Hourly manifesto: time-of-day account, chart, voice

## 1. Start
Hourly manifesto wake. The report is the last step, never the work: account for the hour that already happened, from raw stamps.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. Report history lines inside [hour_start, hour_end) at source sha; recompute counts from the lines, never from a previous report's totals.
2. Activity stamps for the same hour; active minutes = end-start per run, summed; idle gaps named with their cause.
3. Focus file: the current critical path the manifesto leads with.

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Recompute (8 min): from raw stamps and history lines only — runs, items, active minutes, idle gaps with causes; a number that jumps vs the previous hour is rechecked before it is written.
3. Write (8 min): tier header first (tier from what the hour did), links line, time-of-day account, faults with fixes; at most the lines the tier allows, plain words.
4. Chart + voice (6 min): two-column chart legible on a phone without zoom; voice note in natural speech, no URLs or markdown read aloud.
5. History (1 min): append the report-history line with tier and output count; deliver, never silent.
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (asset files, job file, inbox note); asset job: no JSON file is written, so no `target_paths` apply.
- Manifesto header tier matches what the hour did; MINIMAL only when the queue was truly empty or blocked, blocker named.
- Active minutes in the report equal the recomputed sum from raw stamps (reviewer recomputes).
- Chart and voice files exist at the filled paths and pass their checks; history line appended exactly once.

## 5. Report + git stamp
Subject: `<instance_id> manifesto sealed`
Trailers: `Job-Type: OPS-MANIFESTO@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: [MANIFESTO · <tier>] hour <hour_start>: active <m> min, items <n>

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 60 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Numbers disagree with raw stamps: the manifesto is wrong, not the stamps; fix and re-seal, never adjust stamps.
