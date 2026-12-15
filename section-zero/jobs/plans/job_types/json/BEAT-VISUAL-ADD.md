---
type_id: BEAT-VISUAL-ADD
title: "Add one visual element to one beat"
group: json
subgroup: visual-line-asset-ready
version: 9
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "visual-line", "beat", "atomic", "asset-ready"]
ready_when: "visual_checks probe exits 0 (exact {id,asset,time} shape, std-only appear off from visual/structure groups, bounded numeric and resolved std offs [-30,30]s, duplicate std names refused even when a row value is non-numeric/bool/missing, leave resolving in unit (unresolvable leave refuses) strictly after the resolved appear, visual-kind manifest entry, add-one and note plants all refuse) AND PDF-FINAL100, BEAT-AUDIO-LINK, ASSET-REGISTER, SCENE-FILL and VIDEO-CREATE DONE at pinned shas for scope.video,scope.unit,scope.beat (VIDEO-CREATE produces video_config and standards_file)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "visual_checks probe fails (HELD naming SCHEMA-CHANGE); asset not registered as a visual-kind manifest entry with a path; beat scene not filled; duplicate asset already on beat; anchor word not a word item of this beat; video_config/standards_file absent from source at pinned shas"
inputs: ["unit file @sha", "final PDF @sha (PDF-FINAL100)", "asset manifest @sha with the visual-kind asset entry (ASSET-REGISTER)", "beat word table @sha (BEAT-AUDIO-LINK)", "video_config @sha and standards_file @sha (VIDEO-CREATE; std off names resolve only from its visual/structure groups)", "standards visual, structure (std off names)"]
output: "one element in beats[<beat_index>].visual.layers[] (compartments/3; never beats[].visuals[]) with exact shape {id, asset, time:[appear, leave]} and no extra keys at any level: id unique in unit, asset a visual-kind (image|video|3d) manifest entry with non-empty path used once on the beat, appear exactly {word:<anchor_word on this beat, 0<=t0<t1, unique word ids>, off:\"std:<name>\"} with the name in the visual/structure standards groups, leave a number inside the beat container or an exact pointer resolving in this unit strictly after the resolved appear (leave at/before appear and unresolvable leave pointers refuse), finite numeric offs and resolved std offs within [-30,30]s, duplicate std names in the visual/structure groups refuse"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "visual_checks probe exits 0; container_checks bound --config <video_config> --target <unit_file> --unit-id <unit_id> exits 0 (bound to this unit file: empty units list and a config pointing elsewhere refuse, missing sibling units are reported not failed); visual_checks element proves exact shape, visual-kind manifest entry, anchor on this beat, std names from visual/structure groups only with duplicate std names refused even when a row value is non-numeric/bool/missing, both visual and structure groups present as lists of rows, and resolved std offs bounded [-30,30]s, resolved leave strictly after resolved appear (unresolvable leave refuses); jobs.py check lists all three target_files plus visual_checks changed (no duplicates) and add-one (element/asset absent before, layer count +1, before/after dirs required); visual_checks note --standards binds beat/element/anchor/asset/leave to the unit, re-proves leave resolves and is after appear, resolved std offs bounded, duplicate std names refused even when a row value is non-numeric/bool/missing, and refuses duplicate/contradictory key lines in indented, list-item, quoted, bold, equals-sign, heading, table, checkbox, zero-width/BOM, link-reference and bare-table forms, plus bold/heading plain FAILED lines and the named failure phrasings (FAILED/fail/error/blocked/unsuccessful/unsuccessfully/unable/could-not/did-not-add/nothing-added/not-added/no-layer-added) and contradictory lines (result truth beyond those named phrasings is reviewer-only); then non-maker yes/no per field"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.video, scope.unit, scope.scene, scope.beat", "source=[final PDF @sha, asset manifest @sha, unit file @sha, beat word table @sha, video_config @sha, standards_file @sha]", "target_files=[plans/job_instances/<instance_id>.md, <unit_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[/unit/beats/<beat_index>/visual/layers/<element_index>]", "may_create_paths=[/unit/beats/<beat_index>/visual/layers/<element_index>]", "resolve={video_config, standards_file, unit_file, unit_id, lead_inbox, beat_id, beat_index, element_index, element_id, asset_id, manifest_file, anchor_word, before_dir, after_dir (snapshot dirs holding every target_file at its repo-relative path: <dir>/<target_file>, never flat by basename)}"]
info_flow: "assets->JSON"
compartment: beat
deliverables: [{"kind": "json_path", "path": "<unit_file>#/unit/beats/<beat_index>/visual/layers/<element_index>", "check": "python3 plans/core/jobs/visual_checks.py probe && python3 plans/core/jobs/container_checks.py bound --config <video_config> --target <unit_file> --unit-id <unit_id>"}, {"kind": "json_path", "path": "<unit_file>#/unit/beats/<beat_index>/visual/layers/<element_index>", "check": "python3 plans/core/jobs/visual_checks.py element <unit_file> --beat <beat_id> --element <element_id> --asset <asset_id> --manifest <manifest_file> --anchor <anchor_word> --standards <standards_file>"}, {"kind": "json_path", "path": "<unit_file>#/unit/beats/<beat_index>/visual/layers/<element_index>", "check": "python3 plans/core/jobs/visual_checks.py changed --changed <unit_file>,plans/job_instances/<instance_id>.md,plans/hq/<lead_inbox>/<instance_id>-submit.md --expect <unit_file>,plans/job_instances/<instance_id>.md,plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit_file>,plans/job_instances/<instance_id>.md,plans/hq/<lead_inbox>/<instance_id>-submit.md --before-dir <before_dir> --after-dir <after_dir> && python3 plans/core/jobs/visual_checks.py add-one --before-dir <before_dir> --after-dir <after_dir> --unit-file <unit_file> --beat <beat_id> --element <element_id> --asset <asset_id>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/visual_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --unit <unit_file> --manifest <manifest_file> --beat <beat_id> --element <element_id> --anchor <anchor_word> --standards <standards_file>"}]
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
2. asset manifest entry at its pinned sha (verify sha; visual kind + non-empty path)
3. unit file and beat word table at their pinned shas (verify both against source; anchor word on this beat with 0<=t0<t1)
4. video_config and standards_file at their pinned shas (verify both against source; VIDEO-CREATE produced them; std names only from visual/structure groups)
5. standards visual, structure

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Probe + snapshot (1 min): `python3 plans/core/jobs/visual_checks.py probe` exits 0 (else HELD naming SCHEMA-CHANGE); verify final PDF, manifest, unit file, beat word table, video_config and standards_file shas against source; snapshot before_dir (required) and plan after_dir, both laid out as repo-relative target_file paths (each snapshot file at <dir>/<repo-relative target_file path>, e.g. <before_dir>/plans/job_instances/<instance_id>.md and <before_dir>/<unit_file>; a flat basename layout crashes jobs.py check and is not the layout).
3. Write the layer with exact shape {id, asset, time:[{word:<anchor_word>, off:"std:<name>"}, leave]} and no extra keys (3 min); anchor is a word of this beat, appear off names a visual/structure standard, leave resolves in this unit strictly after the resolved appear (unresolvable leave refuses), finite numeric offs and resolved std offs within [-30,30]s, no duplicate std names.
4. container_checks bound (bound to <unit_file>/<unit_id>) + visual_checks element + changed/jobs.py check over all three target_files + add-one + note exit 0 (2 min); note result truth beyond the named failure phrasings is reviewer-only.
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly target_files; JSON diff inside target_paths plus may_create_paths.
- visual_checks probe exit 0 (exact shape, bounded finite numeric and resolved std offs, duplicate std names refused even when a row value is non-numeric/bool/missing, group-only std names, leave-at/before-appear, unresolvable-leave and add-one/note plants refuse)
- container_checks bound exit 0 bound to <unit_file> (empty units list refuses; missing siblings reported, not failed; ghost leave in target fails)
- visual_checks element exit 0: exact {id,asset,time}, visual-kind manifest entry with path, anchor on this beat, resolved std offs within [-30,30]s, duplicate std names refused even when a row value is non-numeric/bool/missing, both visual/structure groups present as lists of rows, leave resolves in unit strictly after resolved appear, no visuals[] key
- changed + jobs.py check exit 0 listing all three target_files with no duplicates; add-one exit 0: element/asset absent before, layer count +1, before/after dirs present
- hq note passes visual_checks note --standards: beat/element/anchor/asset/leave equal unit/manifest reality, leave resolves and is after appear, resolved std offs bounded and duplicate std names refused even when a row value is non-numeric/bool/missing, named failure phrasings (FAILED/unsuccessful/unsuccessfully/nothing-added and kin) and contradictory/duplicate key lines in indented, list-item, quoted, bold, equals-sign, heading, table, checkbox, zero-width/BOM, link-reference and bare-table forms, plus bold/heading plain FAILED lines refuse; result truth beyond those phrasings is reviewer-only

## 5. Report + git stamp
Subject: `<instance_id> visual added`
Trailers: `Job-Type: BEAT-VISUAL-ADD@v9` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- visual_checks probe fails at claim: HELD naming SCHEMA-CHANGE.
