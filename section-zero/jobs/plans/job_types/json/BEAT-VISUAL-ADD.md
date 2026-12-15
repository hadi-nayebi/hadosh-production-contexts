---
type_id: BEAT-VISUAL-ADD
title: "Add one visual element to one beat"
group: json
subgroup: visual-line-asset-ready
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "visual-line", "beat", "atomic", "asset-ready"]
ready_when: "HELD until compartments_core visuals checks land with planted tests (SCHEMA-CHANGE plan job): then PDF-FINAL100, BEAT-AUDIO-LINK, ASSET-REGISTER and SCENE-FILL DONE at pinned shas for scope.video,scope.unit,scope.beat"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "visuals checks absent (HELD naming SCHEMA-CHANGE); asset not registered; beat scene not filled; duplicate asset already on beat"
inputs: ["unit file @sha", "final PDF @sha", "asset manifest entry @sha", "standards visual, structure"]
output: "one element in beats[<beat_index>].visuals[] with exact shape {id, asset, layer, position, appear:{anchor,off}, leave:{anchor,off}}: id unique in unit, asset in manifest, anchor a word in this unit, off a named standard, layer/position enumerated by standards"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "check_all exits 0 with visuals checks (asset in manifest, anchor resolves, off names a standard, layer/position enumerated, id unique, no duplicate asset on beat, malformed shape refused), then non-maker yes/no per field"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.video, scope.unit, scope.scene, scope.beat", "source=[final PDF @sha, asset manifest entry @sha, unit file @sha]", "target_files=[<unit_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[/unit/beats/<beat_index>/visuals/<element_index>]", "may_create_paths=[/unit/beats/<beat_index>/visuals/<element_index>]", "resolve={video_config, unit_file, lead_inbox, beat_index, element_index, element_id, before_dir, after_dir}"]
info_flow: "assets->JSON"
compartment: beat
deliverables: [{"kind": "json_path", "path": "<unit_file>#/unit/beats/<beat_index>/visuals/<element_index>", "check": "python3 plans/core/compartments/check_all.py --config <video_config>"}, {"kind": "json_path", "path": "<unit_file>#/unit/beats/<beat_index>/visuals/<element_index>", "check": "python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit_file> --before-dir <before_dir> --after-dir <after_dir>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require beat,element,anchor,result --words result:3"}]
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
Add exactly one visual element. Element shape is fixed above; every field validates against visual/structure standards cited in the note. HELD naming SCHEMA-CHANGE until visuals checks exist; never a named check that cannot run.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. final PDF panel for this beat
2. asset manifest entry
3. beat audio words (anchors)
4. standards visual, structure

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Snapshot before_dir (1 min).
3. Write the element with exact shape (4 min); appear/leave anchors name words in this unit, offs name standards.
4. check_all + jobs.py check exit 0 (2 min); note via asset_checks.
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly target_files; JSON diff inside target_paths plus may_create_paths.
- check_all visuals checks exit 0
- diff-scope exit 0 with resolved dirs
- hq note passes asset_checks note --instance with beat, element, anchor

## 5. Report + git stamp
Subject: `<instance_id> visual added`
Trailers: `Job-Type: BEAT-VISUAL-ADD@v3` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Visuals checks missing at claim: HELD naming SCHEMA-CHANGE.
