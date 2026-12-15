---
type_id: OPS-PLAN-HOUR
title: "Plan the next hour of instances from the approved day plan"
group: ops
subgroup: plan
version: 9
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ops", "plan", "hour"]
ready_when: "OPS-PLAN-DAY is DONE with the Hadi yes recorded (day plan carries approved: true and the verdict ref; path, full sha and verdict ref pinned at mint) AND the queue state, queue manifest (full sha pinned at mint) and lane capacity file (full sha pinned) are readable"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "no approved day plan pinned (planning ahead of consent); the hour would plan instances the day plan slice does not name; a lane is mid-kill-diagnosis (diagnose first)"
inputs: ["approved day plan @full sha from OPS-PLAN-DAY (approved: true, hadi_verdict_ref pinned; rows carry id, type and hour)", "queue state: plans/job_instances/ plus a queue manifest of instance ids @full sha pinned at mint", "lane capacity file @full sha pinned at mint: per-lane capacity_min and review_reserve_min (both required, non-negative)", "catalog plans/job_types/ASSIGNMENT.md plus the type files it names (estimate = the type's estimated_minutes)", "structure standards{} (estimate cap 10 and dependency-first ordering are enforced by ops_checks, not prose)"]
output: "one hour plan JSON: hour slice, day_plan_sha, instances (id, type, lane, estimate_min, depends_on, day_plan_row) sized to pinned lane capacity with review reserve; nothing minted by this job"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "ops_checks plan-hour refuses: hour slice not YYYY-MM-DDTHH with real date/hour 00-23 (banana refuses), duplicate day-plan row ids (no last-row-wins shadowing), unapproved day plan or verdict-ref mismatch, prefix sha pins, rows without type or with hour unequal to the pinned slice, duplicate day_plan_row, planned ids already in the queue, lane differing from the catalog type default_lane, an instance listed before its planned dependency, underfill while a fitting approved row remains unplanned, missing/negative review_reserve_min or capacity, estimates unequal to the catalog type estimate, extra keys, dependency cycles, lane totals past capacity minus reserve, and anything minted vs the queue manifest; note lane_totals must equal the hour plan totals. Approval provenance is mint-asserted and reviewer-only: the checker compares the day plan verdict ref to the mint pin, it cannot prove Hadi said it — the non-maker verifies the verdict ref against Hadi's actual message and spot-checks one lane total. r5: strict JSON duplicate keys refuse in the hour plan, day plan, capacity file and the note hour-plan parse; planned depends_on includes every dependency the approved day-plan row declares, entries are distinct strings, and planned id is a string instance id with no path separators; the queue manifest sha pin is required and must match; hour_slice must be an hour that exists in America/New_York (spring-forward gap refuses); the note carries exactly one hour, day_plan_sha, blockers and lane_totals key line with no duplicate lane inside lane_totals, and blockers=none or exactly the unplannable approved row ids for the hour (type missing or not in the catalog, catalog estimate exceeds 10, lane has no pinned capacity, or dependencies unmet), so every approved row for the hour is planned or named. r6: the nothing-minted/already-queued scan is total over the instances dir (any extension or subdirectory file carrying an instance_id counts; only canonical top-level <instance_id>.md files pass, GHOST-9.MD, sub/GHOST-9.md and ghost-9.txt refuse); every approved day-plan row is shape-accounted (no id, capitalised ID, unknown top-level container, duplicate row depends_on and malformed start 09banana refuse in plan-hour and in the note blockers accounting); an all-unplannable hour seals blockers-only (empty instances only when approved rows exist for the hour, none is plannable, lane_totals=none and blockers name every such row); the submit note is exactly five key lines instance/hour/day_plan_sha/lane_totals/blockers, each once, exact lowercase key=value and nothing else, so capitalised duplicate keys, a result: FAILED line, gibberish and the instance only in negated prose refuse. r7: exact key sets for the day plan, each row, the capacity file and each lane (unknown containers in scalar or nested form, rows under watermarks, hyphenated variant keys depends-on/type-id, extra lane/estimate_min/result/banana keys, a second contradictory verdict ref, a day date disagreeing with row hours, row end not after start and capitalised duplicate lane/capacity keys refuse in plan-hour and the note blockers accounting); the fall-back repeated America/New_York hour is representable with its UTC-offset suffix (hour_slice, day-plan row hour and note hour 2026-11-01T01-04 first occurrence / 2026-11-01T01-05 second; bare ambiguous and wrong-offset slices refuse); blockers names exactly every approved row for the hour that is not planned, including a row excluded only by remaining lane capacity after the planned instances; the total instances-dir scan loads queued front matter with the strict YAML loader refusing duplicate keys at any mapping level. r8: the total instances-dir scan refuses a second front-matter block in a queued instance file (instance_id GHOST-9 or the planned id itself hidden in a trailing --- block refuses in plan-hour and the note, so an already-queued planned id never seals as new); capacity_min, review_reserve_min and estimate_min are integer minutes (capacity 60.5/reserve 10.5 and estimate_min 5.0 refuse in both checks)."
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["hour_slice=<YYYY-MM-DDTHH[-offset] America/New_York; fall-back repeated hour carries its UTC-offset suffix, e.g. 2026-11-01T01-04/-05> (declared instance field, outside the video/unit/segment/scene/beat scope schema)", "source=[day plan @sha + Hadi verdict ref, queue manifest @sha, capacity file @sha, hour slice]", "target_files=[plans/job_instances/<instance_id>.md, plans/hq/plan/<instance_id>-hour.json, plans/hq/<own_inbox>/<instance_id>-submit.md]", "may_create_paths=[/hour, /day_plan_sha, /instances] for the new hour plan; target_paths=[]", "resolve={day_plan_file, day_plan_sha, hadi_verdict_ref, capacity_file, capacity_sha, queue_manifest, queue_manifest_sha, hour_slice, own_inbox}"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/plan/<instance_id>-hour.json", "check": "python3 plans/core/jobs/ops_checks.py plan-hour plans/hq/plan/<instance_id>-hour.json --day-plan <day_plan_file> --day-plan-sha <day_plan_sha> --hadi-verdict-ref <hadi_verdict_ref> --catalog plans/job_types/ASSIGNMENT.md --lanes <capacity_file> --capacity-sha <capacity_sha> --instances-dir plans/job_instances --queue-manifest <queue_manifest> --queue-manifest-sha <queue_manifest_sha> --hour <hour_slice>"}, {"kind": "hq_note", "path": "plans/hq/<own_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py note plans/hq/<own_inbox>/<instance_id>-submit.md --instance <instance_id> --contains instance=<instance_id>,hour=<hour_slice>,day_plan_sha=<day_plan_sha>,lane_totals=,blockers= --hour-plan plans/hq/plan/<instance_id>-hour.json --day-plan <day_plan_file> --catalog plans/job_types/ASSIGNMENT.md --lanes <capacity_file> --instances-dir plans/job_instances"}]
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

# OPS-PLAN-HOUR — Plan the next hour of instances from the approved day plan

## 1. Start
Plan the hour, mint nothing. OPS-INSTANCE-CREATE turns this plan into instances; a plan is not production. Capacities, review reserve and the estimate cap are read from the pinned capacity file and enforced by ops_checks.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the approved day plan hour slice at its pinned sha, with the Hadi verdict ref
2. queue state, oldest unreviewed age, the queue manifest, and the pinned capacity file

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Claim-time gate: day plan file full sha matches the pin, approved: true, and the Hadi verdict ref equals the pin; capacity file full sha matches its pin; no approved day plan refuses here (2 min).
3. Size instances to pinned lane capacity minus review reserve, dependencies first (listed before dependents): every instance names a catalog type, its catalog default_lane, estimate equal to that type's catalog estimated_minutes (at most 10, so only atomic types plan into an hour), depends_on list including every dependency its day-plan row declares, and its day_plan_row in the approved slice for this hour_slice — each row planned at most once, no fitting approved row left unplanned (underfill refuses), planned ids new to the queue (3 min).
4. Write the hour plan JSON (only hour, day_plan_sha, instances keys; instances empty only when approved rows exist for the hour and none is plannable, the blockers-only seal) and run ops_checks plan-hour (approval, catalog estimates, lane totals, dependency acyclicity, day-plan subset with row type/hour, full sha pins, total instances-dir scan, every approved row shape-accounted) (2 min).
5. Prove nothing was minted: ops_checks total-scans plans/job_instances/ (any extension/subdirectory file carrying an instance_id counts, non-canonical files refuse) against the pinned queue manifest and refuses planned ids already queued; write the submit note as exactly five key lines and nothing else: instance=<instance_id>, hour=<hour_slice>, day_plan_sha=<day_plan_sha>, lane_totals=<lane:minutes,...|none when instances is empty> equal to the hour plan totals, blockers=<none|comma-separated approved row ids for the hour that are not planned, exactly those rows including any excluded only by remaining lane capacity; every row for the hour when blockers-only> (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (own job file, hour plan, submit note); the new plan JSON keys stay inside `may_create_paths` (/hour, /day_plan_sha, /instances), `target_paths` empty.
- plan-hour check exit 0: day plan approved with matching verdict ref, full-length sha pins for day plan and capacity file, every instance type in the catalog with estimate equal to the type's estimated_minutes in (0,10], lane equals the catalog type default_lane and is in the pinned capacity file, depends_on present, acyclic and listed before dependents, no underfill while a fitting approved row remains, hour slice YYYY-MM-DDTHH real date/hour, no duplicate day-plan row ids, no extra keys
- instances are a subset of the approved day-plan slice for this hour_slice (row exists, carries the same type, row hour equals the slice, no row planned twice, no planned id already in the queue); day_plan_sha equals the pinned source sha
- lane totals fit capacity minus review reserve (reserve required and non-negative in the pinned capacity file); nothing minted vs the queue manifest; submit note carries hour, day_plan_sha, lane_totals equal to the hour plan totals (banana:999 refuses) and blockers as key lines, not substrings; approval verdict ref is mint-asserted, reviewer-only
- r5: strict JSON (duplicate keys refuse) in hour/day/capacity and note hour-plan parse; planned id a string instance id without path separators, depends_on distinct strings including every day-row dependency; queue manifest full-sha pin matches; hour_slice exists in America/New_York; note exactly one hour/day_plan_sha/blockers/lane_totals line, no duplicate lane, blockers names exactly the unplannable approved rows for the hour or none
- r6: total instances-dir scan (GHOST-9.MD, sub/GHOST-9.md, ghost-9.txt refuse; only canonical <instance_id>.md files pass); every approved day-plan row shape-accounted (no id, capitalised ID, unknown top-level container, duplicate row depends_on, start 09banana refuse); empty instances seals only blockers-only (approved rows for the hour exist, none plannable, lane_totals=none, blockers name every such row); note exactly five exact key lines instance/hour/day_plan_sha/lane_totals/blockers and nothing else (capitalised duplicates, result: FAILED, gibberish, negated-prose instance refuse)
- r7: exact key sets day plan/row/capacity file/lane (scalar or nested unknown containers, watermarks-nested rows, hyphenated depends-on/type-id, extra result keys, second contradictory verdict ref, day date vs row hours, end<=start, capitalised duplicate lane refuse); fall-back hour slice/row hour/note hour carry the UTC-offset suffix distinguishing both occurrences; blockers names exactly every approved row for the hour not planned, including remaining-capacity exclusions; total scan strict YAML duplicate keys at any mapping level

## 5. Report + git stamp
Subject: `<instance_id> hour planned`
Trailers: `Job-Type: OPS-PLAN-HOUR@v9` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Day plan slice cannot fill the hour without breaking a dependency: plan the shorter hour and name the blocker; never mint around a gate.
- All approved rows for the hour unplannable: seal the blockers-only hour plan (instances [], lane_totals=none, blockers naming every such row); never mint around a gate.
