---
type_id: FINAL-CAPTURE
title: "Capture final MP4 from live build (composite)"
group: delivery
subgroup: delivery
version: 8
status: draft-for-review
kind: composite
children: [CAPTURE-UNIT, CAPTURE-JOIN]  # written v1 queue-video-capture; each own bucket (20/10); mint only after Ravi review
owner: lane
role: builder
default_lane: builder
ready_when: "every UNIT-FINAL100 DONE and LIVE-PROMOTE DONE at live_sha whose record names ref_still (still rendered from the live player at live_sha at ssim_at_s, producer LIVE-PROMOTE record, never cut from the capture) and ref_still_sha256 pinned from that record at mint and RUNTIME-TRIM DONE or explicit no-trim decision recorded and clone-voice swap DONE (swap type is a named catalog gap until written) and CAPTURE-UNIT + CAPTURE-JOIN reviewed and join_capture_record path minted (the CAPTURE-JOIN child record this parent binds its capture_sha256 to at close; child minted with capture_record=<join_capture_record> and the same capture_file/storage_location as this parent) and still_tool resolved (renders per-unit ref stills from the live player at live_sha before children mint; producer of CAPTURE-UNIT ref_still_start/mid/end + sha pins, never frames cut from any capture) and Hadi final-run call recorded in hadi_final_run_ref (message id); HELD held_on the first missing one"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it, children types CAPTURE-UNIT/CAPTURE-JOIN not yet reviewed, ref_still not from LIVE-PROMOTE record at live_sha"
filter_tags: [asset, builder]
side_chats: [builder]
inputs: ["UNIT-FINAL100 DONE every unit", "LIVE-PROMOTE DONE at live_sha (record names ref_still + ref_still_sha256: still rendered from live player at live_sha at ssim_at_s; ref_still minted only from that record, a still cut from the capture itself cannot mint)", "RUNTIME-TRIM DONE or no-trim decision", "clone-voice swap DONE (catalog gap)", "Hadi final-run call hadi_final_run_ref", "join_capture_record minted path (CAPTURE-JOIN child record; parent capture_sha256 must equal its capture_sha256 at close)", "still_tool (per-unit live stills + unit stills records rendered/written by this parent before CAPTURE-UNIT children mint)"]
output: "captured MP4 from live player at reviewed sha; duration and signal checks pass"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "non-maker plays capture vs live at sampled timestamps (start, each unit boundary, end), re-runs all deliverable checks against the MP4 at storage_location, verifies instance_checks close exit 0 and hadi_final_run_ref; any mismatch rejects"
film_or_system: film
skills_to_load: []
standards_groups: [visual, audio, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, capture_file, capture_record, capture_tool, live_url_or_ref, live_sha, storage_location, total_s, total_min_s, total_max_s, frame_w, frame_h, image_min_std, lufs_min, lufs_max, tp_max, hadi_final_run_ref, ref_still, ref_still_sha256, ssim_at_s, ssim_min, join_capture_record, still_tool, lead_inbox]
compartment: video
info_flow: "JSON->live"
deliverables: [{"kind": "capture", "path": "<capture_file>", "check": "python3 plans/core/jobs/asset_checks.py duration <capture_file> --min <total_min_s> --max <total_max_s> && python3 plans/core/jobs/asset_checks.py dims <capture_file> --min-w <frame_w> --min-h <frame_h> --exact && python3 plans/core/jobs/asset_checks.py content <capture_file> --min-std <image_min_std> --samples 8 && python3 plans/core/jobs/asset_checks.py loudness <capture_file> --lufs-min <lufs_min> --lufs-max <lufs_max> --tp-max <tp_max> && python3 plans/core/jobs/asset_checks.py streams <capture_file> --video 1 --audio 1 --other 0 && test \"$(sha256sum <ref_still> | cut -d' ' -f1)\" = \"<ref_still_sha256>\" && python3 plans/core/jobs/asset_checks.py ssim <capture_file> <ref_still> --at <ssim_at_s> --min <ssim_min>"}, {"kind": "record", "path": "<capture_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <capture_record> capture_sha256 <capture_file> && python3 plans/core/jobs/asset_checks.py record-eq <capture_record> --equal 'live_sha=<live_sha>;voice_mode=clone;hadi_ref=<hadi_final_run_ref>;ref_still=<ref_still>;ref_still_sha256=<ref_still_sha256>;storage_location=<storage_location>;join_capture_record=<join_capture_record>'"}, {"kind": "join_record", "input": true, "path": "<join_capture_record>", "check": "python3 plans/core/jobs/asset_checks.py record-eq <join_capture_record> --equal 'live_sha=<live_sha>;voice_mode=clone;storage_location=<storage_location>' && test -n \"$(sed -n 's/^capture_sha256: //p' <capture_record>)\" && test \"$(sed -n 's/^capture_sha256: //p' <capture_record>)\" = \"$(sed -n 's/^capture_sha256: //p' <join_capture_record>)\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
hadi_verdict: true
maker_run: ""
held_since: ""
held_minutes: 0
---
# FINAL-CAPTURE — Capture final MP4 from live build (composite)
## 1. Start
Capture final MP4 from live build (composite). Ready when: every UNIT-FINAL100 DONE and LIVE-PROMOTE DONE at live_sha and RUNTIME-TRIM DONE or explicit no-trim decision recorded and clone-voice swap DONE (swap type is a named catalog gap until written) and CAPTURE-UNIT + CAPTURE-JOIN reviewed and Hadi final-run call recorded in hadi_final_run_ref (message id); HELD held_on the first missing one. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. Composite: one capture child per unit at reviewed sha + join child, own buckets; closes only when last child checked. MP4 at storage_location outside jobs branch, only record committed. Close proof: python3 plans/core/jobs/instance_checks.py close <instance_id> --expect-types CAPTURE-UNIT,CAPTURE-JOIN must exit 0 (verified mode; no children = exit 1, run).
## 2. Context
Instance front matter; producer outputs at sha named in ready_when; standards groups [visual, audio, structure] injected whole; template/lifecycle.
## 3. Steps
1. Claim: instance_checks.py one-open <instance_id> --key scope.video exit 0, claimed_by/at commit, resolve placeholders; target_files includes <capture_record> and hq note (MP4 itself stays at storage_location outside the jobs branch); resolve ref_still/ref_still_sha256 only from the LIVE-PROMOTE DONE record at live_sha (still rendered from the live player at ssim_at_s; absent/mismatched = HELD held_on ref_still, never substitute a frame from any capture); test -x <still_tool> (absent = HELD held_on still_tool); for each unit render ref_still_start/mid/end from the live player at <live_url_or_ref> via <still_tool> <live_url_or_ref> <ssim_at_s> <still> at that unit's start/mid/end offsets (never frames cut from any capture) and write that unit's stills record (key: value live_sha/unit/ref_still_start/ref_still_start_sha256/ref_still_mid/ref_still_mid_sha256/ref_still_end/ref_still_end_sha256, sha256 of the rendered bytes); mint one CAPTURE-UNIT child per unit at live_sha with ref still paths + sha pins + unit_stills_record copied from that record, plus one CAPTURE-JOIN child minted with capture_record=<join_capture_record> and capture_file/storage_location identical to this parent's, parent_instance = this instance. (~1 min own)
2. Children capture via <capture_tool> named at mint (test -x at claim; absent = HELD held_on capture_tool; interface: <capture_tool> <live_url_or_ref> <capture_file>), join child concatenates in unit order; MP4 at storage_location, record committed; duration within total_min_s..total_max_s, dims exact, content samples, loudness tokens. Own-work 8 min excludes child buckets. (~8 min own)
3. Run checks (join_record check included: parent capture_sha256 must equal the CAPTURE-JOIN child record's capture_sha256, with live_sha/voice_mode/storage_location bound in that record — a parent capture the join child did not produce refuses at seal) + instance_checks close, seal, storage readback test -f <storage_location> && sha256sum <storage_location> equals record capture_sha256, read back <capture_record> at remote head, note. (~1 min own)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only).
- Record sha is 64-hex, live_sha matches, duration/dims/loudness present; check_all is a ready pre-condition, never the deliverable.
- capture_record is key: value lines (capture_sha256/live_sha/voice_mode/hadi_ref/storage_location/ref_still/ref_still_sha256/join_capture_record); the join_record deliverable binds capture_sha256 to the CAPTURE-JOIN child record at <join_capture_record> (equal sha, live_sha, voice_mode=clone, storage_location), so the sealed capture is the unit-order join the children produced, never a substitute file with matching duration/content; ref_still bytes are sha-pinned to the LIVE-PROMOTE record value (ref_still_sha256) in the capture check, so a still cut from the capture itself refuses unless the live record itself named those bytes, never JSON — asset_checks record modes parse key: value only and a JSON record refuses exit 3 (planted). total_min_s/total_max_s = JSON-computed total_s ± tolerance from structure standard at mint; missing tolerance key = STOP. frame_w/frame_h/image_min_std/lufs_*/tp_max copied from visual/audio standards at mint; missing key = STOP, never maker-chosen.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:FINAL-CAPTURE@v8 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence and which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED. Review reject makes -R for a different worker.
