---
type_id: BEAT-CREATE
title: "Create the beat containers for one unit"
group: json
subgroup: containers-A1
version: 9
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "container", "beat", "atomic", "transcript-ready"]
ready_when: "UNIT-CREATE DONE for this unit (unit file at sha with empty beats[]) AND the unit's TRANSCRIPT_LOCKED.md present at the source sha with beat-id lines (Hadi's lock, or the newest TX-AMEND DONE at that sha when the transcript was amended) AND no TX-AMEND instance open on that transcript AND VIDEO-CREATE DONE producing video_config, timing_standards and the player_file pin for this video (bound/empty-play/beat-note never resolve against a worker-chosen stand-in)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "transcript not locked; beats already present (claim guard `json_checks.py len /unit/beats --equal 0` refuses: never append)"
inputs: ["unit file @sha (beats[] empty, from UNIT-CREATE)", "the unit's TRANSCRIPT_LOCKED.md @sha (Hadi's lock or newest TX-AMEND; beat table, first column = beat ids in order)", "video_config + timing_standards + player_file @sha (from VIDEO-CREATE)"]
output: "/unit/beats = one container per locked beat id, in order: {id, scene_id: null, state: \"empty\", text: {}, audio: {}, visual: {}, choreo: [], meta: {}}; scene_id stays null until SCENE-CREATE assigns its range; the unit file keeps the exact UNIT-CREATE shape (top keys schema/unit, unit keys id/title/scenes/beats, scenes []) before and after"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "beats-empty, bound and empty-play exit 0; beats-empty requires the exact UNIT-CREATE unit shape on before and after (top keys schema/unit, unit keys id/title/scenes/beats, scenes []); empty-play/beat-note sha256-pin player_file and timing_standards bytes from resolve (empty/mismatched pin refuses), empty-play validates the timing-standards/1 schema and probes the pinned player with mutated documents whose opens/durations/points must respond (fabricated timing standards and an echo player, even one fabricating open/duration/points fields, refuse even pinned to their own sha); beats-empty/beat-map refuse a second beat-header table in the locked transcript instead of dropping its beats and compares resolved beat ids as a set (numeric ids keep locked order); beat-note pins the submit note to reality (beat_ids = beat-map output, created_sha = unit blob sha, source_shas = transcript+config blob shas, player = pinned player_file) and refuses duplicate/contradictory key lines in capital/indented/bullet/heading/table/checkbox/hyphenated/bare forms, verdict/lifecycle FAILED, a non-positive outcome, and a negated or nothing-created result; empty/missing transcript_sha refuses in beats-empty and beat-note; bound refuses duplicate config keys; the non-maker reruns all four from fresh git"
film_or_system: film
skills_to_load: []
standards_groups: ["structure", "transcript"]
instance_fill: ["scope.unit", "source=[unit file @sha, TRANSCRIPT_LOCKED.md @sha, video_config @sha, timing_standards @sha, player_file @sha]", "target_files=[plans/job_instances/<instance_id>.md, <unit_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[/unit/beats]", "may_create_paths=[/unit/beats/*]", "resolve={unit_file, unit_id, transcript_locked, transcript_sha=<git blob sha of TRANSCRIPT_LOCKED.md at the source pin>, video_config, timing_standards, timing_standards_sha256=<full sha256 of timing_standards bytes at mint>, player_file, player_sha256=<full sha256 of player_file bytes at mint>, before_dir=<directory holding the before copy of unit_file at the source sha, extracted by OPS-INSTANCE-CREATE, never worker-supplied>, lead_inbox}"]
info_flow: "transcript"
compartment: unit
deliverables: [{"kind": "json_path", "path": "<unit_file>#/unit/beats", "check": "python3 plans/core/jobs/container_checks.py beats-empty <unit_file> --transcript <transcript_locked> --transcript-sha <transcript_sha> --unit-id <unit_id> --before <before_dir>/<unit_file>"}, {"kind": "file", "path": "<unit_file>", "check": "python3 plans/core/jobs/container_checks.py bound --config <video_config> --target <unit_file> --unit-id <unit_id> --defer C17"}, {"kind": "file", "path": "<unit_file>", "check": "python3 plans/core/jobs/container_checks.py empty-play <unit_file> --standards <timing_standards> --player <player_file> --player-sha256 <player_sha256> --standards-sha256 <timing_standards_sha256>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py beat-note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --unit <unit_file> --transcript <transcript_locked> --config <video_config> --player <player_file> --transcript-sha <transcript_sha> --player-sha256 <player_sha256> --standards <timing_standards> --standards-sha256 <timing_standards_sha256>"}]
hadi_verdict: false
git_schema: {"submit": {"requires": ["may_create_paths"], "refuses": ["audio_or_visual_filled"]}}  # overrides only; TEMPLATE + groups/<group>.md default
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

