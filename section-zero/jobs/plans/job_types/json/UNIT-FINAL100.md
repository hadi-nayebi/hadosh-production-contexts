---
type_id: UNIT-FINAL100
title: "Bring a stamped unit to a real 99, record Hadi's 100 and lock the unit"
group: json
subgroup: hadi-gate
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["json", "unit", "hadi", "final", "lock"]
ready_when: "/unit/approval stage is 80 AND every UNIT-APPLY minted from his feedback is DONE AND UNIT-AUDIO-POLISH is DONE AND a UNIT-SCORE of 99 or more exists on the newest live sha"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "open apply or polish instances; no 99 score on the newest live sha; unit already at stage 100"
inputs: ["live unit at sha", "/unit/approval (stage 80)", "UNIT-APPLY reports", "json_score_<sha>.md at 99"]
output: "/unit/approval updated to stage 100 with the exact sha and Hadi's message id, locked true; after this only A/B types change the unit"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/jobs/json_checks.py eq <unit_file> /unit/approval/locked true exits 0 and the review commit carries Hadi-Ref"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "audio", "visual", "structure"]
instance_fill: ["scope.unit", "source=[unit file @sha, json_score_<sha>.md]", "target_files=[<unit_file>]", "target_paths=[/unit/approval]", "may_create_paths=[/unit/approval/*]", "resolve={video config, unit file, sha, lead inbox}"]
info_flow: "review"
compartment: unit
deliverables: [{"kind": "json_path", "path": "<unit_file>#/unit/approval/stage", "check": "python3 plans/core/jobs/json_checks.py eq <unit_file> /unit/approval/stage 100"}, {"kind": "json_path", "path": "<unit_file>#/unit/approval/sha", "check": "python3 plans/core/jobs/json_checks.py eq <unit_file> /unit/approval/sha <sha>"}, {"kind": "json_path", "path": "<unit_file>#/unit/approval/locked", "check": "python3 plans/core/jobs/json_checks.py eq <unit_file> /unit/approval/locked true"}, {"kind": "file", "path": "<unit_file>", "check": "python3 plans/core/compartments/check_all.py --config <video_config>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-review.md", "check": "test -f plans/hq/<lead_inbox>/<instance_id>-review.md"}]
hadi_verdict: true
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

# UNIT-FINAL100 — Bring a stamped unit to a real 99, record Hadi's 100 and lock the unit

## 1. Start
After his 80 and every note applied, show Hadi the real 99 on the live link for his last 1%. On his 100 the unit is locked: later changes enter only as A/B variants.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. /unit/approval and every Hadi feedback file for the unit
2. the 99 score file
3. UNIT-APPLY and UNIT-AUDIO-POLISH reports

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Send the live link with a voice note listing what changed from his notes (3 min).
3. On his 100: write /unit/approval {stage 100, sha, hadi_ref, locked true} (2 min).
4. Run check_all and fire readiness so the next unit's stamp and live promotion can proceed (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- /unit/approval: stage 100, the exact sha, Hadi message id, locked true
- check_all exits 0
- review commit carries Hadi-Ref

## 5. Report + git stamp
Subject: `<instance_id> Hadi final unit JSON`
Trailers: `Job-Type: UNIT-FINAL100@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Hadi below 100: stays at stage 80; UNIT-APPLY per new item.
- Lock is recorded now; commit_check refusing non-A/B writes to a locked unit is owed work (Ravi), not yet enforced.
