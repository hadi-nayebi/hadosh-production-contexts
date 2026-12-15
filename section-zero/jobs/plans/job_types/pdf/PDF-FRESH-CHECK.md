---
type_id: PDF-FRESH-CHECK
title: "Independently score one exact PDF sha against the standards"
group: pdf
subgroup: pdf-80-path
version: 2
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: reviewer
side_chats: ["reviewer"]
filter_tags: ["pdf", "review", "fresh", "atomic"]
ready_when: "a PDF sha with no fresh check yet"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "a fresh check already exists for this exact sha; checker made or edited this sha or any earlier sha of this unit's current raise chain"
inputs: ["unit PDF @sha", "video standards{}", "unit transcript"]
output: "fresh_check_<sha>.md: PASS/FAIL per standard and per panel with page evidence, and the score inputs pdfscore reads"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "lead samples 5 verdicts against the PDF pages; pass if at most 1 is wrong"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "visual", "structure"]
instance_fill: ["scope.unit", "source=[unit PDF @sha]", "target_files=[<unit_dir>/fresh_check_<sha>.md]", "may_create_paths=[/]"]
info_flow: "review"
compartment: unit
deliverables: [{"kind": "file", "path": "<unit_dir>/fresh_check_<sha>.md", "check": "python3 plans/context/pdfscore.py <unit> | fresh_status present for <sha>"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-submit.md", "check": "test -f plans/hq/<lead inbox>/<instance_id>-submit.md"}]
deliverables: [{"kind": "file", "path": "<unit_dir>/fresh_check_<sha>.md", "check": "python3 plans/context/pdfscore.py <unit> | fresh_status present for <sha>"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-submit.md", "check": "test -f"}]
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

# PDF-FRESH-CHECK — Independently score one exact PDF sha against the standards

## 1. Start
Open the PDF cold, as Hadi would, and judge it only against the standards and the transcript. Blind: you do not read the maker's report, RAISE10 lists, the previous score or any target score; the instance gives you only the PDF sha, transcript and standards.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the PDF itself, every page rendered as images
2. the unit transcript
3. video standards{} transcript + visual + structure (legibility, balloons, visual narration, cap 79 rule)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Render every page and look at each panel; describe what you see in one line (4 min).
3. Mark each standard PASS/FAIL with page evidence; list panels without a visual (3 min).
4. Write fresh_check_<sha>.md and run pdfscore.py <unit> (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths` plus `may_create_paths`.
- file names the exact sha it judged
- every standard in the transcript/visual/structure groups has a verdict with page evidence
- pdfscore.py reads it without error
- instance source lists only the PDF, transcript and standards (no RAISE10 file, no prior fresh check)

## 5. Report + git stamp
Subject: `<instance_id> fresh check pdf sha`
Trailers: `Job-Type: PDF-FRESH-CHECK@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Sha mismatch with the newest PDF: the check still stands for its sha; never relabel it to another sha.
