---
type_id: OPS-LIAISON-SWEEP
title: "Noema liaison sweep (measure and list; OPS-COMMS answers, OPS-INFRA-REPAIR repairs)"
group: ops
subgroup: comms
version: 7
ab_role: none
ab_existing: record
status: draft-for-review
kind: atomic
children: []
owner: lane
role: condenser
default_lane: condenser
ready_when: "schedule: every N min (lead cron, N in instance objective); liaison_check.py built (selftest 9/9) and wired as deliverable 3, lag proof is deterministic, no HELD"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [ops, comms, liaison]
side_chats: [condenser, lead]
inputs: ["plans/hq/inbox_ravi/ and plans/hq/inbox_noema/ at sha", "team briefs at sha", "last sweep stamp"]
output: "sweep JSON: per-channel oldest unanswered note id + lag_minutes, open questions (note id, asker, owed, owner), minted OPS-COMMS/OPS-INFRA-REPAIR rows; relay silence recorded as no-relay, never fault"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "reviewer reads deliverable 3 liaison_check.py output (lag recomputed from git log per channel); pass only if exit 0 and no duplicate note id"
film_or_system: system
skills_to_load: []
standards_groups: [structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, sweep_file, channels, lead_inbox, sweep_stamp, repo_root (local git repo root the sweep channels live in, for liaison_check)]
compartment: none
info_flow: "ops"
deliverables: [{"kind": "sweep", "path": "<sweep_file>", "check": "jq -e --argjson want '<channels>' '([.channels[].channel]|sort)==($want|sort) and (.channels|all(.[];(.lag_minutes|type==\"number\" and .>=0) and ((.oldest_unanswered==null and .lag_minutes==0) or (.oldest_unanswered|type==\"string\" and length>0)) and (.open_questions|type==\"array\") and (.minted_rows|type==\"array\"))) and ([.channels[].open_questions[].note_id]|length)==([.channels[].open_questions[].note_id]|unique|length) and ([.channels[].minted_rows[]]|length)==(([.channels[].open_questions[]]|length)+([.channels[].faults[]?]|length))' <sweep_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --contains result && grep -Eq '^result: ([^ ]+ ){4,}[^ ]+' plans/hq/<lead_inbox>/<instance_id>-submit.md"}, {"kind": "lag_proof", "path": "<sweep_file>", "check": "python3 plans/core/jobs/liaison_check.py sweep <sweep_file> --repo <repo_root>"}]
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
# OPS-LIAISON-SWEEP — Noema liaison sweep (measure and list; OPS-COMMS answers, OPS-INFRA-REPAIR repairs)
## 1. Start
Noema liaison sweep (measure and list; OPS-COMMS answers, OPS-INFRA-REPAIR repairs). Ready when: schedule: every N min (lead cron, N in instance objective). Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; channel files at sha; last sweep stamp; standards [structure]; template/lifecycle. Email is paused — never a swept channel. A/B (Hadi 2026-12-15 21:07, AB_MODEL row): ab_role none, ab_existing record — operations only, never touches film data, a variant fork changes nothing in the sweep.
## 3. Steps
1. Claim via python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>; target_files = [<sweep_file>, <sweep_stamp>, plans/job_instances/<instance_id>.md, hq note] (exactly the files steps 4-5 write; minted instance files are NOT written by this type). (~1 min)
2. Read channel files since last sweep stamp at <sweep_stamp> (plans/hq/liaison-stamp.json: {last_sweep_at, head_sha}); unanswered = a note with no later reply note referencing its note_id. (~2 min)
3. Per channel compute lag_minutes = now minus commit time of oldest unanswered note; list open questions (note_id, asker, owed, owner); record no-relay neutrally. (~3 min)
4. Record one mint request per open question (OPS-COMMS) and per transport fault (OPS-INFRA-REPAIR), dedupe by note_id, in minted_rows[] as {type,note_id,trigger_ref:<instance_id>}; minting itself is handed to OPS-INSTANCE-CREATE with trigger_ref=<instance_id> (its instance files land in its own target_files, never this sweep commit); record oldest_unanswered note id per channel; update <sweep_stamp>. Sweep never answers, repairs, or writes instance files itself. (~2 min)
5. Run checks including deliverable 3 liaison_check.py sweep <sweep_file> --repo <repo_root> (exit 3 = lag wrong, fix the sweep, never seal), seal, read back <sweep_file> at remote head (git show FETCH_HEAD:<sweep_file>), hq note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- every channel in <channels> present with numeric lag_minutes >=0; open-question note_ids unique; no email channel; mint requests named with trigger_ref, stamp inside target_files, no instance file written by this type. Lag proof is deliverable 3: liaison_check.py sweep recomputes every channel lag from git log and refuses an understated lag; a wrong lag never seals.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:OPS-LIAISON-SWEEP@v7 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
