---
type_id: CAPTURE-JOIN
title: "Join unit captures into final MP4"
group: delivery
subgroup: delivery
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "every CAPTURE-UNIT sibling DONE at same live_sha in unit order named at mint (unit_capture_files + unit_capture_shas in order) and join_tool resolved; HELD held_on the first missing one"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, any CAPTURE-UNIT sibling not DONE"
filter_tags: [delivery, builder]
side_chats: [builder]
inputs: ["CAPTURE-UNIT DONE every unit at live_sha", "unit_capture_files/shas in unit order at mint", "join_tool"]
output: "joined final MP4 at storage_location in unit order, content tied by ssim at unit-boundary stills; record committed"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "non-maker re-runs all deliverable checks, verifies record unit_capture_shas order against CAPTURE-UNIT records, plays each unit boundary vs live at live_sha; wrong-order or unrelated plant must refuse; any mismatch rejects"
film_or_system: film
skills_to_load: []
standards_groups: [visual, audio, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, capture_file, capture_record, join_tool, live_sha, storage_location, unit_capture_files, unit_capture_shas, total_min_s, total_max_s, frame_w, frame_h, image_min_std, lufs_min, lufs_max, tp_max, ref_still, ssim_at_s, ssim_min, lead_inbox]
compartment: video
info_flow: "JSON->live"
deliverables: [{"kind": "capture", "path": "<capture_file>", "check": "python3 plans/core/jobs/asset_checks.py duration <capture_file> --min <total_min_s> --max <total_max_s> && python3 plans/core/jobs/asset_checks.py dims <capture_file> --min-w <frame_w> --min-h <frame_h> --exact && python3 plans/core/jobs/asset_checks.py content <capture_file> --min-std <image_min_std> --samples 8 && python3 plans/core/jobs/asset_checks.py loudness <capture_file> --lufs-min <lufs_min> --lufs-max <lufs_max> --tp-max <tp_max> && python3 plans/core/jobs/asset_checks.py streams <capture_file> --video 1 --audio 1 --other 0 && python3 plans/core/jobs/asset_checks.py ssim <capture_file> <ref_still> --at <ssim_at_s> --min <ssim_min>"}, {"kind": "record", "path": "<capture_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <capture_record> capture_sha256 <capture_file> && python3 plans/core/jobs/asset_checks.py record-eq <capture_record> --equal 'live_sha=<live_sha>;voice_mode=clone;unit_capture_shas=<unit_capture_shas>'"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
git_schema: {}
written_by: Noema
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
done_at: ""
own_minutes: ""
attempts: 0
writer: Noema
reviewer_writer: Ravi
hadi_verdict: false
maker_run: ""
held_since: ""
held_minutes: 0
---
# CAPTURE-JOIN — Join unit captures into final MP4
## 1. Start
Child of FINAL-CAPTURE: concatenate DONE CAPTURE-UNIT captures in minted unit order at one live_sha. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. MP4 at storage_location outside jobs branch, only record committed.
## 2. Context
Instance front matter; sibling CAPTURE-UNIT records (shas in unit order); standards groups [visual, audio, structure] injected whole; ref_still/ssim_at_s name a unit-boundary live still at live_sha from mint.
## 3. Steps
1. Claim: instance_checks.py one-open <instance_id> --key scope.video exit 0, claimed_by/at commit, resolve placeholders; verify each unit_capture_files sha256 equals minted unit_capture_shas in order (mismatch = HELD held_on exact unit capture); test -x <join_tool> (absent = HELD held_on join_tool). (~1 min)
2. Join via interface <join_tool> <unit_capture_files...> <capture_file> in minted order, no re-encode settings maker-chosen (codec/frame/loudness tokens from standards at mint; missing key = STOP); duration within total_min_s..total_max_s, dims exact, content, loudness, boundary ssim. (~5 min)
3. Run checks, seal, storage readback: test -f <storage_location> && sha256sum <storage_location> equals record capture_sha256, read back <capture_record> at remote head, note. (~2 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only).
- capture_record is key: value lines (capture_sha256/live_sha/voice_mode/unit_capture_shas/storage_location), never JSON; unit_capture_shas exact-order equality binds join inputs, ssim binds frames to live build (unrelated/wrong-content plant refuses).
- total_min_s/total_max_s = sum of unit totals ± structure tolerance at mint; frame/loudness/ssim tokens from standards, missing = STOP.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:CAPTURE-JOIN@v1 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence and which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED. Review reject makes -R for a different worker.
