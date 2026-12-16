---
type_id: OPS-LANE-RESPOND
title: "Side-chat agent reviews every job its TLDR job did, acts, and communicates"
group: ops
subgroup: wake
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: reviewer
default_lane: reviewer
ready_when: "an OPS-LANE-TLDR report was delivered into this side chat (the delivery wakes the agent); its TLDR file exists in plans/hq/lane_tldr/<lane>/"
pick_when: "every TLDR, no exceptions: TLDR and response are always paired"
do_not_pick_when: "never skipped; if the TLDR is unreadable the response says so and that is the finding"
filter_tags: [ops, lane, respond, tldr]
side_chats: [builder, reviewer, condenser]
inputs: ["the delivered TLDR text and its file (OPS-LANE-TLDR)", "fresh muse/sz-jobs head", "the picked instance folder and its type file"]
output: "one response file plans/hq/lane_tldr/<lane>/<stamp>-resp.md: verification of the TLDR against git, each action done (with commit) or routed (with destination), each finding routed to the owning type or a plan job; the same text posted in the side chat with a voice note"
estimated_minutes: 4
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: "the lead's sprint reads the TLDR + response pair against git; pass only if every action in the TLDR has a matching done/routed line and every cited commit exists at remote head"
film_or_system: system
skills_to_load: []
standards_groups: [structure]
ab_role: none
ab_existing: record
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, tldr_file, response_file, lane]
compartment: none
info_flow: "review"
deliverables: [{"kind": "response", "path": "<response_file>", "check": "bash -c \"r=<response_file>; t=<tldr_file>; test -s \\$r && head -1 \\$r | grep -q '^\\[LANE RESPONSE\\] ' && grep -q '^decision: ' \\$r && grep -q \\\"^re: \\$(basename \\$t .md)\\\" \\$r && n=\\$(sed -n '/^actions:/,\\$p' \\$t | grep -cE '^[0-9]+\\. '); m=\\$(grep -cE '^a[0-9]+: (done|routed) ' \\$r); test \\$m -ge \\$n\""}]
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
# OPS-LANE-RESPOND — Side-chat agent reviews, decides, communicates
Layer: SIDE-CHAT AGENT (Hadi 23:06). Every done job automatically pairs with this review. The agent is a different session from the worker that ran the job, so it is the job's first, same-team review; the other lead's cross-review stays the star gate. The agent owns: verifying the TLDR against git, reviewing the output against its input and type, the decision on the run (accept / BLOCKED needs fix / rerun with a named change), every team communication about the run (team_ravi end-of-run post, HQ pointer, lane log), and routing findings to owners. It never mints jobs, writes lead inbox notes, records stars or talks to Hadi directly: those are the lead's. Map: job_types/lanes/RESPONSIBILITIES.md.
Why (Hadi 2026-12-15 22:55): the side-chat agent has a responsibility when its TLDR job drops a report: it wakes, does the actions the TLDR lists, investigates, and responds. A TLDR with no response is a fault.
## 1. Start
The TLDR delivery wakes the agent. Stamp start. Read the TLDR text and its file; fetch fresh `muse/sz-jobs`.
## 2. Context
The picked instance folder, its type file at type_version, its deliverables and seals, the previous response in this lane.
## 3. Steps
1. Verify the TLDR against git: the instance's lifecycle and claimed_by, every cited commit at remote head (queued ≠ landed), rerun its deliverable checks. A claim that does not hold is the first finding. (~1 min)
2. Review the job's output (not just the TLDR): read it against its input at the pinned sha and against the type's steps; every place the output does not follow the type, or the session log shows a SKIP/shortcut/hand-patch, is a finding. Decide: `decision: accept` | `decision: blocked — <fix needed, owner>` | `decision: rerun — <what changes>`. (~2 min)
3. Do every numbered action the TLDR lists, in order; each ends `done <commit>` or `routed <destination>` (owning type's `_later/` or problem line, plan job, lead inbox via the lead). Never hand-patch the instance or the type: defects go to their owner. (~2 min)
3b. Manage the flow (Hadi 23:26): if decision is blocked/rerun because the output failed review, run `python3 plans/core/jobs/jobs.py review <instance_id> <lane>-agent reject "<evidence>"` so the engine mints `<instance_id>-R` back into the pending list (never hand-copy). If lane_wake reported KILLED, or the worker died or left an instance CLAIMED/RUNNING past its kill time, diagnose the step from its session log and run `jobs.py reactivate <id> "<what changed>"`; never reactivate unchanged; a second kill escalates to the lead. (~2 min)
4. Communicate: post the run to the team channel (`python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run ...`) and the HQ pointer to the lead (`python3 plans/context/hq_append.py append <msg.json>` into hq/HQ.json: lane, tldr stem, decision, -R or reactivation ids); this is the side chat's job, never the worker's. (~1 min)
5. Write the response file and post the same text in the side chat: first line `[LANE RESPONSE] <lane> <HHMM>`, `re: <tldr file stem>`, `verified: <what held / what did not>`, `review: <findings on the output>`, `decision: <accept|blocked|rerun>`, one line per action `a<k>: done <commit>` or `a<k>: routed <where>`, `findings routed: <each with destination, or none>`, plus a voice note. Commit it with jobcommit. (~1 min)
## 4. Done-check (deterministic)
Deliverable check exits 0: response names the TLDR, and has at least as many done/routed lines as the TLDR has numbered actions.
## 5. Report + git stamp
Trailers Job-Type:OPS-LANE-RESPOND@v3 Lifecycle:SUBMITTED Own-Minutes Schema-Version:1.
## 6. Failure
Cannot verify (git unreachable) → response says which check could not run; never silent. Kill at 10 min.
