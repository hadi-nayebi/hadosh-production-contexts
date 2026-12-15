---
type_id: UNIT-PDF
title: "Grow one unit's storyboard PDF from locked transcript to Hadi's 100"
group: pdf
subgroup: composite
version: 3
status: draft-for-review
kind: composite
children: ["PDF-SEGMENT", "PDF-SEG-CONTEXT", "PDF-SEG-DRAFT", "PDF-PANEL-IMAGE", "PDF-SEG-IMAGE", "PDF-ASSEMBLE", "PDF-LEGIBILITY", "PDF-RAISE10", "PDF-FRESH-CHECK", "PDF-STAMP80", "PDF-APPLY", "PDF-FINAL100"]
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["pdf", "composite", "unit", "transcript-ready"]
ready_when: "the unit's transcript is locked (TRANSCRIPT_LOCKED.md at sha); drafting never waits on another unit"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "transcript unlocked"
inputs: ["unit TRANSCRIPT_LOCKED.md @sha", "video standards{} (transcript, visual, structure)", "neighbour units' newest PDFs (carry-in/out context, read at whatever stage they are)"]
output: "the unit's PDF at Hadi's 100, its consolidation file and fresh checks, all child instances DONE"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "non-maker confirms every child instance is DONE with a seal, and pdfscore.py <unit> reports the stamped final"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "visual", "structure"]
instance_fill: ["scope.unit", "source=[TRANSCRIPT_LOCKED.md @sha]", "target_files=[<unit_dir>/UNIT_PDF_STATUS.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={unit, unit_dir, lead_inbox}"]
info_flow: "transcript->PDF"
compartment: unit
deliverables: [{"kind": "file", "path": "<unit_dir>/UNIT_PDF_STATUS.md", "check": "python3 plans/core/jobs/jobs.py children <instance_id> --all-done --expect-types PDF-SEGMENT,PDF-SEG-CONTEXT,PDF-SEG-DRAFT,PDF-PANEL-IMAGE,PDF-SEG-IMAGE,PDF-ASSEMBLE,PDF-LEGIBILITY,PDF-RAISE10,PDF-FRESH-CHECK,PDF-STAMP80,PDF-APPLY,PDF-FINAL100"}, {"kind": "file", "path": "<unit_dir>/UNIT_PDF_STATUS.md", "check": "bash -c \"python3 plans/context/pdfscore.py <unit> | jq -e '.stamped == true and .score == 100'\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "bash -c \"grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md\""}]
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

# UNIT-PDF — Grow one unit's storyboard PDF from locked transcript to Hadi's 100

## 1. Start
The parent of one unit's PDF line. Its own work is only minting the children in dependency order (all at once when the transcript locks), watching them, and closing when the final is stamped. It never draws, writes panels or scores. Drafting runs in parallel across units; only Hadi's stamps follow story order.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. plans/job_types/LIFECYCLE_PROPOSAL.md (children, composite close rule)
2. the unit's TRANSCRIPT_LOCKED.md
3. the video's standards{} groups transcript/visual/structure
4. neighbour units' newest PDFs (what carries in and out); story order applies only at PDF-STAMP80

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Mint the children with OPS-INSTANCE-CREATE in dependency order, filling source sha and targets for each (5 min).
3. Write UNIT_PDF_STATUS.md: child ids, order, current lifecycle (2 min).
4. On each child DONE, update the status file; the parent waits HELD between visits, excluded from the kill clock; close only when PDF-FINAL100 is DONE (1 min per visit).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- every expected child type has a DONE instance, PDF-FINAL100 among them (children --expect-types)
- pdfscore.py reports stamped true and score 100 on the newest PDF sha
- no child of this unit is open; Hadi stamp verdict is carried by PDF-FINAL100, never the parent

## 5. Report + git stamp
Subject: `<instance_id> unit PDF line closed`
Trailers: `Job-Type: UNIT-PDF@v3` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: children done N/N; final PDF sha; own minutes vs sum of children

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
