---
type_id: OPS-CONDENSE
title: "Condense finished work into lessons, standards and type fixes"
group: ops
subgroup: condense
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: condenser
side_chats: ["condenser"]
filter_tags: ["ops", "condense", "lessons"]
ready_when: "instances reached DONE (never CONDENSED, already covered) since the pinned watermark <prior OPS-CONDENSE instance>@<sha> resolving in plans/job_instances, or a Hadi ruling landed in the pinned ruling source that no standard carries yet"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "nothing finished since the watermark and no new ruling; the lesson would restate an existing one (add the Applied-by row instead)"
inputs: ["DONE instance ids since the watermark, pinned at mint, in plans/job_instances/", "Hadi rulings source @path+sha pinned at mint", "lessons board @path and standards file @path, both resolved at mint and in target_files"]
output: "condensed record: watermark, per-type minutes re-derived from the DONE instances, lessons with Applied-by rows in the board, rulings carried by a named standard or listed owed, type fixes and REV-GATE-BUILD mints as named instances with owners"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "ops_checks condense resolves watermark to a DONE/CONDENSED OPS-CONDENSE instance at sha, refuses CONDENSED done-ids, duplicate lesson ids, Applied-by rows naming nobody, owed-only records, metadata standard ids and reused fix instances; re-derives minutes, lesson Applied-by named, carried-by equal to a standards-collection id or owed, distinct minted fix instances with owner roles; non-maker checks one lesson row"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["source=[watermark=<last_condense_id>@<sha>, DONE instance ids @sha, rulings source @path+sha]", "target_files=[plans/job_instances/<instance_id>.md, plans/hq/plan/<instance_id>-condense.md, <lessons_board>, <standards_file>, plans/hq/<own_inbox>/<instance_id>-submit.md]", "target_paths=[] and may_create_paths=[] (record and board are markdown; standards edits stay inside the named standards file)", "resolve={watermark, done_instance_ids, lessons_board, standards_file, own_inbox}"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/plan/<instance_id>-condense.md", "check": "python3 plans/core/jobs/ops_checks.py condense plans/hq/plan/<instance_id>-condense.md --instances-dir plans/job_instances --done-ids <done_instance_ids> --lessons-board <lessons_board> --standards <standards_file> --watermark <watermark>"}, {"kind": "hq_note", "path": "plans/hq/<own_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py note plans/hq/<own_inbox>/<instance_id>-submit.md --instance <instance_id> --contains <watermark>"}]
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

# OPS-CONDENSE — Condense finished work into lessons, standards and type fixes

## 1. Start
What we consolidate stays consolidated: a ruling that lives only in chat is a ruling we will break. The watermark pins the window so two condense instances never cover it twice; minutes are re-derived from the DONE instances, never self-reported into the record.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the DONE instances since the pinned watermark and their own/estimated minutes
2. the lessons board and standards file named in target_files; the pinned ruling source

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Collect the pinned DONE instances (CONDENSED excluded, watermark resolves to prior OPS-CONDENSE instance); compute minutes vs estimate per type from their front matter (2 min).
3. Write lessons with Applied-by rows in the lessons board table (board is in target_files), each lesson line citing the DONE instance or ruling it came from, and fold rulings into the named standards file under a real standard id, or list each ruling owed (3 min).
4. Mint each named type fix and any REV-GATE-BUILD as an instance with an owner role; write the record (watermark, minutes rows, lesson/ruling/type-fix/gate-build lines) (2 min).
5. Run ops_checks condense: minutes re-derived, Applied-by rows present, standards carry the rulings, fix instances minted (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (own job file, condense record, lessons board, standards file, submit note); `target_paths` and `may_create_paths` empty.
- minutes rows cover exactly the DONE types in the window and equal the re-derived own/estimate/count; invented minutes and duplicate done-ids refused ; watermark resolves, CONDENSED excluded, lesson ids unique, Applied-by names who, at least one lesson/fix line, standard ids from standards collection only, distinct fix instances
- every new lesson id has its Applied-by row in the board table, not an inbox list, and cites a DONE instance from the window or a ruling in the record
- every ruling carried by a standard id equal to one parsed from the standards file (substring refuses) or listed owed; type fixes and REV-GATE-BUILD are minted instances with owner roles

## 5. Report + git stamp
Subject: `<instance_id> work condensed`
Trailers: `Job-Type: OPS-CONDENSE@v4` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A mistake class recurred: condense is not the fix; mint REV-GATE-BUILD for it and name it in the record as a gate-build line.
