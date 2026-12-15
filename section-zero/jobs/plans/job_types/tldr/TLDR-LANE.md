---
type_id: TLDR-LANE
title: "Side-chat lane wake: pick, do and seal the next job"
group: tldr
subgroup: lane-wake
version: 1
status: draft-for-review
kind: composite
children: ["<the claimed instance>"]
owner: lane
default_lane: <lane>
side_chats: ["context", "learning", "reviews", "teamwork", "dispatcher", "dashboard", "storage"]
filter_tags: ["tldr", "lane", "consume", "scheduled"]
ready_when: "schedule per lane (default every 15 min) while lanes run"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "FOCUS.md says LANES PAUSED"
inputs: ["lane name", "plans/job_instances (CLAIMABLE for this lane)", "lane overlay plans/job_types/lanes/<lane>.md"]
output: "one instance moved CLAIMED → SUBMITTED (or a review verdict), sealed, plus a lane report [TLDR · <Lane> · tier] + [<Lane> → TLDR]"
estimated_minutes: 3
size_bucket: 5
kill_at_minutes: 10
reviewer: "non-maker"
review_method: "Ravi-main reads the lane report and lifecycle numbers each orchestrator wake; report_watch flags silent or identical lane reports"
film_or_system: system
standards_groups: [structure]
skills_to_load: []
instance_fill: ["scope: lane", "target_files=[the claimed instance's files]", "source=[claimed instance @sha]"]
deliverables: [{kind: file, path: "plans/job_instances/<claimed_instance_id>.md", check: "grep -Eq 'lifecycle: (SUBMITTED|IN REVIEW|DONE)' plans/job_instances/<claimed_instance_id>.md"}, {kind: hq_note, path: "plans/hq/<lead_inbox>/<instance_id>-submit.md", check: "test -f plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# TLDR-LANE — Side-chat lane wake: pick, do and seal the next job

## 1. Start
Wake for one lane. Own wake work is ~3 min; the claimed job's minutes belong to that job (execution, not tree). One job per wake unless it finishes well inside its bucket.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. plans/hq/FOCUS.md pause line
2. lane overlay plans/job_types/lanes/<lane>.md (lane-specific rules injected with the job)
3. nothing else until a job is claimed — the injection carries its own context list

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Run `python3 plans/core/jobs/lane_wake.py --lane <lane> --worker <lane>-<HHMM> --claim` (1 min). Exit 3 = nothing claimable → review one SUBMITTED instance of another lane instead (non-maker).
3. Follow the printed injection exactly: objective, targets, kill time, type steps (the job's own minutes).
4. Check: `python3 plans/core/jobs/jobs.py check <id> --changed <files> --before-dir <head> --after-dir <work>` → CHECK PASS (1 min).
5. Seal: `jobs.py seal <id> --output <path>` → commit with the printed stamp → readback at remote head.
6. Report (1 min): [TLDR · <Lane> · tier] instance, state, own minutes vs bucket, lane queue left; [<Lane> → TLDR] what I did and anything for the lead.
7. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- exactly one instance changed state by this wake (or one review verdict recorded)
- jobs.py check exit 0 before seal
- lane report present in history

## 5. Report + git stamp
Subject: `<instance_id> <lane> wake <HH:MM>: <instance> → SUBMITTED`
Trailers: `Job-Type: TLDR-LANE@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 10 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
