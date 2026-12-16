---
type_id: CAPTURE-JOIN
title: "Join unit captures into final MP4"
group: delivery
subgroup: delivery
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "every CAPTURE-UNIT sibling DONE at same live_sha in unit order named at mint (unit_capture_files + unit_capture_shas + unit_capture_records + unit_ids in order, each sibling record live_sha/voice_mode/unit/capture_sha256 matching its minted position) and unit_ref_stills + unit_ref_still_shas + unit_stills_records in the same unit order copied at mint from the parent FINAL-CAPTURE unit stills records (unit_ref_still_i is that unit record ref_still_mid, rendered by the parent via still_tool from the live player at live_sha before children minted, sha pin copied from the same record, never cut from any capture and never maker-chosen) and join_tool resolved; HELD held_on the first missing one"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, any CAPTURE-UNIT sibling not DONE"
filter_tags: [delivery, builder]
side_chats: [builder]
inputs: ["CAPTURE-UNIT DONE every unit at live_sha", "unit_capture_files/shas/records + unit_ids in unit order at mint", "unit_ref_stills/unit_ref_still_shas/unit_stills_records in unit order at mint (producer: parent FINAL-CAPTURE stills step; ref_still_mid + sha pin per unit stills record)", "join_tool"]
output: "joined final MP4 at storage_location in unit order, content and order tied by one ssim per unit at its minted offset against a sha-pinned parent-rendered live still and every sibling CAPTURE-UNIT record bound to live_sha/voice_mode/unit/sha at its minted position; record committed"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "non-maker re-runs all deliverable checks (one ssim per unit at its minted offset; sibling-record loop over unit_capture_records in minted order), verifies record unit_capture_shas order and storage_location/voice_mode against CAPTURE-UNIT records, plays each unit boundary vs live at live_sha; wrong-order, duplicated-unit, unrelated, or mixed-live_sha/mixed-voice sibling plant must refuse; any mismatch rejects"
film_or_system: film
skills_to_load: []
standards_groups: [visual, audio, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, capture_file, capture_record, join_tool, live_sha, storage_location, unit_capture_files, unit_capture_shas, unit_capture_records, unit_ids, total_min_s, total_max_s, frame_w, frame_h, image_min_std, lufs_min, lufs_max, tp_max, unit_ref_stills, unit_ref_still_shas, unit_stills_records, unit_ssim_offsets_s, unit_ssim_checks, ssim_min, voice_mode, lead_inbox]
compartment: video
info_flow: "JSON->live"
deliverables: [{"kind": "capture", "path": "<capture_file>", "check": "python3 plans/core/jobs/asset_checks.py duration <capture_file> --min <total_min_s> --max <total_max_s> && python3 plans/core/jobs/asset_checks.py dims <capture_file> --min-w <frame_w> --min-h <frame_h> --exact && python3 plans/core/jobs/asset_checks.py content <capture_file> --min-std <image_min_std> --samples 8 && python3 plans/core/jobs/asset_checks.py loudness <capture_file> --lufs-min <lufs_min> --lufs-max <lufs_max> --tp-max <tp_max> && python3 plans/core/jobs/asset_checks.py streams <capture_file> --video 1 --audio 1 --other 0 && <unit_ssim_checks>"}, {"kind": "record", "path": "<capture_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <capture_record> capture_sha256 <capture_file> && python3 plans/core/jobs/asset_checks.py record-eq <capture_record> --equal 'live_sha=<live_sha>;voice_mode=<voice_mode>;unit_capture_shas=<unit_capture_shas>;unit_ref_still_shas=<unit_ref_still_shas>;unit_stills_records=<unit_stills_records>;storage_location=<storage_location>'"}, {"kind": "sibling_records", "input": true, "path": "<unit_capture_records>", "check": "test -n \"<unit_capture_records>\" && recs=\"<unit_capture_records>\"; units=\"<unit_ids>\"; shas=\"<unit_capture_shas>\"; for lst in \"$recs\" \"$units\" \"$shas\"; do test \"$(printf '%s' \"$lst\" | tr ',' '\n' | sort -u | wc -l | tr -d ' ')\" -eq \"$(printf '%s' \"$lst\" | awk -F, '{print NF}')\" || exit 1; done; n=0; oldIFS=$IFS; IFS=,; set -- $recs; IFS=$oldIFS; test \"$#\" -gt 0 || exit 1; for rec in \"$@\"; do n=$((n+1)); unit=$(printf '%s' \"$units\" | awk -F, -v n=$n '{print $n}'); sha=$(printf '%s' \"$shas\" | awk -F, -v n=$n '{print $n}'); test -n \"$rec\" && test -n \"$unit\" && test -n \"$sha\" || exit 1; python3 plans/core/jobs/asset_checks.py record-eq \"$rec\" --equal \"live_sha=<live_sha>;voice_mode=<voice_mode>;unit=$unit;capture_sha256=$sha\" || exit 1; done; test \"$n\" -eq \"$(printf '%s' \"$units\" | awk -F, '{print NF}')\" && test \"$n\" -eq \"$(printf '%s' \"$shas\" | awk -F, '{print NF}')\""}, {"kind": "stills_records", "input": true, "path": "<unit_stills_records>", "check": "test -n \"<unit_stills_records>\" && recs=\"<unit_stills_records>\"; stills=\"<unit_ref_stills>\"; shas=\"<unit_ref_still_shas>\"; units=\"<unit_ids>\"; for lst in \"$recs\" \"$stills\" \"$shas\" \"$units\"; do test \"$(printf '%s' \"$lst\" | tr ',' '\n' | sort -u | wc -l | tr -d ' ')\" -eq \"$(printf '%s' \"$lst\" | awk -F, '{print NF}')\" || exit 1; done; n=0; oldIFS=$IFS; IFS=,; set -- $recs; IFS=$oldIFS; test \"$#\" -gt 0 || exit 1; for rec in \"$@\"; do n=$((n+1)); still=$(printf '%s' \"$stills\" | awk -F, -v n=$n '{print $n}'); sha=$(printf '%s' \"$shas\" | awk -F, -v n=$n '{print $n}'); unit=$(printf '%s' \"$units\" | awk -F, -v n=$n '{print $n}'); test -n \"$rec\" && test -n \"$still\" && test -n \"$sha\" && test -n \"$unit\" || exit 1; test \"$(sha256sum \"$still\" | cut -d' ' -f1)\" = \"$sha\" || exit 1; python3 plans/core/jobs/asset_checks.py record-eq \"$rec\" --equal \"live_sha=<live_sha>;unit=$unit;ref_still_mid=$still;ref_still_mid_sha256=$sha\" || exit 1; done; test \"$n\" -eq \"$(printf '%s' \"$units\" | awk -F, '{print NF}')\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
Instance front matter; sibling CAPTURE-UNIT records named at mint in unit_capture_records, in unit order; unit_capture_records/unit_ids/unit_capture_shas are comma-separated parallel lists of equal length in minted unit order (no spaces or commas inside a path or unit id; unit_ids entries are each sibling's scope.unit, the value its CAPTURE-UNIT record carries as unit), and each sibling record is key: value lines capture_sha256/live_sha/unit/voice_mode/storage_location as CAPTURE-UNIT writes it; standards groups [visual, audio, structure] injected whole; unit_ref_stills/unit_ref_still_shas/unit_stills_records/unit_ssim_offsets_s are comma-separated parallel lists in minted unit order: unit_ref_still_i is the ref_still_mid of that unit's parent-written stills record <unit_stills_record_i> (rendered by parent FINAL-CAPTURE via still_tool from the live player at live_sha before children minted, never a frame cut from any capture), unit_ref_still_sha_i is that record's ref_still_mid_sha256 pin copied at mint, and unit_ssim_offset_i is its offset in the joined file (unit start + unit mid); mint expands <unit_ssim_checks> to, per unit joined by &&, `test "$(sha256sum <unit_ref_still_i> | cut -d' ' -f1)" = "<unit_ref_still_sha_i>" && asset_checks.py ssim <capture_file> <unit_ref_still_i> --at <unit_ssim_offset_i> --min <ssim_min>` — an instance whose expanded check has fewer sha-pin+ssim pairs than units never queues, and a still cut from the joined capture itself cannot mint because its bytes will not match the parent-recorded pin. voice_mode is minted from the parent FINAL-CAPTURE decision (audio current_voice until the final-run swap), never hard-coded.
## 3. Steps
1. Claim: instance_checks.py one-open <instance_id> --key scope.video exit 0, claimed_by/at commit, resolve placeholders; verify each unit_capture_files sha256 equals minted unit_capture_shas in order and run the sibling_records deliverable check verbatim, looping unit_capture_records in minted order with record-eq live_sha=<live_sha>, voice_mode=<voice_mode>, unit and capture_sha256 equal to the unit_ids/unit_capture_shas entry at that position (any mismatch, missing record, or list-length mismatch = HELD held_on the exact sibling record, never join over it); run the stills_records deliverable check verbatim, looping unit_stills_records in minted order with sha256sum of each unit_ref_still equal to its unit_ref_still_shas pin and record-eq live_sha/unit/ref_still_mid/ref_still_mid_sha256 at that position (any mismatch or missing record/still = HELD held_on the exact unit stills record, never substitute a frame from any capture); test -x <join_tool> (absent = HELD held_on join_tool). (~1 min)
2. Join via interface <join_tool> <unit_capture_files...> <capture_file> in minted order, no re-encode settings maker-chosen (codec/frame/loudness tokens from standards at mint; missing key = STOP); duration within total_min_s..total_max_s, dims exact, content, loudness, and one ssim per unit at its minted offset so output order and content are proven, not only the input list. (~5 min)
3. Run checks, seal, storage readback: test -f <storage_location> && sha256sum <storage_location> equals record capture_sha256, read back <capture_record> at remote head, note. (~2 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only).
- capture_record is key: value lines (capture_sha256/live_sha/voice_mode/unit_capture_shas/unit_ref_still_shas/unit_stills_records/storage_location), never JSON; still bytes are sha-pinned in the capture check and bound per position to the parent-written unit stills records by the stills_records deliverable, so self-cut stills refuse unless the parent record itself named those bytes; unit_capture_shas exact-order equality binds join inputs, per-unit ssim at minted offsets binds output order/content to the live build (wrong-order B-then-A, duplicated-unit and unrelated plants refuse), record-eq binds storage_location and minted voice_mode so a record pointing elsewhere refuses at seal. The sibling_records check loops unit_capture_records in minted order and record-eq binds each CAPTURE-UNIT record's live_sha and voice_mode to the minted values and its unit/capture_sha256 to the unit_ids/unit_capture_shas entry at that position, with equal parallel-list lengths and no duplicated record/unit, so a sibling captured from another live_sha or in another voice_mode (audio-only build change, clone unit among minted-voice units) refuses at seal even when picture ssim and loudness pass.
- total_min_s/total_max_s = sum of unit totals ± structure tolerance at mint. Token sources, missing key = STOP, never maker-chosen: frame_w/frame_h from visual image_min_px, image_min_std from visual image_min_std, ssim_min from visual render_ref_min_ssim, lufs_min/lufs_max from audio found_audio_lufs range, tp_max from audio found_audio_tp_max, voice_mode from parent FINAL-CAPTURE / audio current_voice.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:CAPTURE-JOIN@v4 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence and which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED. Review reject makes -R for a different worker.
