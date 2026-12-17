---
type_id: OPS-CONDENSE
title: "Condense finished work into lessons, standards and type fixes"
group: ops
subgroup: condense
version: 8
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: condenser
side_chats: ["condenser"]
filter_tags: ["ops", "condense", "lessons"]
ready_when: "instances reached DONE exactly (never LANDED or CONDENSED) after the pinned watermark: either <prior OPS-CONDENSE instance>@<full sha256 of that instance file> resolving in plans/job_instances with a parseable non-future done_at, or genesis@<full sha256 of catalog bytes> while no DONE/CONDENSED OPS-CONDENSE exists yet (first condense; genesis reuse after a prior condense refuses, n-2293), or a Hadi ruling row landed in the pinned structured rulings source that no standard carries yet; catalog non-empty and every DONE type_id in it"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "nothing finished since the watermark and no new ruling; the lesson would restate an existing one (add the Applied-by row instead)"
inputs: ["DONE instance ids since the watermark, pinned at mint, in plans/job_instances/ (total join: only .md instance files with instance_id, no subdirectories)", "structured rulings source @path+sha pinned at mint (one 'ruling: <id> <text>' row per non-empty line, non-empty)", "lessons board @path, standards file @path and catalog plans/job_types/ASSIGNMENT.md, resolved at mint; board and standards in target_files"]
output: "condensed record with exact watermark/minutes/lesson/ruling/type-fix/gate-build key lines only: watermark bound to the prior instance file full sha, per-type minutes re-derived from catalog DONE instances with positive minutes and non-future done_at, lessons (no leading-zero ids, hyphen-safe DONE citations) with unique exact single-Applied-by board table rows carrying the lesson text and no heading/bold duplicate rows, rulings in exact grammar '<id> carried-by: <standard>' xor '<id> owed' with no extra words, resolving as structured source rows and carried by a named standard whose row text carries the ruling id or text as a word-boundary word sequence without negating it, type fixes and REV-GATE-BUILD mints as freshly minted catalog instances (parent_instance=this condense, current type_version, non-empty objective, source/target_files resolving to plans paths, claimed_by/claimed_at/maker_run/done_at empty, file basename its instance id) with owners bound and their files in target_files or mint-declared conditional_targets, instance file bound to this instance id and filename with board/standards/fix files matching target_files by exact path equality, plus an exact equals-form-key submit note carrying the record-bound lesson/ruling/fix counts"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "ops_checks condense binds the watermark full sha to the prior OPS-CONDENSE instance file bytes, refuses a non-total instances join (.MD/subdirectory/no-instance_id files), duplicate instance_id/board/standard rows and duplicate YAML keys at any level, extra record prose/unknown/capitalised keys, non-DONE, pre-watermark, future or non-catalog done-ids, non-positive minutes, duplicate minutes/ruling lines, substring or text-free Applied-by rows, ruling ids that are not structured source rows, empty rulings source, ruling lines outside the exact '<id> carried-by: <standard>' xor '<id> owed' grammar (second carried-by, not-owed, owed-banana, extra words), carried-by standards whose text carries neither ruling id nor text as a word-boundary word sequence or negates the ruling, leading-zero lesson ids, hyphen-unsafe lesson citations (D-1-extra for D-1), board rows with two Applied-by cells or heading/bold duplicate lesson rows, invented standard/catalog-type ids, flat/invented-group/extra-top-group/heading/duplicate-key standards, empty catalog, board/standards absent from target_files by exact path equality (bare-filename suffix refuses), instance-file instance_id/filename unbound to this instance, and fix instances that are cancelled/done/done-ids, owner-unbound, parent-unlinked, stale type_version, empty objective, banana source/target_files not resolving to plans paths, claimed_by/claimed_at/maker_run/done_at non-empty, fix filename not its instance id, or outside target_files+conditional_targets; the submit note (ops_checks note --condense-record --key-lines-only --note-name --exact-keys) carries only instance=/watermark=/lessons=/rulings=/fixes= equals-form lines exactly as the record (colon/spaced forms refuse) with --instance-file bound to the submit instance; non-maker checks one lesson row"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["source=[watermark=<last_condense_id>@<full sha256 of that instance file> or genesis@<full sha256 of catalog bytes> for the first condense, DONE instance ids @sha, structured rulings source @path+sha]", "target_files=[plans/job_instances/<instance_id>.md, plans/hq/plan/<instance_id>-condense.md, <lessons_board>, <standards_file>, plans/hq/<own_inbox>/<instance_id>-submit.md, plans/job_instances/<each pre-named minted type-fix/gate-build instance>.md] plus conditional_targets=[plans/job_instances/<instance_id>-fix-*.md, plans/job_instances/<instance_id>-gate-*.md] declared at mint so a fix minted during work enters the frozen set by pattern (or pre-name each fix id in the objective); the submit note is the seal/BLOCKED note, no other note file is written", "target_paths=[] and may_create_paths=[] (record and board are markdown; standards edits stay inside the named standards file)", "resolve={watermark, done_instance_ids, lessons_board, standards_file, rulings_source, own_inbox}"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/plan/<instance_id>-condense.md", "check": "python3 plans/core/jobs/ops_checks.py condense plans/hq/plan/<instance_id>-condense.md --instances-dir plans/job_instances --done-ids <done_instance_ids> --lessons-board <lessons_board> --standards <standards_file> --catalog plans/job_types/ASSIGNMENT.md --rulings <rulings_source> --instance <instance_id> --instance-file plans/job_instances/<instance_id>.md --watermark <watermark>"}, {"kind": "hq_note", "path": "plans/hq/<own_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py note plans/hq/<own_inbox>/<instance_id>-submit.md --instance <instance_id> --in-dir plans/hq/<own_inbox> --key-lines-only yes --note-name <instance_id>-submit.md --exact-keys instance,watermark,lessons,rulings,fixes --differs-from plans/hq/plan/<instance_id>-condense.md --condense-record plans/hq/plan/<instance_id>-condense.md --instance-file plans/job_instances/<instance_id>.md --contains instance=<instance_id>"}]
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
2. Collect the pinned DONE instances (DONE exactly, catalog type, positive minutes, dated after the watermark whose full sha binds to the prior instance file and not in the future; instances join total); compute minutes vs estimate per type from their front matter (2 min).
3. Write lessons with unique exact single-Applied-by board table rows (first cell the lesson id with no leading zeros, a text cell carrying the lesson text, Applied-by naming a role or catalog type, no heading/bold duplicate rows; board is in target_files by exact path), each lesson line citing the DONE instance hyphen-safely or a structured ruling row in the pinned rulings source, and fold rulings into the named standards file under a real standard id whose row text carries the ruling id or text as a word-boundary word sequence without negating it, recording each ruling exactly as '<id> carried-by: <standard>' xor '<id> owed' with no extra words (3 min).
4. Mint each named catalog type fix and any REV-GATE-BUILD as a freshly minted pre-work instance for this condense (PLANNED/PENDING/CLAIMABLE, never a done-id, parent_instance=<instance_id>, current type_version, non-empty objective, source/target_files resolving to plans paths, claimed_by/claimed_at/maker_run/done_at empty, file named <fix-instance>.md) with owner bound in its front matter and its file in target_files or the mint-declared conditional_targets pattern; write the exact-key record (watermark, minutes, lesson/ruling/type-fix/gate-build lines only, no duplicate lines, no prose) and the exact equals-form-key submit note with watermark/lessons/rulings/fixes counts (2 min).
5. Run ops_checks condense and note: minutes re-derived, Applied-by rows exact with lesson text, standards carry the rulings, fix instances freshly minted, submit counts bound to the record (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head; the submit note in target_files is the one-line seal note and no second lead-inbox note is written.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (own job file, condense record, lessons board, standards file, submit note, each minted fix/gate instance file; the submit note is the seal note and, on HELD, the BLOCKED note — no lead-inbox note outside target_files); `target_paths` and `may_create_paths` empty.
- minutes rows cover exactly the DONE types in the window and equal the re-derived own/estimate/count; invented, non-positive or non-catalog minutes, future/pre-watermark done_at, duplicate done-ids and duplicate minutes lines refused; watermark full sha binds to the prior instance file, done-ids DONE exactly, instances join total with duplicate instance_id/board/standard rows and duplicate YAML keys at any level refused; record carries exact key lines only, no prose or unknown keys
- every new lesson id (no leading zeros) has its unique exact single-Applied-by board table row carrying the lesson text and naming a role or catalog type, with no heading/bold duplicate row, and cites a DONE instance from the window hyphen-safely (D-1-extra is not D-1) or a structured ruling row in the pinned rulings source; duplicate lesson/ruling lines refused
- every ruling line is exactly '<id> carried-by: <standard>' xor '<id> owed' with no extra words (second carried-by, not-owed, owed-banana refuse), the id a structured source row, the standard id from the standards collection whose row text carries the ruling id or text as a word-boundary word sequence and does not negate it (known groups of {id} rows in strict JSON; invented/extra groups, flat numeric, headings, duplicate keys/ids refuse); type fixes and REV-GATE-BUILD are catalog types minted fresh for this condense (parent link, current type_version, non-empty objective, source/target_files resolving to plans paths, claimed_by/claimed_at/maker_run/done_at empty, file basename its instance id), owner bound, files inside target_files by exact path equality or conditional_targets; empty catalog, board/standards absent from target_files by exact path, and instance-file unbound to this instance id/filename refuse
- submit note <instance_id>-submit.md exact-key in own_inbox carrying only instance=/watermark=/lessons=/rulings=/fixes= equals-form lines exactly as the record (colon/spaced forms, extra result/banana keys and indented duplicates refuse), --instance-file bound to the submit instance

## 5. Report + git stamp
Subject: `<instance_id> work condensed`
Trailers: `Job-Type: OPS-CONDENSE@v7` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A mistake class recurred: condense is not the fix; mint REV-GATE-BUILD for it and name it in the record as a gate-build line.
