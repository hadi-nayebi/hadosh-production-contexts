---
type_id: OPS-CONDENSE
title: "Condense finished work into lessons, standards and type fixes"
group: ops
subgroup: condense
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: condenser
side_chats: ["condenser"]
filter_tags: ["ops", "condense", "lessons"]
ready_when: "instances reached DONE exactly (never LANDED or CONDENSED) after the pinned watermark <prior OPS-CONDENSE instance>@<sha256 prefix of that instance file> resolving in plans/job_instances with a parseable done_at, or a Hadi ruling landed in the pinned ruling source that no standard carries yet"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "nothing finished since the watermark and no new ruling; the lesson would restate an existing one (add the Applied-by row instead)"
inputs: ["DONE instance ids since the watermark, pinned at mint, in plans/job_instances/", "Hadi rulings source @path+sha pinned at mint (ruling ids resolve there)", "lessons board @path, standards file @path and catalog plans/job_types/ASSIGNMENT.md, resolved at mint; board and standards in target_files"]
output: "condensed record: watermark bound to the prior instance file sha, per-type minutes re-derived from the DONE instances, lessons with exact Applied-by board rows, rulings carried by a named standard or listed owed, type fixes and REV-GATE-BUILD mints as freshly minted catalog instances with owners bound to them and their files in target_files, plus a submit note carrying the record-bound lesson/ruling/fix counts"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "ops_checks condense binds the watermark sha to the prior OPS-CONDENSE instance file bytes, refuses duplicate instance_id files and duplicate front-matter keys, non-DONE or pre-watermark done-ids, negative minutes, duplicate minutes/ruling lines, substring Applied-by rows, invented ruling/standard/catalog-type ids, flat/invented-group/heading/duplicate-key standards, and fix instances that are cancelled/done/done-ids, owner-unbound or outside target_files; the submit note (ops_checks note --condense-record --key-lines-only) carries watermark/lessons/rulings/fixes exactly as the record; non-maker checks one lesson row"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["source=[watermark=<last_condense_id>@<sha256 prefix of that instance file>, DONE instance ids @sha, rulings source @path+sha]", "target_files=[plans/job_instances/<instance_id>.md, plans/hq/plan/<instance_id>-condense.md, <lessons_board>, <standards_file>, plans/hq/<own_inbox>/<instance_id>-submit.md, plans/job_instances/<each minted type-fix/gate-build instance>.md] (the submit note is the seal/BLOCKED note; no other note file is written)", "target_paths=[] and may_create_paths=[] (record and board are markdown; standards edits stay inside the named standards file)", "resolve={watermark, done_instance_ids, lessons_board, standards_file, rulings_source, own_inbox}"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/plan/<instance_id>-condense.md", "check": "python3 plans/core/jobs/ops_checks.py condense plans/hq/plan/<instance_id>-condense.md --instances-dir plans/job_instances --done-ids <done_instance_ids> --lessons-board <lessons_board> --standards <standards_file> --catalog plans/job_types/ASSIGNMENT.md --rulings <rulings_source> --instance-file plans/job_instances/<instance_id>.md --watermark <watermark>"}, {"kind": "hq_note", "path": "plans/hq/<own_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py note plans/hq/<own_inbox>/<instance_id>-submit.md --instance <instance_id> --in-dir plans/hq/<own_inbox> --key-lines-only yes --differs-from plans/hq/plan/<instance_id>-condense.md --condense-record plans/hq/plan/<instance_id>-condense.md --contains instance=<instance_id>"}]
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
2. Collect the pinned DONE instances (DONE exactly, dated after the watermark whose sha binds to the prior instance file); compute minutes vs estimate per type from their front matter, negative minutes refuse (2 min).
3. Write lessons with exact Applied-by board table rows (first cell the lesson id, Applied-by naming a role or catalog type; board is in target_files), each lesson line citing the DONE instance or a ruling resolving in the pinned ruling source, and fold rulings into the named standards file under a real standard id from the standards collection, or list each ruling owed (3 min).
4. Mint each named catalog type fix and any REV-GATE-BUILD as a freshly minted pre-work instance (PLANNED/PENDING/CLAIMABLE, never a done-id) with owner bound in its front matter and its file in target_files; write the record (watermark, minutes, lesson/ruling/type-fix/gate-build lines, no duplicate lines) and the key-lines-only submit note with watermark/lessons/rulings/fixes counts (2 min).
5. Run ops_checks condense and note: minutes re-derived, Applied-by rows exact, standards carry the rulings, fix instances minted, submit counts bound to the record (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (own job file, condense record, lessons board, standards file, submit note, each minted fix/gate instance file; the submit note is the seal note and, on HELD, the BLOCKED note — no lead-inbox note outside target_files); `target_paths` and `may_create_paths` empty.
- minutes rows cover exactly the DONE types in the window and equal the re-derived own/estimate/count; invented or negative minutes, duplicate done-ids and duplicate minutes lines refused; watermark sha binds to the prior instance file, done-ids DONE exactly and dated after it, duplicate instance_id files and duplicate front-matter keys refused
- every new lesson id has its exact Applied-by board table row naming a role or catalog type, and cites a DONE instance from the window or a ruling resolving in the pinned ruling source; duplicate lesson/ruling lines refused
- every ruling carried by a standard id from the standards collection (known groups of {id} rows in strict JSON; invented groups, flat numeric, headings, duplicate keys refuse) or listed owed; type fixes and REV-GATE-BUILD are catalog types minted fresh pre-work, owner bound, files inside target_files
- submit note key-lines-only in own_inbox carrying instance, watermark, lessons, rulings and fixes counts exactly as the record (gibberish token-only notes refuse)

## 5. Report + git stamp
Subject: `<instance_id> work condensed`
Trailers: `Job-Type: OPS-CONDENSE@v5` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A mistake class recurred: condense is not the fix; mint REV-GATE-BUILD for it and name it in the record as a gate-build line.
