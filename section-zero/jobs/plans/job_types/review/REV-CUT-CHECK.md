---
type_id: REV-CUT-CHECK
title: "Check one stretch against the reference cut, side by side"
group: review
subgroup: cut
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: reviewer
side_chats: ["reviewer"]
filter_tags: ["review", "cut", "parity"]
ready_when: "a unit or beat range is built in the live player AND the reference cut covers the same transcript span AND the reviewer is not a maker on this stretch"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "the stretch is not in the live player yet; the reference cut has no matching span; the question is one frame (REV-FRAME-PROOF) or the whole phone watch (REV-PHONE-WATCH)"
inputs: ["live player at a named sha", "reference cut span", "unit PDF", "visual standards{}"]
output: "one verdict file: at-parity or below-cut per beat, each gap named with the fixing type; below-cut caps the unit score at 79"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "the verdict format gate passes; a second non-maker re-checks one below-cut beat or the pass"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.unit", "source=[live sha, reference cut @sha]", "target_files=[<unit_dir>/cut_check_<sha>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={unit_dir, sha, lead_inbox}"]
info_flow: "review"
compartment: unit
deliverables: [{"kind": "file", "path": "<unit_dir>/cut_check_<sha>.md", "check": "bash -c \"grep -q '^sha: <sha>' <unit_dir>/cut_check_<sha>.md && grep -Eq '^verdict: (at-parity|below-cut)$' <unit_dir>/cut_check_<sha>.md && grep -Eq '^beat [A-Za-z0-9.]+: (at-parity|below-cut)' <unit_dir>/cut_check_<sha>.md && { grep -q '^verdict: at-parity$' <unit_dir>/cut_check_<sha>.md || grep -Eq '^gap: .+ fix: [A-Z][A-Z-]+$' <unit_dir>/cut_check_<sha>.md; }\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# REV-CUT-CHECK — Check one stretch against the reference cut, side by side

## 1. Start
The cut is the floor for camera, look and 3D, never a ceiling and never copied where it is objectively wrong. Below-cut work never goes live.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the live stretch and the reference span
2. the unit PDF
3. visual standards

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Record the fresh head sha; line up live and reference on the same transcript span (2 min).
3. Walk beat by beat: camera, look, real 3D, motion; mark at-parity or below-cut per beat (5 min).
4. Write the verdict with one gap: line per below-cut beat naming the fixing type (3 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- every beat in the span marked at-parity or below-cut
- below-cut verdict names each gap with its fixing type
- objectively wrong cut choices are named as such, never demanded as parity

## 5. Report + git stamp
Subject: `<instance_id> cut checked`
Trailers: `Job-Type: REV-CUT-CHECK@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Live stretch missing a beat the cut has: verdict below-cut, gap names the producing type; never average the stretch into a pass.
