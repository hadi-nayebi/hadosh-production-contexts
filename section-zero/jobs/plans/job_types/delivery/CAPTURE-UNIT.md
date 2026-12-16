---
type_id: CAPTURE-UNIT
title: "Capture one unit from live build"
group: delivery
subgroup: delivery
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "parent FINAL-CAPTURE CLAIMED at live_sha and unit UNIT-FINAL100 DONE and live_url_or_ref, capture_tool, ref_still_start/mid/end + ref_still_start/mid/end_sha256 + unit_stills_record all resolved at mint from the parent-written unit stills record (stills rendered by the parent via still_tool from the live player at live_sha before this child minted, sha pins copied from that record, never maker-chosen and never cut from any capture); HELD held_on the first missing one"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, parent FINAL-CAPTURE not CLAIMED"
filter_tags: [delivery, builder]
side_chats: [builder]
inputs: ["FINAL-CAPTURE parent at live_sha", "UNIT-FINAL100 DONE for scope.unit", "live_url_or_ref + capture_tool + ref_still_start/mid/end + sha pins + unit_stills_record (producer: parent FINAL-CAPTURE stills step at live_sha)"]
output: "unit capture MP4 at storage_location tied to live build by ssim at start/mid/end against mint-named stills; record committed"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "non-maker re-runs all deliverable checks against capture at storage_location, plays start/mid/end vs live at live_sha, verifies record live_sha/unit/voice_mode/storage_location; splice plant (right content only around one ssim point) and unrelated plant must refuse; any mismatch rejects"
film_or_system: film
skills_to_load: []
standards_groups: [visual, audio, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, capture_file, capture_record, capture_tool, live_url_or_ref, live_sha, storage_location, unit_min_s, unit_max_s, frame_w, frame_h, image_min_std, lufs_min, lufs_max, tp_max, ref_still_start, ref_still_mid, ref_still_end, ref_still_start_sha256, ref_still_mid_sha256, ref_still_end_sha256, unit_stills_record, ssim_at_start_s, ssim_at_mid_s, ssim_at_end_s, ssim_min, voice_mode, lead_inbox]
compartment: unit
info_flow: "JSON->live"
deliverables: [{"kind": "capture", "path": "<capture_file>", "check": "python3 plans/core/jobs/asset_checks.py duration <capture_file> --min <unit_min_s> --max <unit_max_s> && python3 plans/core/jobs/asset_checks.py dims <capture_file> --min-w <frame_w> --min-h <frame_h> --exact && python3 plans/core/jobs/asset_checks.py content <capture_file> --min-std <image_min_std> --samples 8 && python3 plans/core/jobs/asset_checks.py loudness <capture_file> --lufs-min <lufs_min> --lufs-max <lufs_max> --tp-max <tp_max> && python3 plans/core/jobs/asset_checks.py streams <capture_file> --video 1 --audio 1 --other 0 && test \"$(sha256sum <ref_still_start> | cut -d' ' -f1)\" = \"<ref_still_start_sha256>\" && test \"$(sha256sum <ref_still_mid> | cut -d' ' -f1)\" = \"<ref_still_mid_sha256>\" && test \"$(sha256sum <ref_still_end> | cut -d' ' -f1)\" = \"<ref_still_end_sha256>\" && python3 plans/core/jobs/asset_checks.py ssim <capture_file> <ref_still_start> --at <ssim_at_start_s> --min <ssim_min> && python3 plans/core/jobs/asset_checks.py ssim <capture_file> <ref_still_mid> --at <ssim_at_mid_s> --min <ssim_min> && python3 plans/core/jobs/asset_checks.py ssim <capture_file> <ref_still_end> --at <ssim_at_end_s> --min <ssim_min>"}, {"kind": "record", "path": "<capture_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <capture_record> capture_sha256 <capture_file> && python3 plans/core/jobs/asset_checks.py record-eq <capture_record> --equal 'live_sha=<live_sha>;unit=<scope.unit>;voice_mode=<voice_mode>;storage_location=<storage_location>;ref_still_start=<ref_still_start>;ref_still_start_sha256=<ref_still_start_sha256>;ref_still_mid=<ref_still_mid>;ref_still_mid_sha256=<ref_still_mid_sha256>;ref_still_end=<ref_still_end>;ref_still_end_sha256=<ref_still_end_sha256>;unit_stills_record=<unit_stills_record>'"}, {"kind": "stills_record", "input": true, "path": "<unit_stills_record>", "check": "python3 plans/core/jobs/asset_checks.py record-eq <unit_stills_record> --equal 'live_sha=<live_sha>;unit=<scope.unit>;ref_still_start=<ref_still_start>;ref_still_start_sha256=<ref_still_start_sha256>;ref_still_mid=<ref_still_mid>;ref_still_mid_sha256=<ref_still_mid_sha256>;ref_still_end=<ref_still_end>;ref_still_end_sha256=<ref_still_end_sha256>'"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
Instance front matter; parent FINAL-CAPTURE instance; standards groups [visual, audio, structure] injected whole; ref_still_start/mid/end are live stills rendered by the parent FINAL-CAPTURE stills step (still_tool, live player at live_sha) for this unit at ssim_at_start/mid/end_s (first/middle/last thirds) and recorded with sha256 pins in <unit_stills_record> before this child minted; paths + pins are copied from that record at mint, never maker-chosen, and a still cut from the capture itself cannot mint because its bytes will not match the parent-recorded pin; voice_mode is minted from the parent FINAL-CAPTURE decision (audio standard current_voice until the final-run swap), never hard-coded in this type.
## 3. Steps
1. Claim: instance_checks.py one-open <instance_id> --key scope.unit exit 0, claimed_by/at commit, resolve placeholders; target_files includes <capture_record> and hq note; test -x <capture_tool> (absent = HELD held_on capture_tool); verify <unit_stills_record> record-eq live_sha/unit/still paths+pins and sha256sum of each still equals its pin (absent/mismatched = HELD held_on unit_stills_record, never substitute a frame from any capture). (~1 min)
2. Capture via interface <capture_tool> <live_url_or_ref> <capture_file> scoped to scope.unit at live_sha; duration within unit_min_s..unit_max_s (JSON-computed unit total ± structure tolerance at mint; missing tolerance key = STOP), dims exact, content samples, loudness, ssim at ssim_at_start/mid/end_s vs ref_still_start/mid/end at ssim_min (visual render_ref_min_ssim; missing key = STOP, never maker-chosen) so no single frame carries the tie to the live build. Capture render wait is excluded from own_minutes; own work is setup + checks only. (~5 min own)
3. Run checks, seal, storage readback: test -f <storage_location> && sha256sum <storage_location> equals record capture_sha256, read back <capture_record> at remote head, note. (~2 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only).
- capture_record is key: value lines (capture_sha256/live_sha/unit/voice_mode/storage_location/ref_still_start/ref_still_start_sha256/ref_still_mid/ref_still_mid_sha256/ref_still_end/ref_still_end_sha256/unit_stills_record), never JSON; still bytes are sha-pinned in the capture check and bound to the parent-written <unit_stills_record> by the stills_record deliverable, so self-cut stills refuse unless the parent record itself named those bytes. Three ssim points tie the whole capture to the live build: a splice with right content only around one point, and an unrelated MP4 of right length/size/loudness, both refuse (planted). record-eq binds storage_location and the minted voice_mode, so a record pointing elsewhere or claiming a voice the parent did not mint refuses at seal.
- Token sources at mint, missing key = STOP, never maker-chosen: frame_w/frame_h from visual image_min_px, image_min_std from visual image_min_std, ssim_min from visual render_ref_min_ssim, lufs_min/lufs_max from audio found_audio_lufs range, tp_max from audio found_audio_tp_max, voice_mode from parent FINAL-CAPTURE / audio current_voice.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:CAPTURE-UNIT@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence and which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED. Review reject makes -R for a different worker.
