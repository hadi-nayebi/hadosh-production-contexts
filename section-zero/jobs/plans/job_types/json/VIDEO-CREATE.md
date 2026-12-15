---
type_id: VIDEO-CREATE
title: "Create the video root file"
group: json
subgroup: containers-A0
version: 8
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "container", "video", "atomic", "no-input"]
ready_when: "the per-video config and the standards source exist at sha (OPS-PLAN-DAY DONE for this video) AND the config top-level pins reference as <name>@<sha> and player_origin as a strict https://<host> origin (valid host labels, no empty label or trailing dot, port 1-65535 if present, no path) for resolve at mint AND resolve.player = plans/context/compartment_player.js exists (the player empty-play will run) AND no video root file exists for this video"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "the video root file already exists (claim guard `test ! -e` refuses); the config root does not point at the target file; resolve.reference/player_origin differ from the config top-level reference/player_origin, or reference is not <name>@<7-64 hex> or player_origin is not a strict https origin (UNIT-SCORE resolve requires both pinned here, bound to config not resolve alone); resolve.player is not plans/context/compartment_player.js or that file is missing/empty (video-note binds the note player line to it; /etc/passwd and nonexistent paths refuse)"
inputs: ["per-video config @sha (paths, unit list, root pointer, timing standards file, top-level reference <name>@<sha>, top-level player_origin strict https://<host>)", "standards source @sha (the four groups transcript, audio, visual, structure)", "compartment player plans/context/compartment_player.js and core plans/core/compartments/compartments_core.py (both resolved relative to container_checks.py, never cwd)"]
output: "<video_json> = {schema: compartments/3, video: {units: [], standards: <the four groups copied whole>, music: null}}; nothing else in the root; resolve.reference and resolve.player_origin equal the config top-level pins, recorded exactly once each in the submit note with created_sha/config_sha as full git blob sha1 of the created root/config bytes (container_checks video-note), with player exactly resolve.player (plans/context/compartment_player.js, the file empty-play ran), for downstream minting (UNIT-SCORE)"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/jobs/container_checks.py video-root <video_json> --standards <standards_file> exits 0, bound exits 0 (core plans/core/compartments/compartments_core.py resolved relative to container_checks.py, never cwd), empty-play --player <player> prints EMPTY-PLAY yes and container_checks.py video-note <note> --instance <instance_id> --config <video_config> --created <video_json> --reference <reference> --player-origin <player_origin> --player <player> exits 0 (exactly one pin/sha/player line each; shas are the full git blob sha1 of root/config; pins equal resolve AND config; strict https origin; player == resolve.player, existing .js defining resolveCompartments + compartmentsToScene); the non-maker reruns all from fresh git"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.video", "source=[per-video config @sha, standards source @sha]", "target_files=[<video_json>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[]", "may_create_paths=[/schema, /video, /video/units, /video/standards, /video/music]", "resolve={video_json, video_config, standards_file, timing_standards, lead_inbox, reference (= config top-level reference <name>@<sha>), player_origin (= config top-level player_origin strict https://<host>), player=plans/context/compartment_player.js}"]
info_flow: "conversation->standards"
compartment: video
deliverables: [{"kind": "file", "path": "<video_json>", "check": "python3 plans/core/jobs/container_checks.py video-root <video_json> --standards <standards_file>"}, {"kind": "file", "path": "<video_json>", "check": "python3 plans/core/jobs/container_checks.py bound --config <video_config> --target <video_json> --root"}, {"kind": "file", "path": "<video_json>", "check": "python3 plans/core/jobs/container_checks.py empty-play <video_json> --standards <timing_standards> --player <player>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/note_check.py plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require empty_play,player,created_sha,config_sha,reference,player_origin --equal 'empty_play=yes;player=<player>;reference=<reference>;player_origin=<player_origin>'"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py video-note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --config <video_config> --created <video_json> --reference <reference> --player-origin <player_origin> --player <player>"}]
hadi_verdict: false
git_schema: {"submit": {"requires": ["may_create_paths"], "refuses": ["unit_files_created"]}}  # overrides only; TEMPLATE + groups/<group>.md default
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

# VIDEO-CREATE — Create the video root file

## 1. Start
Create the root JSON for one video (S3: video.json points to unit files). It holds only the empty pointer list, the four standards groups and an empty music slot; never beats, scenes or film time (S2: audio is the only stored time). This instance also pins, at mint in resolve and exactly once each in the submit note, the comparison reference <name>@<sha> and beside it player_origin https://<host>, both equal to the config top-level pins (never resolve alone), which UNIT-SCORE resolve requires pinned by VIDEO-CREATE; neither value goes inside the root JSON.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. plans/context/COMPARTMENT_HIERARCHY.md (root rules) at head
2. plans/job_types/json/STRUCTURE_OPTIONS_PROPOSAL.md (option C) at head
3. <video_config> at the source sha (root pointer, unit list, timing standards file, top-level reference <name>@<sha>, top-level player_origin strict https://<host>)
4. plans/core/compartments/README.md (generic core; no video names in core)
5. plans/context/compartment_player.js (resolve.player) and plans/core/compartments/compartments_core.py (bound core), both script-relative to container_checks.py

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Claim guard (0.5 min): `test ! -e <video_json>` exits 0, the config root resolves to <video_json>, resolve.reference/player_origin equal the config top-level reference/player_origin, reference matches <name>@<7-64 hex> and player_origin is a strict https origin (valid host labels, no empty label/trailing dot, port 1-65535, no path); a root existing or the config pointing elsewhere → CANCELLED, a missing/malformed/mismatched pin → HELD naming it (never invent or repair a pin here).
3. Write <video_json> exactly as {"schema": "compartments/3", "video": {"units": [], "standards": <the transcript, audio, visual and structure groups copied whole from the standards source at sha>, "music": null}} — no schema_version key; timing offsets stay in the timing standards file the config names, never copied into the root (3 min).
4. Run video-root and bound (bound imports plans/core/compartments/compartments_core.py resolved relative to container_checks.py, never cwd, and names that path if missing; check_all core on this file, config root proven equal to the target, a missing root refused) until both exit 0 (1 min).
5. Run empty-play --player <player> through plans/context/compartment_player.js (resolve.player, the exact file the note must name); write the note with header `# <instance_id>-submit` and exactly one line each: `instance: <instance_id>`, `empty_play: yes`, `player: <player>`, `created_sha: <full git blob sha1 of <video_json> bytes>`, `config_sha: <full git blob sha1 of <video_config> bytes>`, `reference: <reference>` and `player_origin: <player_origin>`; run container_checks video-note --player <player> and note_check.py (instance bound, empty_play/player/reference/player_origin equal) until both exit 0 (1.5 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- The submit commit touches exactly `target_files` plus this instance's own job file; the new root's keys are inside `may_create_paths`; no unit file is created.
- video-root exit 0: schema compartments/3, units an empty list, standards equal to the source groups, music null, no beats/scenes/time/schema_version anywhere
- bound exit 0: the config root is this file and the core (plans/core/compartments/compartments_core.py, script-relative) finds 0 findings on it
- empty-play --player <player> yes through plans/context/compartment_player.js, recorded in the note as player exactly <player>
- video-note exit 0: exactly one instance/empty_play/player/created_sha/config_sha/reference/player_origin line each (duplicate contradictory pins refuse); created_sha and config_sha are full 40-hex git blob sha1 matching the created root and config bytes (fake shas refuse); reference/player_origin equal resolve AND the config top-level pins (an evil origin in note+resolve alone refuses); player_origin is a strict https origin (a..b, trailing dot and port 99999 refuse); player == resolve.player and that existing .js defines resolveCompartments + compartmentsToScene (/etc/passwd and nonexistent/player.js refuse)
- the `Schema-Version` trailer is the commit-stamp schema, not a JSON version; the JSON schema is only `schema: compartments/3`
- submit note also proven by note_check.py: header names the instance, instance line exact, empty_play=yes and player/reference/player_origin equal the resolved pins (a bare non-empty grep no longer passes)

## 5. Report + git stamp
Subject: `<instance_id> create video root`
Trailers: `Job-Type: VIDEO-CREATE@v8` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
