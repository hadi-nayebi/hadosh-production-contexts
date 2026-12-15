---
type_id: PDF-RAISE10
title: "Review-edit a unit PDF to raise its honest score by about 10"
group: pdf
subgroup: pdf-80-path
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["pdf", "review-edit", "unit", "atomic"]
ready_when: "PDF-LEGIBILITY DONE at the source PDF sha AND pdfscore on that sha has label held≤79 with score below the unstamped cap and at least the structure standard pdf_raise_floor AND the instance's chain_makers is filled AND no PDF-STAMP80 DONE on this sha"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "worker equals the last entry of chain_makers (maker of the last edit); pdfscore score already at the unstamped cap (next is PDF-FRESH-CHECK then PDF-STAMP80, never another raise); score below pdf_raise_floor (lead sends the unit back to PDF-SEG-DRAFT, a raise cannot fix it)"
inputs: ["unit PDF @sha (made by PDF-ASSEMBLE, or the previous PDF-RAISE10 / PDF-APPLY in the chain)", "its consolidation file @sha (same producer)", "pdfscore.py output for that sha", "neighbouring units' newest PDFs @sha (PDF-FINAL100 when approved, else their newest PDF-ASSEMBLE / PDF-RAISE10)", "Hadi's feedback files for the unit @sha (HADI_FEEDBACK_<time>.md, written by PDF-STAMP80)", "video standards{} @sha"]
output: "a new PDF version and a new consolidation version (source files untouched) whose work score rose by at least pdf_raise_min, with RAISE10_<source_sha>.md listing at most pdf_raise_max_changes change lines, each naming the consolidation item it changes and a citation that resolves to a real standard id, Hadi feedback file or neighbour page"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "PDF-FRESH-CHECK on the new sha by a different worker who sees neither the previous score, the target, nor RAISE10_<source_sha>.md; the lead compares fresh scores afterwards (the honest rise). No panel losing its visual is proved here only as no page lost (pdfinfo page count); panels without a visual are judged by that fresh check (reviewer-only)"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "visual", "structure"]
instance_fill: ["scope.unit", "source=[<source_pdf> @sha, <source_consolidation> @sha, <unit_dir>/HADI_FEEDBACK_*.md @sha, neighbour PDFs @sha, <video_json> @sha]", "chain_makers=[maker_run of every instance that made or edited a PDF sha of this unit's current raise chain, oldest first]", "target_files=[<unit_dir>/<new_pdf>, <unit_dir>/<new_consolidation>, <unit_dir>/RAISE10_<source_sha>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "may_create_paths=[<unit_dir>/<new_pdf>, <unit_dir>/<new_consolidation>, <unit_dir>/RAISE10_<source_sha>.md]", "depends_on_instances=[PDF-LEGIBILITY of the source sha]", "resolve={unit, unit_dir, source_pdf, source_sha, source_consolidation, new_pdf, new_consolidation, video_json, lead_inbox, instance_id, chain_makers, build_entry = the build entry the source PDF's producing instance recorded in its seal, checked against the structure pdf_build_entries allowlist}"]
info_flow: "transcript->PDF"
compartment: unit
deliverables: [{"kind": "gate", "path": "plans/job_instances/<instance_id>.md", "check": "python3 plans/core/jobs/pdf_raise10_check.py maker plans/job_instances/<instance_id>.md"}, {"kind": "file", "path": "<unit_dir>/<new_pdf>", "check": "python3 plans/core/jobs/pdf_raise10_check.py score --unit-dir <unit_dir> --source-pdf <source_pdf> --source-sha <source_sha> --source-consolidation <source_consolidation> --raise-file <unit_dir>/RAISE10_<source_sha>.md --standards <video_json> --build-entry <build_entry>"}, {"kind": "file", "path": "<unit_dir>/RAISE10_<source_sha>.md", "check": "python3 plans/core/jobs/pdf_raise10_check.py changes <unit_dir>/RAISE10_<source_sha>.md --source-sha <source_sha> --unit-dir <unit_dir> --standards <video_json>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,score_rise"}]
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
Take one unit PDF up one honest step. Check the whole context first (standards, Hadi's notes, both neighbours), choose the few changes worth the most points, make them in a new PDF version and a new consolidation version, never edit the source files and never rebuild an unchanged sha.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. pdfscore.py <unit> for the source sha (what costs points)
2. Hadi's feedback files for this unit at the source sha, newest first
3. previous and next unit PDFs at their pinned shas (carry-in/carry-out, motifs, recall wording)
4. video standards{} transcript + visual + structure (pdf_raise_min, pdf_raise_max_changes, pdf_raise_floor, pdf_build_entries allowlist; missing = STOP)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. List the lowest-scoring consolidation items and panels with the reasons pdfscore and Hadi's notes give; pick at most pdf_raise_max_changes changes that raise the most and write RAISE10_<source_sha>.md: first line `source_sha: <source_sha>`, then one dash line per change naming `item:<id>`, `page:<n>` (the page the change lands on, for the rendered-diff proof) and its citation [STD:<id>] / [HADI:<time>] / [NB:<unit dir>:p<n>] (3 min).
3. Apply the changes in new version files, raise only the done values of the items you changed (never fresh_check, approval or hadi_score), rebuild the PDF once with the pinned build_entry (it must sit in the structure pdf_build_entries allowlist; an entry outside it, or a missing allowlist, refuses — the producer seal's word alone does not authorise a build command), then run the maker, score and changes checks until all exit 0 (5 min).
4. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths` plus `may_create_paths`.
- maker check exit 0: the worker is not the last chain maker
- score check exit 0: source PDF untouched at its sha, new PDF a newer version with another sha and no fewer pages, new consolidation version with no item removed or re-weighted, reserved items and hadi_score unchanged, every risen item named by a change line and every named item changed, each risen item's page:<n> renders differently in the new PDF than in the source (pdftoppm page hash; a trivial rebuild with identical pages refuses), build_entry in the pdf_build_entries allowlist, work score rise at least pdf_raise_min
- changes check exit 0: names its source sha, at most pdf_raise_max_changes list lines of any list form, each names item:<id> and page:<n> with a citation that resolves
- submit note is a bound note (asset_checks note): instance, result and score_rise keys present; whitespace-only refuses

## 5. Report + git stamp
Subject: `<instance_id> raise unit PDF`
Trailers: `Job-Type: PDF-RAISE10@v4` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Score did not rise on fresh check: REJECTED; the redo starts from the fresh-check findings, not from this edit list.
- A standard pdf_raise_min / pdf_raise_max_changes / pdf_raise_floor missing: STOP, HELD with held_on naming the standard key.
- A standard pdf_build_entries missing or the pinned build_entry outside it: STOP, HELD with held_on naming the standard key / entry.
