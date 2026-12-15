---
type_id: UNIT-STAMP80
title: "Show Hadi one live unit at an honest 80 and record his stamp in the unit file"
group: json
subgroup: hadi-gate
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["json", "unit", "hadi", "checkpoint"]
ready_when: "the newest UNIT-SCORE on the live sha is 80 or more AND the previous unit in story order has approval stage 80 or more"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "score below 80; previous unit unstamped; this sha already stamped"
inputs: ["live unit at sha", "json_score_<sha>.md", "Hadi's previous notes on this unit"]
output: "Hadi's score and verdict on the exact live sha recorded in /unit/approval (stage 80, sha, score, hadi_ref); his exact words saved as a feedback file"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/jobs/json_checks.py eq <unit file> /unit/approval/sha <sha> exits 0 and the review commit carries Hadi-Ref; the score in the file equals the one in his message"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "audio", "visual", "structure"]
instance_fill: ["scope.unit", "source=[unit file @sha, json_score_<sha>.md]", "target_files=[<unit file>, <unit_dir>/HADI_FEEDBACK_<time>.md]", "target_paths=[/unit/approval]", "may_create_paths=[/unit/approval/*]", "resolve={unit file, unit_dir, sha, time, lead inbox}"]
info_flow: "review"
compartment: unit
deliverables: [{"kind": "json_path", "path": "<unit file>#/unit/approval/stage", "check": "python3 plans/core/jobs/json_checks.py eq <unit file> /unit/approval/stage 80"}, {"kind": "json_path", "path": "<unit file>#/unit/approval/sha", "check": "python3 plans/core/jobs/json_checks.py eq <unit file> /unit/approval/sha <sha>"}, {"kind": "json_path", "path": "<unit file>#/unit/approval/hadi_ref", "check": "python3 plans/core/jobs/json_checks.py len <unit file> /unit/approval/hadi_ref --min 1"}, {"kind": "file", "path": "<unit_dir>/HADI_FEEDBACK_<time>.md", "check": "test -s <unit_dir>/HADI_FEEDBACK_<time>.md"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-review.md", "check": "test -f plans/hq/<lead inbox>/<instance_id>-review.md"}]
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

# UNIT-STAMP80 — Show Hadi one live unit at an honest 80 and record his stamp in the unit file

## 1. Start
Only a lead runs this. Hadi watches the live link, never a clip. The approval lives in the unit file because if it is not in the JSON it does not exist. Nothing waits idle meanwhile.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. json_score_<sha>.md (score, gaps)
2. Hadi's previous notes on this unit
3. the live link at the sha

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Send the live link with a voice note: score, what changed, at most two questions (3 min).
3. When Hadi answers, write /unit/approval {stage 80, sha, score, hadi_ref} (2 min).
4. Save his exact words as the feedback file; one line per item (3 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- /unit/approval names stage 80, the sha, his score and message id
- feedback file holds his exact words
- review commit carries Hadi-Ref

## 5. Report + git stamp
Subject: `<instance_id> Hadi stamp unit JSON`
Trailers: `Job-Type: UNIT-STAMP80@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Hadi scores below 80: no approval written; one UNIT-APPLY per feedback item, then a new UNIT-SCORE on the new sha.
