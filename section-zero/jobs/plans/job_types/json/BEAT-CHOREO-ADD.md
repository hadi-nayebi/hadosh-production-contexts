---
type_id: BEAT-CHOREO-ADD
title: "Add one motion or pulse on an element, anchored to a word"
group: json
subgroup: visual-line-asset-ready
version: 8
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "visual-line", "beat", "atomic", "asset-ready"]
ready_when: "HELD until SCHEMA-CHANGE lands player choreo rendering AND the runnable probe exits 0: grep -q choreo <player_file> (player_file=plans/context/compartment_player.js pinned in source; a C29 grep alone never unholds); then BEAT-VISUAL-ADD DONE for the target element, PDF-FINAL100 DONE, VIDEO-CREATE DONE producing video_config, and AUD-WORD-ONSETS DONE producing the word table whose stressed onsets carry stressed: true (copied inline by BEAT-AUDIO-LINK; a pulse whose anchor word lacks stressed: true is HELD naming AUD-WORD-ONSETS), all at pinned shas in source including video_config and its flat standards file; visual standards carry top-level flat positive pulse_min_spacing_s and pulse_duration_s (nested standards wrapper or non-positive values STOP)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "player probe grep -q choreo <player_file> exits nonzero (HELD naming SCHEMA-CHANGE); choreo checks absent (grep -q C29 plans/core/compartments/compartments_core.py); target element not a visual.layers id on the beat; anchor word not in beat audio words, or pulse anchor word item stressed is not true (HELD naming AUD-WORD-ONSETS, its producer); kind camera (scene depth); flat positive pulse standards missing or nested in a standards wrapper (STOP); negative beat_index/choreo_index"
inputs: ["unit file @sha", "final PDF @sha", "video_config @sha (VIDEO-CREATE) listing this unit_file, its flat standards file @sha (pulse_min_spacing_s, pulse_duration_s as top-level flat positive numbers, never a nested standards wrapper or grouped STANDARDS.draft.json)", "player_file @sha (SCHEMA-CHANGE choreo rendering)", "beat word table @sha (AUD-WORD-ONSETS stressed: true marks, BEAT-AUDIO-LINK inline)", "standards visual, structure"]
output: "exactly one appended item at beats[<beat_index>].choreo[<choreo_index>] exact shape {target, kind: motion|pulse, anchor:{word,off}, duration} bound to minted target/kind/anchor by json_checks choreo-add (add-one vs before_unit_file (only an absent choreo key is the empty list; a present-but-not-a-list choreo on either side, falsy {}, \"\" or 0 included, refuses), prior items and rest of document identical, finite off/duration inside the beat, NaN/Infinity/duplicate keys refused, non-negative beat/choreo indexes, config+standards sha-pinned and config lists this unit, check_all exit 0 with C29); pulse only on stressed: true onset, once per target+mention, spacing/duration caps from pinned top-level flat positive standards (nested wrapper and non-positive values refuse for motion and pulse alike)"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "non-maker reruns choreo-add + jobs.py check + note check; reviewer_verdict and reviewer_run are filled by the reviewer in the review step (never minted, never in the maker submit note), reviewer_run != maker_run checked there; maker note proves target/kind/anchor bound, and asset_checks note --forbid reviewer_verdict,reviewer_run --no-failed refuses duplicate keys, reviewer keys and contradictory result/status lines in bullet/blockquote/bold/equals-sign/case-variant/indented/heading/table/checkbox/hyphenated/spaced forms, refuses any verdict/lifecycle/state FAILED or non-positive status/outcome line and a negated positive result (NOT DONE, not completed), and requires a positive result line; jobs.py check lists target_files comma-joined after --changed"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.video, scope.unit, scope.scene, scope.beat", "source=[final PDF @sha, unit file @sha, video_config @sha, standards_file @sha, player_file @sha, word table @sha]", "target_files=[<unit_file>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[/unit/beats/<beat_index>/choreo/<choreo_index>]", "may_create_paths=[/unit/beats/<beat_index>/choreo, /unit/beats/<beat_index>/choreo/<choreo_index>] (creating choreo itself on a first add is allowed; choreo_index = append index = prior choreo count)", "resolve={video_config, video_config_sha256=<full sha256 of video_config bytes at mint>, standards_file=<flat standards file the config names>, standards_sha256=<full sha256 of standards_file bytes>, player_file, unit_file, before_unit_file=<unit file extracted at source sha by OPS-INSTANCE-CREATE, never worker-supplied>, lead_inbox, beat_index, choreo_index, target_element, choreo_kind, anchor_word, before_dir, after_dir} (no reviewer_run/reviewer_verdict: reviewer fills those in review)"]
info_flow: "assets->JSON"
compartment: beat
deliverables: [{"kind": "json_path", "path": "<unit_file>#/unit/beats/<beat_index>/choreo/<choreo_index>", "check": "python3 plans/core/jobs/json_checks.py choreo-add --before <before_unit_file> --after <unit_file> --beat-index <beat_index> --choreo-index <choreo_index> --target <target_element> --kind <choreo_kind> --anchor-word <anchor_word> --config <video_config> --config-sha256 <video_config_sha256> --standards-file <standards_file> --standards-sha256 <standards_sha256>"}, {"kind": "json_path", "path": "<unit_file>#/unit/beats/<beat_index>/choreo/<choreo_index>", "check": "python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit_file>,plans/job_instances/<instance_id>.md,plans/hq/<lead_inbox>/<instance_id>-submit.md --before-dir <before_dir> --after-dir <after_dir>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require target,kind,anchor,result --equal 'target=<target_element>;kind=<choreo_kind>;anchor=<anchor_word>' --words result:3 --forbid reviewer_verdict,reviewer_run --no-failed"}]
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
1. beat visual.layers[] element ids (only legal targets); beat audio words, stressed onsets stressed: true (AUD-WORD-ONSETS producer, BEAT-AUDIO-LINK inline copy)
2. video_config + pinned flat standards file (pulse_min_spacing_s + pulse_duration_s), player_file, standards visual+structure

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Snapshot before_dir (before_unit_file is the mint extraction at source sha); run player probe grep -q choreo <player_file> and grep -q C29 plans/core/compartments/compartments_core.py, either nonzero = HELD naming SCHEMA-CHANGE (1 min).
3. Append exactly one choreo item at choreo_index exact shape {target, kind, anchor:{word,off}, duration} bound to minted target/kind/anchor, finite off/duration inside the beat; creating choreo[] itself allowed via may_create_paths only when the choreo key is absent (a present non-list choreo, even falsy {}, "" or 0, refuses in choreo-add) (3 min).
4. Run choreo-add (add-one, minted binding, pinned config/standards, check_all C29) + jobs.py check with the target_files comma-joined after --changed (no spaces: the space-separated form exits 2) + maker note (target/kind/anchor bound, a positive result line e.g. `result: DONE choreo item added`, --forbid reviewer_verdict,reviewer_run --no-failed) exit 0 (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly target_files; JSON diff inside target_paths plus may_create_paths.
- choreo-add exit 0: count +1 append (only an absent choreo key counts as the empty list; present-but-not-a-list choreo on either side refuses), prior items/rest identical, item bound to minted target/kind/anchor, exact anchor {word,off}, finite inside-beat off/duration, NaN/Infinity/duplicate keys refused, config sha-pinned listing this unit, standards sha-pinned top-level flat positive (nested wrapper/non-positive refuse), non-negative beat/choreo indexes, check_all C29 exit 0
- jobs.py check exit 0 with every target_file comma-joined after --changed (no spaces), including job instance file; may_create_paths covers creating choreo itself when absent
- maker hq note passes asset_checks note --forbid reviewer_verdict,reviewer_run --no-failed (target/kind/anchor equal minted; duplicate keys, reviewer keys and contradictory result/status lines refused in bullet, blockquote, bold, equals-sign, case-variant, indented, heading, table, checkbox, hyphenated and spaced forms; verdict/lifecycle/state FAILED and non-positive status/outcome refused; negated positive result (NOT DONE, not completed) refused; result line positive); reviewer fields filled by reviewer in review

## 5. Report + git stamp
Subject: `<instance_id> choreo added`
Trailers: `Job-Type: BEAT-CHOREO-ADD@v8` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Player probe or C29 probe nonzero: HELD naming SCHEMA-CHANGE. Pulse anchor lacks stressed: true: HELD naming AUD-WORD-ONSETS.
