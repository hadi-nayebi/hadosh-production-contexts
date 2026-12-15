---
type_id: PDF-RAISE10
title: "Review-edit a unit PDF to raise its honest score by about 10"
group: pdf
subgroup: pdf-80-path
version: 2
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["pdf", "review-edit", "unit", "atomic"]
ready_when: "an assembled unit PDF with a current pdfscore below 80, legibility pass done"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "score already 80 or more; maker of the last edit would take it"
inputs: ["unit PDF @sha", "its consolidation file", "pdfscore.py output for that sha", "neighbouring units' approved PDFs", "Hadi's feedback files for the unit"]
output: "a new PDF sha whose fresh score is about 10 points higher, each change tied to a cited standard, Hadi note or neighbour"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "PDF-FRESH-CHECK on the new sha by a different worker who sees neither the previous score, the target, nor RAISE10_<sha>.md; the lead compares scores afterwards"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "visual", "structure"]
instance_fill: ["scope.unit", "source=[unit PDF @sha, consolidation @sha]", "target_files=[<unit_dir>/<new pdf>, <unit_dir>/<consolidation file>]", "depends_on_instances=[PDF-LEGIBILITY of this sha]"]
info_flow: "transcript->PDF"
compartment: unit
deliverables: [{"kind": "file", "path": "<unit_dir>/<new pdf>", "check": "python3 plans/context/pdfscore.py <unit> | newest sha == new pdf sha"}, {"kind": "file", "path": "<unit_dir>/RAISE10_<sha>.md", "check": "python3 plans/core/jobs/pdf_checks.py changes <file> --each-cited"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-submit.md", "check": "test -f plans/hq/<lead inbox>/<instance_id>-submit.md"}]
deliverables: [{"kind": "file", "path": "<unit_dir>/<new pdf>", "check": "python3 plans/context/pdfscore.py <unit> | newest sha == new pdf sha"}, {"kind": "file", "path": "<unit_dir>/RAISE10_<sha>.md", "check": "python3 plans/core/jobs/pdf_checks.py changes <file> --each-cited"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-submit.md", "check": "test -f"}]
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

# PDF-RAISE10 — Review-edit a unit PDF to raise its honest score by about 10

## 1. Start
Take one unit PDF up one honest step. Check the whole context first (standards, Hadi's notes, both neighbours), choose the few changes worth the most points, make them, never rebuild an unchanged sha.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. pdfscore.py <unit> for the current sha (what costs points)
2. Hadi's feedback files for this unit, newest first
3. previous and next unit PDFs (carry-in/carry-out, motifs, recall wording)
4. video standards{} transcript + visual + structure

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. List the lowest-scoring panels and the reasons pdfscore and Hadi's notes give (2 min).
3. Pick at most 5 changes that raise the most; write each with its citation in RAISE10_<sha>.md (2 min).
4. Apply the changes to the panels/consolidation and rebuild the PDF once (5 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- new pdf sha differs from source sha
- every change line in RAISE10_<sha>.md cites a standard id, Hadi message time or neighbour page
- no panel loses its visual (cap rule)
- pdfscore.py recomputed on the new sha

## 5. Report + git stamp
Subject: `<instance_id> raise unit PDF`
Trailers: `Job-Type: PDF-RAISE10@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Score did not rise on fresh check: REJECTED; the redo starts from the fresh-check findings, not from this edit list.