# BEAT-CREATE — Create the beat containers for one unit

## 1. Start
Create every beat container for one unit in one job (beats are cheap and must be ordered together). No values are filled here, and no scene is invented: scene_id is present and null (S3 link, assigned by SCENE-CREATE). The ids come from the locked transcript table by command, never a hand-typed list (T1).

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. <transcript_locked> at the source sha (beat table only; Hadi's lock or newest TX-AMEND)
2. <unit_file> at head
3. <video_config>, <timing_standards> and <player_file> from VIDEO-CREATE at sha
4. plans/context/COMPARTMENT_HIERARCHY.md beat rules at head

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Claim guard + ids (1 min): `python3 plans/core/jobs/json_checks.py len <unit_file> /unit/beats --equal 0` exits 0 (else CANCELLED: beats exist, never append); `container_checks.py beat-map <transcript_locked>` prints the ordered ids.
3. Write /unit/beats as one container per id: {"id", "scene_id": null, "state": "empty", "text": {}, "audio": {}, "visual": {}, "choreo": [], "meta": {}}; change nothing else: the file stays the exact UNIT-CREATE shape (top keys schema/unit, unit keys id/title/scenes/beats, scenes []) (2 min).
4. Run beats-empty (before copy at <before_dir>/<unit_file>; exact UNIT-CREATE shape on both sides), bound (C17 unit background deferred to SCENE-FILL, which sets the background or void state; duplicate config keys refuse) and empty-play with --player-sha256 <player_sha256> --standards-sha256 <timing_standards_sha256> (the pinned bytes are the ones that ran; timing standards must carry the timing-standards/1 schema and the pinned player must resolve mutated probe documents with responding opens/durations/points, so a fake/echo player (even fabricating those fields) or fabricated timing standards refuse even at their own pin; a second beat table in the locked transcript refuses; resolved beat ids compare as a set, numeric ids included); write the note with instance, beat_ids (beat-map output, comma-joined), player (<player_file>), created_sha (git blob sha of <unit_file>), source_shas (<transcript_locked> blob sha,<video_config> blob sha) and `empty_play: yes`; beat-note with the same sha256 pins must exit 0, an all-x note and duplicate/contradictory key lines in capital/indented/bullet/heading/table/checkbox/hyphenated/bare form, verdict/lifecycle FAILED, a non-positive outcome and a negated result refuse (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- The submit commit touches exactly `target_files` plus this instance's own job file; the unit diff stays inside /unit/beats (was empty, now the containers).
- beats-empty exit 0: exact UNIT-CREATE shape on before and after (top keys exactly schema/unit, unit keys exactly id/title/scenes/beats, scenes the empty list), schema compartments/3 and /unit/id equals scope.unit, duplicate JSON keys refused, transcript argument is TRANSCRIPT_LOCKED.md at the pinned transcript_sha (empty/missing transcript_sha refuses, never disables the pin), exactly one beat table in the locked transcript (a second beat-header table refuses, its beats never silently dropped), beat ids plain (no comma, no surrounding whitespace) equal the locked table in order and unique, every container exactly the empty shape with scene_id null, nothing outside /unit/beats changed, beats were empty before (before copy at <before_dir>/<unit_file> from resolve)
- bound exit 0 on the created file (document /unit/id bound to unit_id, config loaded with duplicate keys refused) with only the missing-background C17 (value null) deferred to SCENE-FILL; a two-background C17 is never deferred
- empty-play ran the pinned --player <player_file> (never the default) with --player-sha256 <player_sha256> and --standards-sha256 <timing_standards_sha256> matching those files' bytes (empty/mismatched pin refuses; timing standards carry the timing-standards/1 schema with numeric offsets, every resolved beat carries the real player open/duration/points fields, and mutated probe documents resolve with opens/durations/points responding to silent/pause/lead/take/word/std-offset changes, so fabricated timing standards and an echo player (even fabricating open 0/duration 0/points {}) refuse even pinned to their own sha; the player must resolve this unit and its beat ids, compared as a set so numeric ids 10,2 keep locked order) and empty_play: yes recorded in the note
- beat-note exit 0 with --player-sha256/--standards-sha256 pins matching player_file/timing_standards bytes and a non-empty transcript_sha: one submit note, one check; beat_ids/created_sha/source_shas/player pinned to the locked table at transcript_sha, the unit bytes, the source bytes and a player file that resolves (symlinks followed) to a non-empty .js defining resolveCompartments and compartmentsToScene; duplicate/contradictory key lines in capital/indented/bullet/bold/equals/heading/table/checkbox/hyphenated/bare form, a contradictory result/status/verdict/lifecycle FAILED line, a non-positive outcome and a negated or nothing-created result refuse; timing standards shape validated

## 5. Report + git stamp
Subject: `<instance_id> create beats for one unit`
Trailers: `Job-Type: BEAT-CREATE@v9` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
