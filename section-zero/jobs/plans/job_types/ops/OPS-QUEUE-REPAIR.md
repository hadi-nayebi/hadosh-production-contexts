---
type_id: OPS-QUEUE-REPAIR
title: "Diagnose and repair one stuck queue state"
group: ops
subgroup: queue
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ops", "queue", "repair"]
ready_when: "OPS-DISPATCH or the commit queue produced stuck evidence for one named instance: claimed past kill_at, a dependency cycle, an orphan, or a refused commit, with the instance path, its sha and the queue-log path pinned at mint"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "the state is merely slow inside its bucket (claim-time evidence check refuses); the repair would edit an identity field after claim (kill/reactivate or a -R instead); no evidence kind named"
inputs: ["stuck instance file @sha (path pinned at mint)", "queue log @path pinned at mint", "lifecycle + kill buckets from plans/core/jobs/jobs.py OK_NEXT/BUCKETS (the one named source, imported by ops_checks, never copied)"]
output: "one repair record (instance, evidence-kind, stuck-step, cause, change, exactly one state-after from the full lifecycle, held_on when HELD) plus the repaired instance file itself; never a rerun unchanged"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "ops_checks queue-repair re-reads the repaired instance and its before-copy: state equals state-after, transition legal, no identity field changed; a non-maker confirms the cause against the queue log"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.instance", "source=[stuck instance file @sha, queue log @path, evidence kind, kill_at or refused-commit ref]", "target_files=[plans/job_instances/<instance_id>.md, <stuck_instance_file>, plans/hq/plan/<instance_id>-repair.md, plans/hq/<own_inbox>/<instance_id>-submit.md]", "target_paths=[] and may_create_paths=[] (markdown only, no JSON compartment written)", "resolve={stuck_instance_file, stuck_instance_id, stuck_instance_before=<before-copy path pinned at mint>, evidence_kind, queue_log, own_inbox}"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/plan/<instance_id>-repair.md", "check": "python3 plans/core/jobs/ops_checks.py queue-repair plans/hq/plan/<instance_id>-repair.md --instance <stuck_instance_file> --before <stuck_instance_before> --instance-id <stuck_instance_id>"}, {"kind": "hq_note", "path": "plans/hq/<own_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py note plans/hq/<own_inbox>/<instance_id>-submit.md --instance <instance_id> --contains <stuck_instance_id>"}]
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

# OPS-QUEUE-REPAIR — Diagnose and repair one stuck queue state

## 1. Start
Diagnose before touching: exact step, exact cause, from the stamps. A bigger limit only when real work was running at the cutoff. Lifecycle states and kill buckets come from jobs.py OK_NEXT/BUCKETS via ops_checks; no second copy of the lifecycle exists in this type.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the stuck instance file and its before-copy at the pinned sha
2. the queue log at the pinned path; the evidence kind (past-kill, dependency-cycle, orphan, refused-commit)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Claim-time evidence gate: confirm the pinned evidence (claimed_at past kill_at, cycle members, orphan parent, or refused commit ref in the queue log); merely slow inside its bucket refuses here (2 min).
3. Reconstruct the timeline from stamps; name the stuck step, cause and evidence kind in the record (3 min).
4. Apply the smallest change that removes the cause by editing the stuck instance file (it is in target_files): lifecycle, held_on or dependencies only, never an identity field; partial work is never merged (2 min).
5. Write the repair record with exactly one state-after from the full lifecycle (held_on naming the exact input when HELD); run ops_checks queue-repair, which re-reads the instance proving state equals state-after and no identity field changed vs the before-copy (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (own job file, repaired instance file, repair record, submit note); markdown only, so `target_paths` and `may_create_paths` stay empty and any JSON in the diff refuses.
- record carries instance, evidence-kind, stuck-step, cause, change, queue-log and exactly one state-after; whitespace-only or rerun-unchanged refused by ops_checks
- repaired instance lifecycle equals state-after on re-read; transition legal in jobs.py OK_NEXT (or a documented reactivation to CLAIMABLE); HELD carries matching held_on
- no identity field changed vs the before-copy; partial work never merged

## 5. Report + git stamp
Subject: `<instance_id> queue repaired`
Trailers: `Job-Type: OPS-QUEUE-REPAIR@v2` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Cause is in the type, not the instance: escalate to a type fix with the evidence; never patch instances one by one.
