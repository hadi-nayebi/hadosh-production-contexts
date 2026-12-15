---
type_id: JSON-REVIEW
title: "Independent review of one unit's JSON against its final PDF"
group: json
subgroup: review
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: reviewer
side_chats: ["reviewer"]
filter_tags: ["json", "review", "unit"]
ready_when: "the unit JSON changed since the last JSON-REVIEW (new sha) AND the unit's final PDF exists"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "reviewer made any part of this unit's JSON; sha already reviewed with no change since"
inputs: ["unit file @sha", "the unit's final PDF @sha", "video + unit standards{}", "check_all output for the sha"]
output: "one verdict file: pass, or each defect as beat/scene + path + PDF citation + the atomic type that fixes it"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "command gate first (check_all exit 0 on the sha), then a second non-maker spot-checks one cited defect or the pass"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "audio", "visual", "structure"]
instance_fill: ["scope.unit", "source=[unit file @sha, final PDF @sha]", "target_files=[<unit_dir>/json_review_<sha>.md, plans/hq/<lead_inbox>/<instance_id>-review.md]", "resolve={unit_dir, sha, lead_inbox}"]
info_flow: "review"
compartment: unit
deliverables: [{"kind": "file", "path": "<unit_dir>/json_review_<sha>.md", "check": "bash -c \"grep -q '^sha: <sha>' <unit_dir>/json_review_<sha>.md && grep -Eq '^verdict: (pass|change|reject)$' <unit_dir>/json_review_<sha>.md && { grep -q '^verdict: pass$' <unit_dir>/json_review_<sha>.md || grep -Eq '^defect: .+ cite: .+ fix: [A-Z][A-Z-]+$' <unit_dir>/json_review_<sha>.md; }\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-review.md", "check": "bash -c \"v=\\$(sed -n 's/^verdict: //p' <unit_dir>/json_review_<sha>.md) && python3 plans/core/jobs/note_check.py plans/hq/<lead_inbox>/<instance_id>-review.md --instance <instance_id> --require sha,verdict,result --equal 'sha=<sha>' --words result:3 && grep -q \\\"^verdict: \\$v\\$\\\" plans/hq/<lead_inbox>/<instance_id>-review.md\""}]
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

# JSON-REVIEW — Independent review of one unit's JSON against its final PDF

## 1. Start
Blind to previous scores and maker notes: PDF + standards + the JSON at this sha only. This review judges correctness against the PDF; UNIT-SCORE judges how good it looks.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the final PDF (what each scene and beat should do)
2. standards groups transcript, audio, visual, structure

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Record the fresh head sha; run check_all on the sha; a refusal is the first defect (1 min).
3. Walk scenes and beats against the PDF: background/void, anchors, one scene per beat, contiguous ranges (5 min).
4. Write the review file (sha:, verdict: pass|change|reject, one defect: line per defect with cite: and fix: TYPE) and the submit note with header `# <instance_id>-review` and exactly one line each `instance: <instance_id>`, `sha: <sha>`, `verdict: <same verdict as the review file>`, `result: <three-plus words>` (note_check.py proof) (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- verdict file names the exact sha and a verdict value
- every defect cites the PDF and names one fixing type
- reviewer is not a maker on this unit
- submit note proven by note_check.py: header names the instance, instance and sha bound exactly, verdict equals the review-file verdict, result at least 3 distinct words (test -s no longer passes)

## 5. Report + git stamp
Subject: `<instance_id> json reviewed`
Trailers: `Job-Type: JSON-REVIEW@v3` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- PDF itself ambiguous on a point: defect cites it as a PDF gap for PDF-RAISE10, never guessed in JSON.
