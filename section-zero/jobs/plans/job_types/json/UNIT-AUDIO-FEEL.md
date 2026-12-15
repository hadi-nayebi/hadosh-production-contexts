---
type_id: UNIT-AUDIO-FEEL
title: "Set the unit's pauses by ear for rhythm"
group: json
subgroup: audio-line
version: 3
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]  # role; each lead's lanes.yaml maps roles to its own side chats
filter_tags: ["json", "audio-line", "unit", "atomic", "ear", "transcript-ready"]
ready_when: "every beat in the unit has audio linked"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "any beat without audio"
inputs: ["unit with all takes linked", "default pause plan"]
output: "pause_after_s values per beat tuned for rhythm and pacing, audio-only; a listenable unit"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker listens once start to end"
review_method: "python3 plans/core/compartments/check_all.py --config <video config> exits 0, then a listener notes any pause that feels wrong; pass if at most 1 note per 10 beats"
film_or_system: film
skills_to_load: ["spoken_audio"]
standards_groups: ["audio"]
instance_fill: ["scope.unit", "target_files=[unit-NN.json]", "target_paths=[/unit/beats/*/audio/pause_after_s]", "source=[unit file @sha]", "resolve={video config, unit file, video json, lead inbox, beat map list, and every index token}"]
info_flow: "assets->JSON"
compartment: unit
compartment: beat
deliverables: [{kind: json_path, path: "<unit file>#/unit/beats/*/audio/pause_after_s", check: "python3 plans/core/compartments/check_all.py --config <video config>"}, {kind: json_path, path: "<unit file>#/unit/beats/*/audio/pause_after_s", check: "python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit file> --before-dir $BEFORE_DIR --after-dir $AFTER_DIR"}, {kind: hq_note, path: "plans/hq/<lead inbox>/<instance_id>-submit.md", check: "test -f plans/hq/<lead inbox>/<instance_id>-submit.md"}]
hadi_verdict: false
git_schema: {}  # TEMPLATE default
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
done_at: ""
own_minutes: ""
attempts: 0
---

# UNIT-AUDIO-FEEL — Set the unit's pauses by ear for rhythm

## 1. Start
Tune silence between beats so the unit breathes like speech, without visuals. Only pause values change.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the unit's TRANSCRIPT_LOCKED.md (meaning and emphasis)
2. Hadi's notes on pacing in plans/context (search: pause, rhythm)
3. current pause values

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Render the unit's audio only and listen straight through (3 min).
3. Change pause_after_s where a beat lands too soon or drags; note why per change (4 min).
4. Re-render and listen to the changed seams (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- only pause_after_s values changed
- every changed value has a one-line reason in the report
- check_all.py exit 0

## 5. Report + git stamp
Subject: `<instance_id> tune pauses unit-NN`
Trailers: `Job-Type: UNIT-AUDIO-FEEL@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
