---
type_id: BEAT-CHOREO-ADD
title: "Add one motion or pulse on an element, anchored to a word"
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
ready_when: "HELD until the player renders beat choreo[] (SCHEMA-CHANGE plan job; compartments_core C29 choreo checks landed 2026-12-15): then BEAT-VISUAL-ADD DONE for the target element and PDF-FINAL100 DONE at pinned shas, and visual standards carry pulse_min_spacing_s and pulse_duration_s"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "player does not render choreo[] yet (HELD naming SCHEMA-CHANGE); choreo checks absent from compartments_core (probe: grep -q C29 plans/core/compartments/compartments_core.py); target element not a visual.layers id on the beat; anchor word not in beat audio words, or pulse anchor not a stressed onset; kind camera (camera is scene depth); pulse standards missing (STOP)"
inputs: ["unit file @sha", "final PDF @sha", "standards visual (pulse_min_spacing_s, pulse_duration_s), structure"]
output: "one item in beats[<beat_index>].choreo[] with exact shape {target, kind: motion|pulse, anchor:{word,off}, duration}: target is a visual.layers element id on this beat, anchor word is in the beat audio words, off/duration are numbers or std:<name>, pulse only on a stressed onset (word stressed: true), once per target and mention, pulses at least pulse_min_spacing_s apart and at most pulse_duration_s long — all refused by compartments_core C29 when violated, camera kind included"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "check_all exits 0 with C29 choreo checks (target is a layer on the beat, kind motion|pulse camera refused, anchor word in beat, off/duration number or std:<name>, pulse stressed-onset once with pulse_min_spacing_s spacing and pulse_duration_s cap, malformed shape refused), then non-maker yes/no recorded in the note bound to target, anchor and reviewer run"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.video, scope.unit, scope.scene, scope.beat", "source=[final PDF @sha, unit file @sha]", "target_files=[<unit_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[/unit/beats/<beat_index>/choreo/<choreo_index>]", "may_create_paths=[/unit/beats/<beat_index>/choreo/<choreo_index>]", "resolve={video_config, unit_file, lead_inbox, beat_index, choreo_index, target_element, choreo_kind, anchor_word, reviewer_run, maker_run, before_dir, after_dir}"]
info_flow: "assets->JSON"
compartment: beat
deliverables: [{"kind": "json_path", "path": "<unit_file>#/unit/beats/<beat_index>/choreo/<choreo_index>", "check": "python3 plans/core/compartments/check_all.py --config <video_config>"}, {"kind": "json_path", "path": "<unit_file>#/unit/beats/<beat_index>/choreo/<choreo_index>", "check": "python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit_file> --before-dir <before_dir> --after-dir <after_dir>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && test '<reviewer_run>' != '<maker_run>' && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require target,kind,anchor,reviewer_verdict,reviewer_run,result --equal 'target=<target_element>;kind=<choreo_kind>;anchor=<anchor_word>;reviewer_run=<reviewer_run>' --words result:3"}]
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
Add exactly one choreo item. Camera moves are scene depth and refused by compartments_core C29, not by prose. The choreo[] shape is reconciled with compartments/3 (beat choreo[], target a visual.layers id, anchor a beat word); HELD naming SCHEMA-CHANGE until the player renders choreo[].

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. beat visual.layers[] element ids (the only legal targets)
2. beat audio words with stressed onsets marked stressed: true
3. standards visual pulse_min_spacing_s + pulse_duration_s, structure

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Snapshot before_dir; probe the choreo checks exist: grep -q C29 plans/core/compartments/compartments_core.py, else HELD naming SCHEMA-CHANGE (1 min).
3. Write the choreo item exact shape {target, kind, anchor:{word,off}, duration} (3 min).
4. check_all (C29 choreo checks) + jobs.py check exit 0 (2 min); note via asset_checks with target, kind, anchor and reviewer_run bound to this instance and reviewer_run != maker_run.
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly target_files; JSON diff inside target_paths plus may_create_paths.
- check_all C29 choreo checks exit 0: exact shape, kind motion|pulse (camera refused), target a visual.layers id on the beat, anchor word in the beat, off/duration number or std:<name>, pulse on a stressed onset once, spacing at least pulse_min_spacing_s, duration at most pulse_duration_s
- diff-scope exit 0 with resolved dirs
- hq note passes asset_checks with target, kind, anchor and reviewer_run equal this instance's values, reviewer_verdict yes/no, and reviewer_run != maker_run

## 5. Report + git stamp
Subject: `<instance_id> choreo added`
Trailers: `Job-Type: BEAT-CHOREO-ADD@v4` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Player does not render choreo[] yet, or choreo checks missing at claim: HELD naming SCHEMA-CHANGE.
