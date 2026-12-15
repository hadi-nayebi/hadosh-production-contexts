---
type_id: UNIT-JSON
title: "Carry one unit's JSON from final PDF to Hadi's 100"
group: json
subgroup: unit-readiness
version: 2
status: draft-for-review
kind: composite
children: ["UNIT-FILL-PDF", "SCENE-CREATE", "SCENE-FILL", "BEAT-TEXT-FILL", "BEAT-AUDIO-LINK", "UNIT-AUDIO-FEEL", "BEAT-VISUAL-ADD", "BEAT-CHOREO-ADD", "UNIT-TRANSITION", "UNIT-SYNC-PDF", "JSON-CHECK", "UNIT-SCORE", "UNIT-STAMP80", "UNIT-APPLY", "UNIT-AUDIO-POLISH", "UNIT-FINAL100"]
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["json", "unit", "composite", "pdf-approved"]
ready_when: "the unit's PDF is stamped final (PDF-FINAL100 DONE for this unit) AND the unit file exists with beats[] (UNIT-CREATE and BEAT-CREATE DONE)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "unit PDF not stamped final; a UNIT-JSON for this unit already open; unit already at approval stage 100"
inputs: ["unit file @sha", "the unit's final PDF @sha", "asset registry", "video + unit standards{}"]
output: "child instances minted in dependency order for this unit, each naming its exact input. Close order is explicit: UNIT-FINAL100 is the terminal child and the ONLY writer of /unit/approval/stage 100; this parent writes nothing to the unit file and closes only after UNIT-FINAL100 is DONE, by reading (never writing) stage 100"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/jobs/jobs.py children <instance_id> --all-done exits 0 and the unit approval stage is 100; the reviewer checks every child's review commit names a non-maker"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "audio", "visual", "structure"]
instance_fill: ["scope.unit", "source=[final PDF @sha, unit file @sha]", "target_files=[plans/job_instances/]", "resolve={video config, unit file, lead inbox}"]
info_flow: "assets+PDF->JSON"
compartment: unit
deliverables: [{"kind": "file", "path": "plans/job_instances/", "check": "python3 plans/core/jobs/jobs.py children <instance_id> --all-done"}, {"kind": "json_path", "path": "<unit_file>#/unit/approval/stage", "check": "python3 plans/core/jobs/json_checks.py eq <unit_file> /unit/approval/stage 100"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -f plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# UNIT-JSON — Carry one unit's JSON from final PDF to Hadi's 100

## 1. Start
Own minutes cover only minting and closing; the work is in the children. One open UNIT-JSON per unit.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the unit's final PDF and its unit standards
2. plans/job_types/json/ (child types and their ready_when)
3. open instances for this unit (jobs.py list --unit)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Mint the readiness children (fill-pdf, scenes, text, audio link, feel) with exact inputs (3 min).
3. As each lands, readiness mints the next layer (visuals, choreo, transition, sync, check, score, stamp80, apply, polish) — verify none is missing (2 min).
4. Mint UNIT-FINAL100 last, ready only when every other child is DONE; it is the terminal child and alone writes /unit/approval stage 100 (1 min).
5. Close only after UNIT-FINAL100 is DONE: run children --all-done, then read stage 100; the parent never writes approval, so the close cannot depend on itself (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- every child DONE, UNIT-FINAL100 last
- unit approval stage 100 written by UNIT-FINAL100 with Hadi-Ref, read (not written) by this parent
- no child minted before its input existed

## 5. Report + git stamp
Subject: `<instance_id> unit JSON complete`
Trailers: `Job-Type: UNIT-JSON@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A child ESCALATED: the composite holds, naming that child; it never closes around a hole.
