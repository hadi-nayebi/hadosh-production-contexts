---
type_id: BEAT-CHOREO-ADD
title: "Add one motion or pulse on an element, anchored to a word"
group: json
subgroup: visual-line-asset-ready
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "visual-line", "beat", "choreo", "atomic", "elements-placed"]
ready_when: "the target element is on the beat (BEAT-VISUAL-ADD DONE for it) AND the anchor word is in beats[<i>].audio.words AND the unit's PDF is stamped final AND the unit file is on the scene schema (SCHEMA-MIGRATE DONE: scenes[], beat.scene_id, beat visuals/choreo) whose scene checks exist in check_all (SCHEMA-CHANGE DONE)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "unit file still on the pre-scene schema; kind is a camera move (→ SCENE-FILL); target element absent; anchor word absent; same kind already defined for this element on this word; another open claim whose target_paths overlap this one's on the same unit file (path-disjoint claims may run together once the queue's JSON path merge lands; until then the same unit file is serialized)"
inputs: ["unit file @sha", "the final PDF panel (motion intent, emphasis)", "standards groups visual, structure"]
output: "one item in beats[<i>].choreo[]: target element id, kind (motion|pulse), anchor word + named off, duration by named standard"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/compartments/check_all.py --config <video config> exits 0, then a non-maker confirms the motion matches the panel's intent and pulse spacing holds, and records yes/no"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.unit", "scope.beat", "source=[final PDF @sha, unit file @sha]", "target_files=[<unit file>]", "target_paths=[/unit/beats/<i>/choreo/<m>]", "may_create_paths=[/unit/beats/<i>/choreo/<m>]", "resolve={video config, unit file, lead inbox, and every index token in target_paths}"]
info_flow: "assets->JSON"
compartment: beat
deliverables: [{"kind": "json_path", "path": "<unit file>#/unit/beats/<i>/choreo/<m>", "check": "python3 plans/core/compartments/check_all.py --config <video config>"}, {"kind": "json_path", "path": "<unit file>#/unit/beats/<i>/choreo/<m>", "check": "python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit file> --before-dir $BEFORE_DIR --after-dir $AFTER_DIR"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-submit.md", "check": "test -f plans/hq/<lead inbox>/<instance_id>-submit.md"}]
deliverables: [{"kind": "json_path", "path": "<unit file>#/unit/beats/<i>/choreo/<m>", "check": "python3 plans/core/compartments/check_all.py --config <video config>"}, {"kind": "json_path", "path": "<unit file>#/unit/beats/<i>/choreo/<m>", "check": "python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit file> --before-dir $BEFORE_DIR --after-dir $AFTER_DIR"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-submit.md", "check": "test -f"}]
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

# BEAT-CHOREO-ADD — Add one motion or pulse on an element, anchored to a word

## 1. Start
Add exactly one motion or pulse on one element of one beat, anchored to a spoken word. Camera moves are scene depth and belong to SCENE-FILL, never here. Choreography is a decision in JSON that the compiler renders; the asset never carries it. Narration adds meaning, the picture carries motion.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the final PDF panel (motion intent)
2. beats[<i>].audio.words
3. elements already on the beat
4. injected standards groups visual, structure (pulse rules, named offsets and durations)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Choose target, kind and anchor word from the panel; check the pulse spacing against the previous pulse in the unit (2 min).
3. Write the item with off and duration by standard name; no element or audio field changes (2 min).
4. Run check_all.py and jobs.py check; expect exit 0 on both (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- check_all.py exit 0
- jobs.py check exit 0 (one item added)
- off and duration name standards
- pulse on a stressed onset, once, spacing ≥ standard
- check_all.py: exit 0: target exists, anchor word exists, off and duration name standards, pulse spacing ≥ standard
- jobs.py: exit 0: exactly one item added

## 5. Report + git stamp
Subject: `<instance_id> add choreography item to beat`
Trailers: `Job-Type: BEAT-CHOREO-ADD@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: beat, target, kind, anchor word

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
