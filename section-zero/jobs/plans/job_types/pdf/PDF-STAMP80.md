---
type_id: PDF-STAMP80
title: "Bring an honest-80 unit PDF to Hadi and record his stamp"
group: pdf
subgroup: hadi-gate
version: 2
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["pdf", "hadi", "checkpoint", "unit"]
ready_when: "pdfscore.py shows 80 or more on the newest sha with a fresh PASS, and the previous unit in story order is stamped"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "score below 80; previous unit unstamped; this unit already stamped on this sha"
inputs: ["unit PDF @sha", "fresh_check_<sha>.md", "pdfscore output"]
output: "Hadi's verdict and score on that exact sha recorded in the unit's STAMPS.md, with his message id; his notes saved as a feedback file"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: "non-maker"
review_method: "the review commit carries Hadi-Ref and the recorded score equals the one in his message"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "visual", "structure"]
instance_fill: ["scope.unit", "source=[unit PDF @sha, fresh_check @sha]", "target_files=[<unit_dir>/STAMPS.md, <unit_dir>/HADI_FEEDBACK_<time>.md]"]
info_flow: "review"
compartment: unit
deliverables: [{"kind": "file", "path": "<unit_dir>/STAMPS.md", "check": "grep -q '<sha>.*Hadi-Ref' <unit_dir>/STAMPS.md"}, {"kind": "file", "path": "<unit_dir>/HADI_FEEDBACK_<time>.md", "check": "test -f <unit_dir>/HADI_FEEDBACK_<time>.md"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-review.md", "check": "test -f plans/hq/<lead inbox>/<instance_id>-review.md"}]
deliverables: [{"kind": "file", "path": "<unit_dir>/STAMPS.md", "check": "grep -q '<sha>.*Hadi-Ref' STAMPS.md"}, {"kind": "file", "path": "<unit_dir>/HADI_FEEDBACK_<time>.md", "check": "test -f"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-review.md", "check": "test -f"}]
hadi_verdict: true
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

# PDF-STAMP80 — Bring an honest-80 unit PDF to Hadi and record his stamp

## 1. Start
The lead shows Hadi one unit PDF at an honest 80: the PDF, its score, and what changed since he last saw it. His score replaces ours. Only a lead runs this; nothing waits idle meanwhile.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. pdfscore.py <unit> (score and caps)
2. the fresh check for this sha
3. Hadi's previous notes on this unit

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Send the PDF with a voice note: score, what changed, one question at most (2 min).
3. When Hadi answers, record score, verdict and his message id in STAMPS.md; save his words as a feedback file (2 min).
4. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- STAMPS.md row names the sha, Hadi's score, verdict and message id
- feedback file holds his exact words
- review commit carries Hadi-Ref

## 5. Report + git stamp
Subject: `<instance_id> Hadi stamp unit PDF`
Trailers: `Job-Type: PDF-STAMP80@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 10 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Hadi scores below 80: no stamp row; PDF-APPLY instances are minted from his notes.
