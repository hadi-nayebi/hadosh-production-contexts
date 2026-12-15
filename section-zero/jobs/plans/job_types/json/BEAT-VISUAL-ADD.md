---
type_id: BEAT-VISUAL-ADD
title: "Add one visual element to one beat"
group: json
subgroup: visual-line-asset-ready
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "visual-line", "beat", "atomic", "asset-ready"]
ready_when: "visual_checks probe exits 0 (runnable HELD gate: compartments_core reads beat.visual.layers and the element/note checks refuse ghost anchor, unknown std, duplicate asset and visuals[]) AND PDF-FINAL100, BEAT-AUDIO-LINK, ASSET-REGISTER and SCENE-FILL DONE at pinned shas for scope.video,scope.unit,scope.beat"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "visual_checks probe fails (HELD naming SCHEMA-CHANGE); asset not registered in the manifest; beat scene not filled; duplicate asset already on beat; anchor word not in this unit"
inputs: ["unit file @sha", "final PDF @sha (PDF-FINAL100)", "asset manifest @sha with the asset entry (ASSET-REGISTER)", "beat word table @sha (BEAT-AUDIO-LINK)", "standards visual, structure (std off names)"]
output: "one element in beats[<beat_index>].visual.layers[] (the compartments/3 shape the core checker and player already read; never beats[].visuals[]) with exact shape {id, asset, time:[appear, leave]}: id unique in unit, asset a manifest entry used once on the beat, appear={word:<anchor_word>, off:\"std:<name>\"}, leave a pointer or number in the same unit, every off naming a standard"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "visual_checks probe exits 0; check_all exits 0 (core reads the layer: anchor resolves C08, std off exists C14, id unique C15); visual_checks element proves asset in manifest, no duplicate asset on beat, appear anchored at the resolved word; visual_checks note binds beat/element/anchor/asset to the unit and manifest; then non-maker yes/no per field"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.video, scope.unit, scope.scene, scope.beat", "source=[final PDF @sha, asset manifest @sha, unit file @sha]", "target_files=[plans/job_instances/<instance_id>.md, <unit_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[/unit/beats/<beat_index>/visual/layers/<element_index>]", "may_create_paths=[/unit/beats/<beat_index>/visual/layers/<element_index>]", "resolve={video_config, unit_file, lead_inbox, beat_id, beat_index, element_index, element_id, asset_id, manifest_file, anchor_word, standards_file, before_dir, after_dir}"]
info_flow: "assets->JSON"
compartment: beat
deliverables: [{"kind": "json_path", "path": "<unit_file>#/unit/beats/<beat_index>/visual/layers/<element_index>", "check": "python3 plans/core/jobs/visual_checks.py probe && python3 plans/core/compartments/check_all.py --config <video_config>"}, {"kind": "json_path", "path": "<unit_file>#/unit/beats/<beat_index>/visual/layers/<element_index>", "check": "python3 plans/core/jobs/visual_checks.py element <unit_file> --beat <beat_id> --element <element_id> --asset <asset_id> --manifest <manifest_file> --anchor <anchor_word> --standards <standards_file>"}, {"kind": "json_path", "path": "<unit_file>#/unit/beats/<beat_index>/visual/layers/<element_index>", "check": "python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit_file> --before-dir <before_dir> --after-dir <after_dir>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/visual_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --unit <unit_file> --manifest <manifest_file> --beat <beat_id> --element <element_id> --anchor <anchor_word>"}]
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
Add exactly one visual element as a beat.visual.layers[] layer, the compartments/3 schema that exists; beats[].visuals[] is refused by name because nothing reads it. Claimable only when the visual_checks probe exits 0; if the probe fails the job is HELD naming SCHEMA-CHANGE, never a named check that cannot run.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. final PDF panel for this beat at its pinned sha (verify sha against source before writing)
2. asset manifest entry at its pinned sha (verify sha against source before writing)
3. beat audio words (anchors)
4. standards visual, structure

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Probe + snapshot (1 min): `python3 plans/core/jobs/visual_checks.py probe` exits 0 (else HELD naming SCHEMA-CHANGE); verify final PDF and manifest shas against source; snapshot before_dir.
3. Write the layer with exact shape {id, asset, time:[{word:<anchor_word>, off:"std:<name>"}, leave]} (3 min); anchor names a word in this unit, offs name standards.
4. check_all + visual_checks element + jobs.py check exit 0 (2 min); note via visual_checks note (beat/element/anchor/asset checked against unit and manifest, not word count).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly target_files; JSON diff inside target_paths plus may_create_paths.
- visual_checks probe exit 0 (claimable measured, not prose)
- check_all exit 0 with the layer read by compartments_core (anchor, std off, unique id)
- visual_checks element exit 0: asset in manifest, no duplicate asset on beat, appear anchored at <anchor_word>, no visuals[] key
- diff-scope exit 0 with resolved dirs
- hq note passes visual_checks note: beat, element, anchor and asset equal the unit/manifest reality

## 5. Report + git stamp
Subject: `<instance_id> visual added`
Trailers: `Job-Type: BEAT-VISUAL-ADD@v4` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- visual_checks probe fails at claim: HELD naming SCHEMA-CHANGE.
