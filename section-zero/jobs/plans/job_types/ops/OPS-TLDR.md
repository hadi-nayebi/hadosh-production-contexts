---
type_id: OPS-TLDR
title: "Lead TLDR wake contract (work block, report last)"
group: ops
subgroup: wake
version: 6
status: draft-for-review
kind: atomic
children: []
owner: main
role: lead
default_lane: lead
ready_when: "schedule: every 5 min (lead cron); previous run's queued commits landed at remote head"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [ops, lead, wake]
side_chats: [lead]
inputs: ["other lead inbox at sha (OPS-COMMS)", "review files (REV-*)", "queue state (OPS-INSTANCE-CREATE)", "approved plan files (OPS-PLAN-DAY/OPS-PLAN-HOUR)"]
output: "work items finished and committed with start/end activity stamps; report <=5 lines with [TLDR · TIER] prefix and audio path last"
estimated_minutes: 25
size_bucket: 30
kill_at_minutes: 60
reviewer: non-maker
review_method: "reviewer recomputes active/idle minutes from activity stamps and checks each claimed work item exists in git at remote head; pass only if active >=80% or queue was empty"
film_or_system: system
skills_to_load: []
standards_groups: [structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, activity_record, report_file, audio_file, prev_commits, lead_inbox]
compartment: none
info_flow: "ops"
deliverables: [{"kind": "activity", "path": "<activity_record>", "check": "jq -e '(.elapsed_minutes>0) and (.active_minutes>=0) and (.active_minutes<=.elapsed_minutes) and ((.active_minutes/.elapsed_minutes)>=0.8 or .queue_remaining==0) and (.items|length>0) and (.items|all(.[];(.started_at|test(\"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$\")) and (.ended_at|test(\"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$\")) and (.commit|test(\"^[0-9a-f]{40}$\")))) and (.audio==\"<audio_file>\")' <activity_record> && test -s <audio_file> && for c in $(jq -r '.items[].commit' <activity_record>); do git cat-file -e $c^{commit} && git merge-base --is-ancestor $c FETCH_HEAD || exit 1; done"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "bash -c 'head -n 1 <report_file> | grep -Eq ^[[]TLDR && head -n 1 <report_file> | grep -Eq \"MINIMAL|STANDARD|FULL\" && test $(wc -l < <report_file>) -le 5 && python3 plans/core/jobs/note_check.py plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result --words result:3'"}]
git_schema: {}
written_by: Noema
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
writer: Noema
reviewer_writer: Ravi
---
# OPS-TLDR — Lead TLDR wake contract (work block, report last)
## 1. Start
Lead TLDR wake contract (work block, report last). Ready when: schedule: every 5 min (lead cron); previous run's queued commits landed at remote head. HELD decision (lead/Hadi): retire OPS-TLDR for each lead's own TLDR set vs keep as shared contract; this version assumes keep-as-contract. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; other lead inbox, review files, queue and approved plan at sha; standards [structure]; template/lifecycle.
## 3. Steps
1. No claim race (one lead, one cron): write start stamp to <activity_record>; verify previous run's queued commits landed: `git fetch origin muse/sz-jobs` then for each sha in <prev_commits> `git merge-base --is-ancestor <sha> FETCH_HEAD`; any failure = previous commit not landed, name it in the report and re-land before new work (never claim it). target_files = [<activity_record>, <report_file>, hq note]. (~1 min)
2. Continuous work block >=20 min, loop until >=80% active or queue empty: answer other lead (OPS-COMMS), owner type fixes, deep reviews, claimable lane work — each item committed and stamped in <activity_record>. Ceremony (recounts, charts, acknowledgement) is not an item. (~22 min)
3. Report last, <=5 lines, [TLDR · TIER] prefix, active/idle minutes stated; audio via tts speak to the path recorded in <activity_record>; hq note header '# <instance_id>-submit', exact 'instance: <instance_id>' line and 'result: <three-plus words>' line (note_check.py proof); seal and read back at remote head. (~2 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- active_minutes/elapsed >= 0.8 unless queue_remaining==0; every item has start/end stamps and a commit; report carries [TLDR · TIER] prefix; audio path exists. Commit existence is proven in deliverable 1 (40-hex + cat-file + ancestor of FETCH_HEAD); audio file must exist non-empty at <audio_file>; jobs.py check stays a scope rule with resolved target_files, never a bare target placeholder.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:OPS-TLDR@v6 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 60 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
