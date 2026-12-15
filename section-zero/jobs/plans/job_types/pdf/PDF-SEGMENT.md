---
type_id: PDF-SEGMENT
title: "Split a unit's locked transcript into page-sized segments"
group: pdf
subgroup: transcript-ready
version: 2
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["pdf", "segment", "atomic", "transcript-ready"]
ready_when: "unit transcript locked"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "segments file already exists for this transcript sha"
inputs: ["unit TRANSCRIPT_LOCKED.md @sha", "beat list of the unit"]
output: "segments.json: ordered segments, each a run of consecutive beats that fits one page (panels per page from the standards), with the beats it consolidates and why"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "non-maker checks every beat appears in exactly one segment, order matches the transcript, and no segment exceeds the standards' panels per page"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "visual", "structure"]
instance_fill: ["scope.unit", "source=[TRANSCRIPT_LOCKED.md @sha]", "target_files=[<unit_dir>/segments.json]", "may_create_paths=[/]"]
info_flow: "transcript->PDF"
compartment: segment
deliverables: [{"kind": "file", "path": "<unit_dir>/segments.json", "check": "python3 plans/core/jobs/pdf_checks.py segments <unit_dir>/segments.json --transcript <transcript> --standards <video_json>"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-submit.md", "check": "test -f plans/hq/<lead inbox>/<instance_id>-submit.md"}]
deliverables: [{"kind": "file", "path": "<unit_dir>/segments.json", "check": "python3 plans/core/jobs/pdf_checks.py segments <unit_dir>/segments.json --transcript <transcript> --standards <video_json>"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-submit.md", "check": "test -f"}]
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

# PDF-SEGMENT — Split a unit's locked transcript into page-sized segments

## 1. Start
Read the unit's transcript straight through as a listener, then cut it into segments a reader can take in one page each. Beats that say one thing are consolidated into one panel; a segment never splits a sentence.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the unit TRANSCRIPT_LOCKED.md (read straight, once, before cutting)
2. video standards{} transcript + structure + visual groups (consolidation rule, panels_per_page, balloons per panel)
3. the previous unit's segments.json if it exists (granularity reference)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Read the transcript straight through once without stopping (2 min).
3. Mark segment boundaries at meaning turns; list beats per segment and which beats consolidate into one panel, with a one-line why (4 min).
4. Run the segments check (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths` plus `may_create_paths`.
- every beat of the unit is in exactly one segment, in transcript order
- each segment has at most standards.visual.panels_per_page panels (missing standard = STOP)
- each consolidation has a reason
- pdf_checks.py segments exit 0

## 5. Report + git stamp
Subject: `<instance_id> segments for unit`
Trailers: `Job-Type: PDF-SEGMENT@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
