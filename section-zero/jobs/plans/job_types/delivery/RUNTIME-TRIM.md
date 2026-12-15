---
type_id: RUNTIME-TRIM
title: "Trim runtime/size budget"
group: delivery
subgroup: delivery
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "LIVE-PROMOTE DONE at live_sha; structure standard <budget_standard_id> exists at mint and budget_bytes is copied from its key (missing key = HELD held_on budget_bytes standard, a standards job must add it — the maker never invents the number); measured_size_before recorded at mint by du -sb <runtime_dir> | cut -f1 on the committed tree at live_sha and measured_size_before > budget_bytes (otherwise not ready: nothing to trim); referenced_assets_file generated at mint by python3 plans/core/jobs/asset_checks.py referenced-list --runtime <runtime_dir> --live-sha <live_sha> --out <referenced_assets_file> from the unit JSON/compiler output at live_sha with referenced_assets_sha recorded (hand-written list = mint refuses; mode absent = HELD held_on asset_checks referenced-list, a tool job must build it); asset_checks trim-quality mode exists (absent = HELD held_on asset_checks trim-quality)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [delivery, builder]
side_chats: [builder]
inputs: ["LIVE-PROMOTE DONE at live_sha (produces runtime_dir + referenced_assets_file)", "structure standard budget_bytes via <budget_standard_id>"]
output: "trimmed size at or under budget with every referenced asset present; per-asset quality at/above floors"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "non-maker re-runs size/completeness/quality checks on the committed tree at seal sha, spot-checks 5 quality_record entries against real files with asset_checks.py dims/loudness, confirms post-trim live sha proof; any mismatch rejects"
film_or_system: film
skills_to_load: []
standards_groups: [visual, audio, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, runtime_dir, referenced_assets_file, referenced_assets_sha, live_sha, live_sha_url, live_url, preload_file, budget_standard_id, budget_bytes, measured_size_before, min_frame_w, min_frame_h, lufs_min, lufs_max, tp_max, quality_record, lead_inbox]
compartment: video
info_flow: "JSON->live"
deliverables: [{"kind": "size_and_completeness", "path": "<runtime_dir>", "check": "test -d <runtime_dir> && test -s <referenced_assets_file> && test \"$(sha256sum <referenced_assets_file> | cut -d' ' -f1)\" = \"<referenced_assets_sha>\" && while IFS= read -r f; do test -f \"<runtime_dir>/$f\" || exit 1; done < <referenced_assets_file> && while IFS= read -r f; do test -f \"<runtime_dir>/$f\" || exit 1; done < <preload_file> && test \"$(du -sb <runtime_dir> | cut -f1)\" -le <budget_bytes>"}, {"kind": "quality", "path": "<quality_record>", "check": "jq -e --argjson w <min_frame_w> --argjson h <min_frame_h> --argjson lo <lufs_min> --argjson hi <lufs_max> --argjson tp <tp_max> '(.assets|length>0) and (.live_sha_after|type==\"string\" and length>=7) and all(.assets[]; (.path|type==\"string\" and length>0) and (.bytes_before>0) and (.bytes_after>0) and (.bytes_after<=.bytes_before) and (.width!=null or .lufs!=null) and ((.width==null and .height==null) or (.width>=$w and .height>=$h)) and ((.lufs==null) or (.lufs>=$lo and .lufs<=$hi and .true_peak<=$tp)))' <quality_record>"}, {"kind": "quality_remeasure", "path": "<quality_record>", "check": "python3 plans/core/jobs/asset_checks.py trim-quality <quality_record> --runtime <runtime_dir> --min-w <min_frame_w> --min-h <min_frame_h> --lufs-min <lufs_min> --lufs-max <lufs_max> --tp-max <tp_max>"}, {"kind": "live_sha_after", "path": "<quality_record>", "check": "bash -c \"s=$(jq -r .live_sha_after <quality_record>); test -n \\\"$s\\\" && test \\\"$s\\\" != null && test \\\"$(curl -fsS <live_sha_url> | tr -d '[:space:]')\\\" = \\\"$s\\\" && curl -fsS <live_url> | grep -Fq \\\"$s\\\"\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
# RUNTIME-TRIM — Trim runtime/size budget
## 1. Start
Trim runtime/size budget. Ready when: measured_size_before (du -sb, above) exceeds the standard budget_bytes. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; LIVE-PROMOTE record at live_sha; referenced_assets_file/preload_file (one runtime-relative path per line; referenced list generated at mint by asset_checks.py referenced-list from unit JSON/compiler output at live_sha, sha in referenced_assets_sha and re-verified by deliverable 1 — a hand-written one-line list fails the sha check; mode absent = HELD, do not hand-list); standards groups [visual, audio, structure] injected whole; template/lifecycle. Downstream FINAL-CAPTURE/PUBLISH-PACK must name RUNTIME-TRIM DONE (or an explicit no-trim decision) in ready_when — see F/P fixes; a trimmed pack nobody captures is unproven.
## 3. Steps
1. Claim: instance_checks.py one-open <instance_id> --key scope.video exit 0, then claimed_by/at commit before work. target_files at mint must include every file to be trimmed, <quality_record> and the hq note; trimming a file outside target_files refuses. (~1 min)
2. Trim only by re-encode or preload-defer; never delete or rename a referenced asset, never go below min_frame_w/min_frame_h or outside lufs/true-peak floors. Per trimmed visual asset run asset_checks.py dims --min-w <min_frame_w> --min-h <min_frame_h>, per trimmed audio asset asset_checks.py loudness --lufs-min <lufs_min> --lufs-max <lufs_max> --tp-max <tp_max>; write quality_record from those runs; deliverable quality_remeasure re-measures dims/loudness/bytes from the trimmed files per record entry (asset_checks trim-quality) and refuses all-null entries, so self-asserted floors cannot seal. Asset count is bounded by target_files; if it cannot fit the bucket, HELD for split, do not rush. (~6 min)
3. Re-promote, then deliverable live_sha_after fetches <live_sha_url> and <live_url> and requires both to carry quality_record live_sha_after (LIVE-PROMOTE d1 pattern, in the check not only prose); run all checks on the committed tree, seal, readback, note. Trimming without restoring the live proof seals BLOCKED. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files (+may_create_paths CREATE only); binary asset scope is target_files, target_paths JSON boilerplate does not apply.
- Size/completeness/quality checks pass; post-trim served live sha proof recorded.
- Quality record schema: {live_sha_after, assets:[{path,bytes_before,bytes_after,width,height,lufs,true_peak}]}, one entry per trimmed asset, width/height null only for non-visual, lufs/true_peak null only for non-audio; an entry with width and lufs both null refuses in the quality jq check itself. Floors min_frame_w/min_frame_h/lufs_min/lufs_max/tp_max are mint tokens copied from visual V8 / audio A4 standards; missing standard key = STOP at mint.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:RUNTIME-TRIM@v4 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
