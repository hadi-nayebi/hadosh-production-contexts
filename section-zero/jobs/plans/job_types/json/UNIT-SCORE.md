---
type_id: UNIT-SCORE
title: "Score one live unit out of 100, blind, and turn gaps into child jobs"
group: json
subgroup: unit-readiness
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: reviewer
side_chats: ["reviewer"]
filter_tags: ["json", "unit", "score", "review", "blind"]
ready_when: "every visual/choreo/sync child of the unit's UNIT-JSON is DONE AND JSON-CHECK passed on the unit file sha AND that sha is on the live branch"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "scorer made any JSON commit on this unit; unit already scored on this sha; unit not live"
inputs: ["live unit (player link at the live sha)", "the unit's final PDF @sha", "video + unit standards{}"]
output: "a score file for the exact live sha: score /100, per-standards-group subscores, the readiness stage scored, and each gap as one line naming the beat/scene and the atomic type that fixes it"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/jobs/pdf_checks.py changes <score file> --each-cited exits 0 (every gap cites a standard, Hadi message or PDF page), then the lead compares the score with the PDF intent"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "audio", "visual", "structure"]
instance_fill: ["scope.unit", "source=[unit file @sha, final PDF @sha, live sha]", "target_files=[<unit_dir>/json_score_<sha>.md]", "resolve={unit file, unit_dir, sha, lead inbox}"]
info_flow: "review"
compartment: unit
deliverables: [{"kind": "file", "path": "<unit_dir>/json_score_<sha>.md", "check": "grep -qE '^score: [0-9]{1,3}$' <unit_dir>/json_score_<sha>.md"}, {"kind": "file", "path": "<unit_dir>/json_score_<sha>.md", "check": "python3 plans/core/jobs/pdf_checks.py changes <unit_dir>/json_score_<sha>.md --each-cited"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-submit.md", "check": "test -f plans/hq/<lead inbox>/<instance_id>-submit.md"}]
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

# UNIT-SCORE — Score one live unit out of 100, blind, and turn gaps into child jobs

## 1. Start
Blind like the PDF fresh check: the scorer sees only the live unit, the final PDF and standards — never a previous score, a target, or the maker's notes. Watch the live link on a phone-size window, not a clip.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the final PDF for the unit (what each scene and beat should do)
2. standards groups transcript, audio, visual, structure
3. the live player at the exact sha

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Watch the unit once straight through, phone-size (3 min).
3. Score each group against the PDF and standards; a stretch below the old cut caps the score at 79 (3 min).
4. Write each gap as one line: beat/scene, what is wrong, citation, fixing type (3 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- score file names the exact sha and the readiness stage
- every gap cites its source and names one atomic fixing type
- scorer is not a maker on this unit

## 5. Report + git stamp
Subject: `<instance_id> unit scored`
Trailers: `Job-Type: UNIT-SCORE@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Score 80 or more: readiness makes UNIT-STAMP80 claimable.
- Score below 80: OPS-INSTANCE-CREATE mints one child per gap line; a new UNIT-SCORE runs only on the new sha.
