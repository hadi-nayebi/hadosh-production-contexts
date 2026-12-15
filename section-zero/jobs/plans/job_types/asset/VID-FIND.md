---
type_id: VID-FIND
title: "Find and licence one footage clip"
group: asset
subgroup: found
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "ASSET-PLAN DONE at sha row medium video source find names panel cite, planned length, visual image_min_px/image_min_std/video_check_samples and structure licence_allow/found_provenance_keys; video checker plan job DONE (else HELD held_on video-check)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder, reviewer]
ready_when: "ASSET-PLAN DONE at sha row medium video source find names panel cite, planned length, visual image_min_px/image_min_std/video_check_samples and structure licence_allow/found_provenance_keys; standards video_min_w/video_min_h/frame_w/frame_h/planned_min_s/planned_max_s present (missing STOP)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder]
inputs: ["ASSET-PLAN DONE at sha"]
output: "found clip passes video signal checks; licence host exact in allowlist; provenance recorded"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, clip_file, provenance_file, candidates_file, clip_min_s, clip_max_s, lead_inbox]
compartment: scene
info_flow: "PDF->assets"
deliverables: [{"kind": "clip", "path": "<clip_file>", "check": "test -s <clip_file>"}, {"kind": "provenance", "path": "<provenance_file>", "check": "jq -e '(.licence_host|IN(\"pixabay.com\",\"pexels.com\")) and (.clip_sha|test(\"^[0-9a-f]{7,64}$\")) and (.duration_s>=<clip_min_s>) and (.duration_s<=<clip_max_s>) and (.candidates_rejected>=3)' <provenance_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q <instance_id> plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, clip_file, provenance_file, candidates_file, video_min_w, video_min_h, frame_w, frame_h, planned_min_s, planned_max_s, image_min_std, licence_allow, source_url, lead_inbox]
compartment: scene
info_flow: "PDF->assets"
deliverables: [{"kind": "clip", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <clip_file> --min-w <video_min_w> --min-h <video_min_h> && python3 plans/core/jobs/asset_checks.py aspect <clip_file> --w <frame_w> --h <frame_h> && python3 plans/core/jobs/asset_checks.py duration <clip_file> --min <planned_min_s> --max <planned_max_s> && python3 plans/core/jobs/asset_checks.py content <clip_file> --min-std <image_min_std> --samples 8 && python3 plans/core/jobs/asset_checks.py streams <clip_file> --video 1 --audio 0 --other 0"}, {"kind": "provenance", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py provenance-strict <provenance_file> --require author,licence_name,licence_url,source_url,licence_proof --licences <licence_allow>"}, {"kind": "candidates", "path": "<candidates_file>", "check": "python3 plans/core/jobs/asset_checks.py candidates <candidates_file> --min 2 --chosen-source <source_url>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
# VID-FIND — Find and licence one footage clip
## 1. Start
Find and licence one footage clip. Ready when: ASSET-PLAN DONE at sha row medium video source find names panel cite, planned length, visual image_min_px/image_min_std/video_check_samples and structure licence_allow/found_provenance_keys; video checker plan job DONE (else HELD held_on video-check). Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. HELD on video checker plan job.
Find and licence one footage clip. Ready when: ASSET-PLAN DONE at sha row medium video source find names panel cite, planned length, visual image_min_px/image_min_std/video_check_samples and structure licence_allow/found_provenance_keys; standards video_min_w/video_min_h/frame_w/frame_h/planned_min_s/planned_max_s present (missing STOP). Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. No held checker: asset_checks dims/aspect/duration/content/streams/provenance-strict/candidates exist (video mode exit 2, never named).
## 2. Context
Instance front matter; producer outputs at sha named in ready_when; standards groups [visual, structure] injected whole; template/lifecycle.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work; resolve placeholders, target_files includes hq note. (~1 min)
2. Search named source pool only, log >=3 rejected candidates with reasons, strip audio, record provenance with clip_sha/licence/duration; no reuse, no real-3D substitute. (~8 min)
3. Run checks, hand to ASSET-REGISTER, seal, readback, note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only).
- Licence host exact in allowlist (instance resolves list from structure standard; draft names current hosts), duration in planned range, candidates logged; HELD on asset_checks video subcommand until built (r-782: it does not exist, good and fake both exit 2 today).
- Licence host exact via provenance-strict --licences <licence_allow> (evil host refused), duration/aspect/dims/content/streams on clip, candidates file distinct rejected + chosen source; audio stripped (streams --audio 0).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:VID-FIND@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence and which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED. Review reject makes -R for a different worker.
