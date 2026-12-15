---
type_id: CAPTURE-UNIT
title: "Capture one unit from live build"
group: delivery
subgroup: delivery
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "parent FINAL-CAPTURE CLAIMED at live_sha and unit UNIT-FINAL100 DONE and live_url_or_ref, capture_tool, ref_still (live still at live_sha for this unit) all resolved at mint; HELD held_on the first missing one"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, parent FINAL-CAPTURE not CLAIMED"
filter_tags: [delivery, builder]
side_chats: [builder]
inputs: ["FINAL-CAPTURE parent at live_sha", "UNIT-FINAL100 DONE for scope.unit", "live_url_or_ref + capture_tool + ref_still at live_sha"]
output: "unit capture MP4 at storage_location tied to live build by ssim against ref_still; record committed"
estimated_minutes: 15
size_bucket: 20
kill_at_minutes: 40
reviewer: non-maker
review_method: "non-maker re-runs all deliverable checks against capture at storage_location, plays start/mid/end vs live at live_sha, verifies record live_sha/unit/voice_mode; unrelated-content plant must refuse ssim; any mismatch rejects"
film_or_system: film
skills_to_load: []
standards_groups: [visual, audio, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, capture_file, capture_record, capture_tool, live_url_or_ref, live_sha, storage_location, unit_min_s, unit_max_s, frame_w, frame_h, image_min_std, lufs_min, lufs_max, tp_max, ref_still, ssim_at_s, ssim_min, lead_inbox]
compartment: unit
info_flow: "JSON->live"
deliverables: [{"kind": "capture", "path": "<capture_file>", "check": "python3 plans/core/jobs/asset_checks.py duration <capture_file> --min <unit_min_s> --max <unit_max_s> && python3 plans/core/jobs/asset_checks.py dims <capture_file> --min-w <frame_w> --min-h <frame_h> --exact && python3 plans/core/jobs/asset_checks.py content <capture_file> --min-std <image_min_std> --samples 8 && python3 plans/core/jobs/asset_checks.py loudness <capture_file> --lufs-min <lufs_min> --lufs-max <lufs_max> --tp-max <tp_max> && python3 plans/core/jobs/asset_checks.py streams <capture_file> --video 1 --audio 1 --other 0 && python3 plans/core/jobs/asset_checks.py ssim <capture_file> <ref_still> --at <ssim_at_s> --min <ssim_min>"}, {"kind": "record", "path": "<capture_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <capture_record> capture_sha256 <capture_file> && python3 plans/core/jobs/asset_checks.py record-eq <capture_record> --equal 'live_sha=<live_sha>;unit=<scope.unit>;voice_mode=clone'"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
# CAPTURE-UNIT — Capture one unit from live build
## 1. Start
Child of FINAL-CAPTURE: capture exactly scope.unit from the live player at live_sha. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. MP4 at storage_location outside jobs branch, only record committed.
## 2. Context
Instance front matter; parent FINAL-CAPTURE instance; standards groups [visual, audio, structure] injected whole; ref_still is a live still rendered at live_sha for this unit, named at mint, never maker-chosen.
## 3. Steps
1. Claim: instance_checks.py one-open <instance_id> --key scope.unit exit 0, claimed_by/at commit, resolve placeholders; target_files includes <capture_record> and hq note; test -x <capture_tool> (absent = HELD held_on capture_tool). (~1 min)
2. Capture via interface <capture_tool> <live_url_or_ref> <capture_file> scoped to scope.unit at live_sha; duration within unit_min_s..unit_max_s (JSON-computed unit total ± structure tolerance at mint; missing tolerance key = STOP), dims exact, content samples, loudness, ssim frame at ssim_at_s vs ref_still at ssim_min from visual standard (missing key = STOP, never maker-chosen). (~12 min)
3. Run checks, seal, storage readback: test -f <storage_location> && sha256sum <storage_location> equals record capture_sha256, read back <capture_record> at remote head, note. (~2 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only).
- capture_record is key: value lines (capture_sha256/live_sha/unit/voice_mode/storage_location), never JSON. ssim ties frames to the live build: an unrelated MP4 of right length/size/loudness refuses (planted).
- frame_w/frame_h/image_min_std/lufs_*/tp_max/ssim_min copied from visual/audio standards at mint; missing key = STOP.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:CAPTURE-UNIT@v1 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence and which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED. Review reject makes -R for a different worker.
