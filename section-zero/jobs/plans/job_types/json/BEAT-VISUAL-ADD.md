---
type_id: BEAT-VISUAL-ADD
title: "Add one visual element to one beat"
group: json
subgroup: visual-line-asset-ready
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "visual-line", "beat", "element", "atomic", "asset-registered"]
ready_when: "the unit's PDF is stamped final AND the beat has a linked audio take with words (BEAT-AUDIO-LINK DONE) AND the asset is registered in the manifest (ASSET-REGISTER DONE) AND the beat's scene is filled (SCENE-FILL DONE) AND the unit file is on the scene schema (SCHEMA-MIGRATE DONE: scenes[], beat.scene_id, beat visuals/choreo) whose scene checks exist in check_all (SCHEMA-CHANGE DONE)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "unit file still on the pre-scene schema; asset not registered; element with the same asset already on this beat; beat has no audio words (anchors cannot resolve); another open claim whose target_paths overlap this one's on the same unit file (path-disjoint claims may run together once the queue's JSON path merge lands; until then the same unit file is serialized)"
inputs: ["unit file @sha", "registered asset (pointer, sha, metadata)", "the final PDF panel for this beat", "standards groups visual"]
output: "one element in beats[<i>].visuals[]: asset pointer, layer, position, appear {anchor, off}, leave {anchor, off}"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: "non-maker"
review_method: "python3 plans/core/compartments/check_all.py --config <video config> exits 0, then a non-maker compares the element with the PDF panel (asset, layer, position, entry/exit words) and records yes/no"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.unit", "scope.beat", "source=[final PDF @sha, asset manifest entry @sha, unit file @sha]", "target_files=[<unit file>]", "target_paths=[/unit/beats/<i>/visuals/<m>]", "may_create_paths=[/unit/beats/<i>/visuals/<m>]", "resolve={video config, unit file, lead inbox, and every index token in target_paths}"]
info_flow: "assets->JSON"
compartment: beat
deliverables: [{"kind": "json_path", "path": "<unit file>#/unit/beats/<i>/visuals/<m>", "check": "python3 plans/core/compartments/check_all.py --config <video config>"}, {"kind": "json_path", "path": "<unit file>#/unit/beats/<i>/visuals/<m>", "check": "python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit file> --before-dir $BEFORE_DIR --after-dir $AFTER_DIR"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-submit.md", "check": "test -f plans/hq/<lead inbox>/<instance_id>-submit.md"}]
deliverables: [{"kind": "json_path", "path": "<unit file>#/unit/beats/<i>/visuals/<m>", "check": "python3 plans/core/compartments/check_all.py --config <video config>"}, {"kind": "json_path", "path": "<unit file>#/unit/beats/<i>/visuals/<m>", "check": "python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit file> --before-dir $BEFORE_DIR --after-dir $AFTER_DIR"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-submit.md", "check": "test -f"}]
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

# BEAT-VISUAL-ADD — Add one visual element to one beat

## 1. Start
Add exactly one visual element to one beat. Its timing is two anchors (a word, the beat opening, the voice end or another element) plus named offsets; audio is the only stored time, so a take swap re-times this element by calculation. The element points at an asset; the decision of where and when lives here, never in the asset.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the final PDF panel and visual narration for this beat
2. beats[<i>].audio.words (anchor candidates)
3. asset manifest entry for the pointer
4. injected standards group visual (named offsets: land-on-word, cut-on-word, anticipate-lead…)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Read the panel: which asset, layer, position, on which word it enters and leaves (1 min).
3. Pick anchors from the beat's words and offsets by standard name (1 min).
4. Write the one element; nothing else in the beat changes (2 min).
5. Run check_all.py and jobs.py check; expect exit 0 on both (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- check_all.py exit 0
- jobs.py check exit 0 (one element added)
- appear and leave anchors resolve to words in this unit
- no bare number offset; every off names a standard
- check_all.py: exit 0: anchors resolve in the same unit, offsets use key off with a named standard, pointer in the manifest, no absolute time
- jobs.py: exit 0: exactly one element added, nothing else changed

## 5. Report + git stamp
Subject: `<instance_id> add visual element to beat`
Trailers: `Job-Type: BEAT-VISUAL-ADD@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: beat, element, anchors used

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 10 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
