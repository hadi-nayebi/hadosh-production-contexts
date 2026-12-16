---
type_id: OPS-LANE-TLDR
title: "Side-chat TLDR wake: pick one pending job, run it, drop a TLDR with actions"
group: ops
subgroup: wake
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "schedule: the side chat's TLDR cron fires (one cron per side chat, on only while that chat is being tested or the plan runs it); previous wake's TLDR has a paired OPS-LANE-RESPOND file or its absence is named"
pick_when: "always runs on its clock; inside the run it claims at most one CLAIMABLE instance whose role the lead's lanes map gives to this side chat"
do_not_pick_when: "the chat's previous TLDR is still unanswered by OPS-LANE-RESPOND for more than one wake (report MINIMAL naming the missing response, claim nothing)"
filter_tags: [ops, lane, wake, tldr]
side_chats: [builder, reviewer, condenser]
inputs: ["queue state plans/job_instances/ at fresh sha (OPS-INSTANCE-CREATE)", "lead lanes map job_types/lanes/lanes.<lead>.yaml", "the claimed instance's type file and its ready inputs", "previous TLDR + its response file in plans/hq/lane_tldr/<lane>/"]
output: "one claimed instance driven to SUBMITTED (or BLOCKED/KILLED with exact step + cause), committed; one TLDR file plans/hq/lane_tldr/<lane>/<stamp>.md with picked job, steps with stamps, checks, commit, findings and an ACTIONS list for the side-chat agent; the same text delivered to the side chat"
estimated_minutes: 5
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "the side chat's OPS-LANE-RESPOND reads the TLDR against git (claim, seal, commit at remote head, check exits) and the lead's sprint reads both; pass only if the TLDR names one real instance, every stamp/commit it cites exists, and every finding appears either as an action or as 'none'"
film_or_system: system
skills_to_load: []
standards_groups: [structure]
ab_role: none
ab_existing: record
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, report_file, lane, lead]
compartment: none
info_flow: "ops"
deliverables: [{"kind": "tldr", "path": "<report_file>", "check": "bash -c \"f=<report_file>; test -s \\$f && head -1 \\$f | grep -q '^\\[LANE TLDR · ' && grep -q '^picked: ' \\$f && grep -q '^commit: ' \\$f && grep -q '^actions:' \\$f\""}, {"kind": "instance", "path": "plans/job_instances/", "check": "bash -c \"i=\\$(sed -n 's/^picked: \\([^ ]*\\).*/\\1/p' <report_file>); test \\\"\\$i\\\" = none || python3 core/jobs/jobs.py show \\$i | grep -Eq 'lifecycle: (SUBMITTED|SEALED|BLOCKED|KILLED)'\""}]
git_schema: {}
written_by: Ravi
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
writer: Ravi
reviewer_writer: Noema
---
# OPS-LANE-TLDR — Side-chat TLDR wake (pick, run, report with actions)
Layer: WORKER (Hadi 23:06: compartmentalise; worker does the job, side-chat agent decides and communicates, lead on top). The worker does only what needs the job's hands: pick, execute, seal, commit the instance, write TLDR + session log. It never posts to team channels, HQ, inbox notes or dashboards, never reviews its own output, never decides reruns or routing: those go in `actions:` for the side-chat agent (OPS-LANE-RESPOND). Map: job_types/lanes/RESPONSIBILITIES.md.
Why (Hadi 2026-12-15 22:55): in production, leads only mint pending jobs; a TLDR job in each side chat wakes, picks one, executes it and drops its TLDR, which wakes the side-chat agent; the agent always responds (OPS-LANE-RESPOND). TLDR and response are always paired. Testing must run this exact path, never a hand-sent handoff.
## 1. Start
Stamp start (NY clock). Fetch fresh `muse/sz-jobs`. Read the previous TLDR in plans/hq/lane_tldr/<lane>/ and its `-resp` file; missing response for more than one wake = MINIMAL report naming it, claim nothing.
## 2. Context
Lead lanes map (role → side chats), instance front matter, its type file at type_version, its ready inputs at their pinned shas, standards groups the type names.
## 3. Steps
1. `python3 core/jobs/lane_wake.py --lane <lane> --worker <lane>-<HHMM> --claim` — finish own open instance first; exit 3 = nothing claimable: report `picked: none` with the reason (no CLAIMABLE instance for this lane's roles, or the map did not match) and stop. (~1 min)
2. Run the instance exactly as its type body says: its steps, stamps, deliverable checks with instance fills substituted. Never hand-edit a minted instance to make a check pass: a placeholder left unfilled, a wrong fill or a check that cannot run is a FINDING, the instance goes BLOCKED with the exact step and cause. (~2 min; the picked type sets its own estimate)
3. Seal SUBMITTED through the engine, commit through jobcommit with the instance row, read the commit back at remote head. (~1 min)
4. Write the TLDR file and deliver the same text: first line `[LANE TLDR · MINIMAL|STANDARD|FULL] <lane> <HHMM>`, then lines `picked: <instance_id> (<TYPE>@v<n>)` or `picked: none — <reason>`, `stamps: handoff-free; claimed <t> · submitted <t> · own <m> min · wall <m> min`, `checks: <k>/<n> exit 0`, `commit: <sha or queued id>`, `findings: <each, or none>`, and `actions:` followed by numbered actionable directions for the side-chat agent (e.g. "1. verify commit X landed at remote head", "2. route finding F to <TYPE> owner as a problem line"); `actions: none` only when there is nothing to do but review. (~1 min)
## 4. Done-check (deterministic)
Deliverable checks above exit 0; the instance named is in SUBMITTED/SEALED/BLOCKED/KILLED with claimed_by starting with the lane; no instance file changed outside the engine's fields.
## 5. Report + git stamp
Trailers Job-Type:OPS-LANE-TLDR@v2 Lifecycle:SUBMITTED Own-Minutes Schema-Version:1. The TLDR file is committed in the same jobcommit as the instance seal.
## 6. Failure
A checker refusal is fixed once only if the fault is in the run itself; a fault in the type or the mint is a finding, never patched. Kill at 20 min: never merge partial, name step + cause. Killed twice → ESCALATED to the lead.
