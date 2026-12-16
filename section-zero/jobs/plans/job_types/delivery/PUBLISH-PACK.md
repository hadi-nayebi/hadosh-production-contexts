---
type_id: PUBLISH-PACK
title: "Prepare publish pack (Hadi publishes)"
group: delivery
subgroup: delivery
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "FINAL-CAPTURE DONE at sha AND LIVE-PROMOTE DONE with live sha == captured sha AND UNIT-FINAL100 DONE every unit AND registry at sha; Hadi publish decision by message id"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder]
inputs: ["FINAL-CAPTURE DONE at sha (final_capture_record carrying capture_sha256 + live_sha + voice_mode=clone)", "LIVE-PROMOTE DONE (live_record carrying live_sha == captured live sha)", "UNIT-FINAL100 DONE every unit", "RUNTIME-TRIM DONE or no-trim decision", "ASSET-REGISTER registry at sha (credits source)", "Hadi publish decision by message id"]
output: "publish pack manifest lists every file with recomputed sha256, four non-empty licence files, DESCRIPTION with live link/licence line/capture sha256, credits file; no-missing-or-extra claimed only when pack_list_file check is un-HELD"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "non-maker re-runs manifest sha256sum/licence/DESCRIPTION checks at pack_branch head, confirms capture_sha256 equals FINAL-CAPTURE record and live sha, checks no upload/post/send occurred; any mismatch rejects"
film_or_system: film
skills_to_load: []
standards_groups: [structure, audio, visual]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, manifest_file, description_file, credits_file, registry_file, credits_script, video_config, video_config_sha, live_link, licence_line, capture_file, capture_sha256, final_capture_record, live_record, live_sha, licence_files_json, pack_branch, pack_list_file, licence_standard_id, lead_inbox]
compartment: video
info_flow: "JSON->live"
deliverables: [{"kind": "manifest", "path": "<manifest_file>", "check": "python3 plans/core/jobs/asset_checks.py record-eq <final_capture_record> --equal 'capture_sha256=<capture_sha256>;live_sha=<live_sha>;voice_mode=clone' && python3 plans/core/jobs/asset_checks.py record-eq <live_record> --equal 'live_sha=<live_sha>' && jq -e --arg cap <capture_sha256> --arg capf <capture_file> --argjson lic '<licence_files_json>' '(.files|length>0 and all(.[];(.path|type==\"string\" and length>0) and (.sha256|test(\"^[0-9a-f]{64}$\")))) and (any(.files[];.path==$capf and .sha256==$cap)) and (.licence_files==$lic) and (.capture_sha256==$cap) and (.credits|length>0)' <manifest_file> && jq -r '.files[] | \"\\(.sha256)  \\(.path)\"' <manifest_file> | sha256sum -c - && jq -r '.licence_files[]' <manifest_file> | while IFS= read -r f; do test -s \"$f\" || exit 1; done"}, {"kind": "description", "path": "<description_file>", "check": "jq -e --arg l '<live_link>' --arg lic '<licence_line>' '.live_link==$l and .licence_line==$lic' <video_config> && test \"$(sha256sum <video_config> | cut -d' ' -f1)\" = \"<video_config_sha>\" && grep -Fxq 'live: <live_link>' <description_file> && grep -Fxq 'licence: <licence_line>' <description_file> && grep -Fxq 'capture_sha256: <capture_sha256>' <description_file>"}, {"kind": "credits", "path": "<credits_file>", "check": "jq -e --slurpfile reg <registry_file> 'type==\"array\" and length>0 and all(.[];type==\"string\" and length>0) and ((. - [$reg[0].entries[]?.id])|length==0)' <credits_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
# PUBLISH-PACK — Prepare publish pack (Hadi publishes)
## 1. Start
Prepare publish pack (Hadi publishes). Ready when: FINAL-CAPTURE DONE at sha AND LIVE-PROMOTE DONE with live sha == captured sha AND UNIT-FINAL100 DONE every unit AND registry at sha; Hadi publish decision by message id. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. hadi_verdict true (absent in v3, r-782).
## 2. Context
Instance front matter; producer outputs at sha named in ready_when; standards groups [structure, audio, visual] injected whole; template/lifecycle. Structure S6 repo-licence standard must be keyed as <licence_standard_id> in standards at mint, licence_line copied from it; S6 key absent/unreadable = STOP/HELD held_on S6 licence standard (key not verified locally in this pack). Audio A4/A1 and visual V8/V11 bind the referenced capture via FINAL-CAPTURE checks; this type re-verifies capture_sha256 identity only and must not re-assert loudness/dims.
## 3. Steps
1. Claim: instance_checks.py one-open <instance_id> --key scope.video exit 0; verify capture identity from the minted producer records before work: record-eq <final_capture_record> capture_sha256=<capture_sha256>;live_sha=<live_sha>;voice_mode=clone and record-eq <live_record> live_sha=<live_sha> (absent record or any mismatch = HELD held_on the exact record, never substitute a self-consistent capture the minter named); claimed_by/at commit; target_files includes <manifest_file>, <description_file>, <credits_file> and hq note. (~1 min)
2. Run <credits_script> <registry_file> <credits_file> (script named at mint, test -x at claim; absent = HELD held_on credits_script — no credits script exists in tree today). Credits must cover every found registry asset (S4/S5): coverage check is HELD held_on found-asset marker until the registry field/key that marks a found asset is named at mint; do not claim coverage from credits length>0. Write DESCRIPTION from <video_config> bound by video_config_sha in source (absent/mismatch = HELD; live_link/licence_line verified against config by command, never hand-typed) as exact lines 'live: …', 'licence: …', 'capture_sha256: …'; manifest files[] must include capture_file with sha256 == capture_sha256 and licence_files exactly the minted licence_files_json four root paths; credits ids must be a subset of registry entry ids (existence now, coverage HELD); verify four licence files non-empty; no upload/post/send anywhere. (~6 min)
3. Run checks, seal, readback: git ls-remote origin <pack_branch> equals seal sha and manifest/description/credits read back at that head; note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only).
- Four licence files, capture sha matches the FINAL-CAPTURE record and live sha matches the LIVE-PROMOTE record (record-eq in the manifest check, so an unrelated capture with a self-consistent manifest refuses), credits cover found assets (coverage HELD per step 2 until found-asset marker named); type prepares, Hadi publishes.
- Schema: manifest {files:[{path,sha256}], licence_files:[4 root paths], capture_sha256, credits:[asset_id…]}; credits_file is a JSON array of asset_id strings; every files[] path exists at pack_branch with recomputed sha256 (sha256sum -c), licence files non-empty, DESCRIPTION carries exact live:/licence:/capture_sha256: lines (substring-anywhere plant refuses), config sha bound; trivial-file manifest without capture refuses; banana credit id refuses. No missing/extra vs registry+pack list: HELD held_on pack_list_file until the pack-list source is named at mint (pack_list_file token) — until then output must not claim "no missing or extra".
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PUBLISH-PACK@v7 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence and which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED. Review reject makes -R for a different worker.
