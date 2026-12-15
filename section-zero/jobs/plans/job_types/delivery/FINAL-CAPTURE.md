---
type_id: FINAL-CAPTURE
title: "Capture final MP4 from live build (composite)"
group: delivery
subgroup: delivery
version: 3
status: draft-for-review
kind: composite
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "every UNIT-FINAL100 DONE and LIVE-PROMOTE DONE at live_sha and clone-voice swap DONE (swap type is a named catalog gap until written)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder, reviewer]
side_chats: [builder]
inputs: ["LIVE-PROMOTE DONE at sha"]
output: "captured MP4 from live player at reviewed sha; duration and signal checks pass"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual, audio, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, capture_record, live_sha, voice_mode, storage_location, lead_inbox]
compartment: video
info_flow: "JSON->live"
deliverables: [{"kind": "record", "path": "<capture_record>", "check": "jq -e '(.capture_sha256|test(\"^[0-9a-f]{64}$\")) and (.live_sha==\"<live_sha>\") and (.duration_s>0) and (.width>0) and (.height>0) and (.loudness_lufs!=null)' <capture_record>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q <instance_id> plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, capture_file, capture_record, live_sha, voice_mode, storage_location, total_s, frame_w, frame_h, image_min_std, lufs_min, lufs_max, tp_max, lead_inbox]
compartment: video
info_flow: "JSON->live"
deliverables: [{"kind": "capture", "path": "<capture_file>", "check": "python3 plans/core/jobs/asset_checks.py duration <capture_file> --min <total_s> --max <total_s> && python3 plans/core/jobs/asset_checks.py dims <capture_file> --min-w <frame_w> --min-h <frame_h> --exact && python3 plans/core/jobs/asset_checks.py content <capture_file> --min-std <image_min_std> --samples 8 && python3 plans/core/jobs/asset_checks.py loudness <capture_file> --lufs-min <lufs_min> --lufs-max <lufs_max> --tp-max <tp_max> && python3 plans/core/jobs/asset_checks.py streams <capture_file> --video 1 --audio 1 --other 0"}, {"kind": "record", "path": "<capture_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <capture_record> capture_sha256 <capture_file> && python3 plans/core/jobs/asset_checks.py record-eq <capture_record> --equal 'live_sha=<live_sha>;voice_mode=<voice_mode>'"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
Capture final MP4 from live build (composite). Ready when: every UNIT-FINAL100 DONE and LIVE-PROMOTE DONE at live_sha and clone-voice swap DONE (swap type is a named catalog gap until written). Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. Composite: closes only when last child checked.
Capture final MP4 from live build (composite). Ready when: every UNIT-FINAL100 DONE and LIVE-PROMOTE DONE at live_sha and clone-voice swap DONE (swap type is a named catalog gap until written). Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. Composite: one capture child per unit at reviewed sha + join child, own buckets; closes only when last child checked. MP4 at storage_location outside jobs branch, only record committed.
## 2. Context
Instance front matter; producer outputs at sha named in ready_when; standards groups [visual, audio, structure] injected whole; template/lifecycle.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work; resolve placeholders, target_files includes hq note. (~1 min)
2. Per-unit capture children at live_sha plus join child; MP4 stored at storage_location outside jobs branch, record committed; duration vs JSON-computed total, dims exact, content samples, loudness tokens. (~8 min own)
3. Run checks, seal, readback, note; review plays capture vs live at sampled timestamps. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only).
- Record sha is 64-hex, live_sha matches, duration/dims/loudness present; check_all is a ready pre-condition, never the deliverable.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:FINAL-CAPTURE@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence and which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED. Review reject makes -R for a different worker.
