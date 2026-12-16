---
type_id: OPS-LANE-RESPOND
title: "Side-chat agent's response to every TLDR its TLDR job drops"
group: ops
subgroup: wake
version: 1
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
deliverables: [{"kind": "response", "path": "<response_file>", "check": "bash -c \"r=<response_file>; t=<tldr_file>; test -s \\$r && head -1 \\$r | grep -q '^\\[LANE RESPONSE\\] ' && grep -q \\\"^re: \\$(basename \\$t .md)\\\" \\$r && n=\\$(sed -n '/^actions:/,\\$p' \\$t | grep -cE '^[0-9]+\\. '); m=\\$(grep -cE '^a[0-9]+: (done|routed) ' \\$r); test \\$m -ge \\$n\""}]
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
# OPS-LANE-RESPOND — Side-chat agent answers every TLDR
Why (Hadi 2026-12-15 22:55): the side-chat agent has a responsibility when its TLDR job drops a report: it wakes, does the actions the TLDR lists, investigates, and responds. A TLDR with no response is a fault.
## 1. Start
The TLDR delivery wakes the agent. Stamp start. Read the TLDR text and its file; fetch fresh `muse/sz-jobs`.
## 2. Context
The picked instance folder, its type file at type_version, its deliverables and seals, the previous response in this lane.
## 3. Steps
1. Verify the TLDR against git: the instance's lifecycle and claimed_by, every cited commit at remote head (queued ≠ landed), rerun its deliverable checks. A claim that does not hold is the first finding. (~1 min)
2. Do every numbered action the TLDR lists, in order; each ends `done <commit>` or `routed <destination>` (owning type's `_later/` or problem line, plan job, lead inbox via the lead). Never hand-patch the instance or the type: defects go to their owner. (~2 min)
3. Write the response file and post the same text in the side chat: first line `[LANE RESPONSE] <lane> <HHMM>`, `re: <tldr file stem>`, `verified: <what held / what did not>`, one line per action `a<k>: done <commit>` or `a<k>: routed <where>`, `findings routed: <each with destination, or none>`, plus a voice note. Commit it with jobcommit. (~1 min)
## 4. Done-check (deterministic)
Deliverable check exits 0: response names the TLDR, and has at least as many done/routed lines as the TLDR has numbered actions.
## 5. Report + git stamp
Trailers Job-Type:OPS-LANE-RESPOND@v1 Lifecycle:SUBMITTED Own-Minutes Schema-Version:1.
## 6. Failure
Cannot verify (git unreachable) → response says which check could not run; never silent. Kill at 10 min.
