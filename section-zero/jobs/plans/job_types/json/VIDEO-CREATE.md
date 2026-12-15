---
type_id: VIDEO-CREATE
title: "Create the video root file"
group: json
subgroup: containers-A0
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "container", "video", "atomic", "no-input"]
ready_when: "the per-video config and the standards source exist at sha (OPS-PLAN-DAY DONE for this video) AND the config pins the comparison reference as <name>@<sha> and player_origin as https://<host> (origin only, no path) for resolve at mint AND no video root file exists for this video"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "the video root file already exists (claim guard `test ! -e` refuses); the config root does not point at the target file; resolve.reference is not <name>@<sha> or resolve.player_origin is missing or not an https://<host> origin (UNIT-SCORE resolve requires both pinned here)"
inputs: ["per-video config @sha (paths, unit list, root pointer, timing standards file, comparison reference <name>@<sha>, player_origin https://<host>)", "standards source @sha (the four groups transcript, audio, visual, structure)"]
output: "<video_json> = {schema: compartments/3, video: {units: [], standards: <the four groups copied whole>, music: null}}; nothing else in the root; resolve.reference (<name>@<sha>) and resolve.player_origin (https://<host>) pinned at mint beside each other and recorded verbatim in the submit note for downstream minting (UNIT-SCORE)"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/jobs/container_checks.py video-root <video_json> --standards <standards_file> exits 0 and python3 plans/core/jobs/container_checks.py empty-play <video_json> --standards <timing_standards> prints EMPTY-PLAY yes and the note grep proof exits 0 (reference <name>@<sha> and player_origin https://<host>, both equal to resolve); the non-maker reruns all from fresh git"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.video", "source=[per-video config @sha, standards source @sha]", "target_files=[<video_json>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[]", "may_create_paths=[/schema, /video, /video/units, /video/standards, /video/music]", "resolve={video_json, video_config, standards_file, timing_standards, lead_inbox, reference (<name>@<sha> pinned at mint), player_origin (https://<host> pinned at mint beside reference)}"]
info_flow: "conversation->standards"
compartment: video
deliverables: [{"kind": "file", "path": "<video_json>", "check": "python3 plans/core/jobs/container_checks.py video-root <video_json> --standards <standards_file>"}, {"kind": "file", "path": "<video_json>", "check": "python3 plans/core/jobs/container_checks.py bound --config <video_config> --target <video_json> --root"}, {"kind": "file", "path": "<video_json>", "check": "python3 plans/core/jobs/container_checks.py empty-play <video_json> --standards <timing_standards>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys player,created_sha,config_sha,reference,player_origin --expect empty_play=yes"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -Eq '^player_origin: https://[A-Za-z0-9.-]+(:[0-9]+)?$' plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -qxF 'player_origin: <player_origin>' plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -Eq '^reference: [^@[:space:]]+@[0-9a-f]{7,64}$' plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -qxF 'reference: <reference>' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
Create the root JSON for one video (S3: video.json points to unit files). It holds only the empty pointer list, the four standards groups and an empty music slot; never beats, scenes or film time (S2: audio is the only stored time). This instance also pins, at mint in resolve and verbatim in the submit note, the comparison reference <name>@<sha> and beside it player_origin https://<host> (origin only, no path), which UNIT-SCORE resolve requires pinned by VIDEO-CREATE; neither value goes inside the root JSON.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. plans/context/COMPARTMENT_HIERARCHY.md (root rules) at head
2. plans/job_types/json/STRUCTURE_OPTIONS_PROPOSAL.md (option C) at head
3. <video_config> at the source sha (root pointer, unit list, timing standards file, comparison reference <name>@<sha>, player_origin https://<host>)
4. plans/core/compartments/README.md (generic core; no video names in core)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Claim guard (0.5 min): `test ! -e <video_json>` exits 0, the config root resolves to <video_json>, resolve.reference matches <name>@<sha> and resolve.player_origin matches https://<host> with no path, both equal to the config values at sha; a root existing or the config pointing elsewhere → CANCELLED, a missing/malformed reference or player_origin → HELD naming it (never invent or repair a pin here).
3. Write <video_json> exactly as {"schema": "compartments/3", "video": {"units": [], "standards": <the transcript, audio, visual and structure groups copied whole from the standards source at sha>, "music": null}} — no schema_version key; timing offsets stay in the timing standards file the config names, never copied into the root (3 min).
4. Run video-root and bound (check_all core on this file, config root proven equal to the target, a missing root refused) until both exit 0 (1 min).
5. Run empty-play through the compartment player; write the note with `empty_play: yes`, `player: <player path>`, `created_sha: <blob sha of the new file>`, `config_sha: <config sha>`, `reference: <reference>` and `player_origin: <player_origin>` exactly as pinned in resolve (1.5 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- The submit commit touches exactly `target_files` plus this instance's own job file; the new root's keys are inside `may_create_paths`; no unit file is created.
- video-root exit 0: schema compartments/3, units an empty list, standards equal to the source groups, music null, no beats/scenes/time/schema_version anywhere
- bound exit 0: the config root is this file and the core finds 0 findings on it
- empty-play yes, recorded in the note with player, created sha and config sha
- note grep proof exit 0: `reference: <name>@<sha>` and `player_origin: https://<host>` lines present, well-formed (https origin, no path) and equal to resolve.reference / resolve.player_origin; a missing or non-https player_origin refuses
- the `Schema-Version` trailer is the commit-stamp schema, not a JSON version; the JSON schema is only `schema: compartments/3`

## 5. Report + git stamp
Subject: `<instance_id> create video root`
Trailers: `Job-Type: VIDEO-CREATE@v5` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
