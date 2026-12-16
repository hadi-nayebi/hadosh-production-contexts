---
type_id: VID-FIND
title: "Find and licence one footage clip"
group: asset
subgroup: found
version: 7
ab_role: variant-scoped
ab_existing: refuse
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "ASSET-PLAN DONE at sha row medium video source find names panel cite, planned length, visual video_min_w/video_min_h/image_min_std/video_check_samples and structure licence_allow/found_provenance_keys/clip_max_bytes; standards frame_w/frame_h/planned_min_s/planned_max_s present (missing STOP; clip_max_bytes missing else HELD held_on clip-size-standard); source pool named in row; row names placement: registry (scope scene empty) or one scene (scope.scene set); never beat"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder]
inputs: ["ASSET-PLAN DONE at sha"]
output: "found clip passes video signal checks; licence host exact in allowlist; provenance recorded; fit_file binds panel cite/still + source + >=8-word fit reason (reviewer samples clip vs panel still, any-moving-clip refused by rule)"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "non-maker watches clip against <panel_still> and refuses any-moving-clip fit; sample 5 claims, <=1/5 wrong; licence truth is reviewer-proved as in IMG-FIND/AUD-MUSIC-FIND: a non-maker opens source_url and licence_url, confirms the page grants this use and names this author, licence unclear = REJECTED (mechanical checks tie name/host/proof-words only, never the page)"
film_or_system: film
skills_to_load: []
standards_groups: [visual, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, clip_file, provenance_file, candidates_file, fit_file, panel_cite, panel_still, video_min_w, video_min_h, frame_w, frame_h, planned_min_s, planned_max_s, image_min_std, licence_allow, source_url, video_check_samples, clip_max_bytes, storage_dir, source_pool, lead_inbox]
compartment: none
info_flow: "PDF->assets"
deliverables: [{"kind": "clip", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <clip_file> --min-w <video_min_w> --min-h <video_min_h> && python3 plans/core/jobs/asset_checks.py aspect <clip_file> --w <frame_w> --h <frame_h> && python3 plans/core/jobs/asset_checks.py duration <clip_file> --min <planned_min_s> --max <planned_max_s> && python3 plans/core/jobs/asset_checks.py content <clip_file> --min-std <image_min_std> --samples <video_check_samples> && python3 plans/core/jobs/asset_checks.py streams <clip_file> --video 1 --audio 0 --other 0 && python3 plans/core/jobs/asset_checks.py motion <clip_file> --samples <video_check_samples> && test $(stat -c%s <clip_file>) -le <clip_max_bytes>"}, {"kind": "provenance", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py provenance-strict <provenance_file> --require author,licence_name,licence_url,source_url,licence_proof --licences <licence_allow> && python3 plans/core/jobs/asset_checks.py min-words <provenance_file> --words licence_proof:4"}, {"kind": "provenance_sha", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <provenance_file> clip_sha <clip_file>"}, {"kind": "provenance_source", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py record-eq <provenance_file> --equal 'source_url=<source_url>' && python3 -c \"import sys,urllib.parse; u=urllib.parse.urlparse('<source_url>'); pool='<source_pool>'.split(','); sys.exit(0 if u.hostname and any(u.hostname==p or u.hostname.endswith('.'+p) for p in pool) else 1)\""}, {"kind": "candidates", "path": "<candidates_file>", "check": "python3 plans/core/jobs/asset_checks.py candidates <candidates_file> --min 3 --chosen-source <source_url> && python3 -c \"import re,sys,urllib.parse; urls=re.findall(r'source:\\s*(\\S+)',open('<candidates_file>').read()); pool='<source_pool>'.split(','); bad=[u for u in urls if not (urllib.parse.urlparse(u).hostname and any(urllib.parse.urlparse(u).hostname==p or urllib.parse.urlparse(u).hostname.endswith('.'+p) for p in pool))]; sys.exit(1 if (bad or not urls) else 0)\""}, {"kind": "fit", "path": "<fit_file>", "check": "grep -Fxq 'panel_cite: <panel_cite>' <fit_file> && grep -Fxq 'panel_still: <panel_still>' <fit_file> && grep -Fxq 'source_url: <source_url>' <fit_file> && grep -Eq '^fit_reason: ([^[:space:]]+ ){7,}[^[:space:]]+' <fit_file> && test -f <panel_still>"}, {"kind": "provenance_measured", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py provenance <provenance_file> --require width,height,duration_s --track <clip_file> && bash -c 'w=$(sed -n \"s/^width: *//p\" <provenance_file>); h=$(sed -n \"s/^height: *//p\" <provenance_file>); test -n \"$w\" && test -n \"$h\" && python3 plans/core/jobs/asset_checks.py dims <clip_file> --min-w \"$w\" --min-h \"$h\" --exact'"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
Find and licence one footage clip. Ready when: ASSET-PLAN DONE at sha row medium video source find names panel cite, planned length, visual video_min_w/video_min_h/image_min_std/video_check_samples and structure licence_allow/found_provenance_keys/clip_max_bytes; standards frame_w/frame_h/planned_min_s/planned_max_s present (missing STOP; clip_max_bytes missing else HELD held_on clip-size-standard); source pool named in row; row names placement: registry (scope scene empty) or one scene (scope.scene set); never beat. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. No held checker: clip/provenance/candidates checks are existing asset_checks modes.
## 2. Context
Instance front matter; producer outputs at sha named in ready_when; standards groups [visual, structure] injected whole; template/lifecycle.
## 3. Steps
1. Claim: python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane> at fresh head (refuses non-CLAIMABLE; loser takes other work), claimed_by/at commit before work; resolve every instance_fill placeholder from plan row/standards target_files includes clip_file, provenance_file, candidates_file, fit_file and hq note; source_pool is a comma list of hostnames (no scheme/path), source_url and every candidate source host must be in it; licence_allow is a comma list of licence names (e.g. pixabay,cc-by), no spaces, resolved from licence_allow standard — never hosts, never literals in the type; clip_file/provenance_file/candidates_file live under <storage_dir>; source_pool names the only pools step 2 may search. (~1 min)
2. Search <source_pool> only; log >=3 rejected candidates in <candidates_file> (candidate: <id> | source: <url> | reject: <reason> lines and exactly one chosen: <id> | source: <url> | fit: <reason> line, distinct ids/sources/reasons, every candidate source host in <source_pool>); write <fit_file> key: value lines panel_cite/panel_still/source_url/fit_reason (>=8 words naming subject/action matching the panel); strip audio; write provenance as key: value lines (author, licence_name, licence_url, source_url, licence_proof of 4+ distinct words, clip_sha full sha256 of clip bytes, width/height/duration_s measured from the clip probe — bound to the real clip by the measured deliverable so ASSET-REGISTER copies measured, never self-asserted) — not JSON, provenance-strict parses key: value; no reuse, no real-3D substitute. (~8 min)
3. Run checks, hand to ASSET-REGISTER, seal; readback: fetch remote head and confirm the seal commit sha is the remote head of the jobs branch named in instance source (prepared ≠ landed); write hq note with exactly the lines "instance: <instance_id>" and "result: <one-line result with evidence>" (asset_checks note parses key: value lines). (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only).
- Licence exact via provenance-strict --licences <licence_allow>, duration/aspect/dims/content/streams/motion on clip, candidates file distinct rejected (>=3) + chosen source, every candidate source: host in <source_pool> (off-pool rejected candidate refuses, same host test as provenance_source); audio stripped (streams --audio 0); provenance bound to clip bytes (record-sha-full) and to chosen source (record-eq); clip under <clip_max_bytes> in <storage_dir> (HELD held_on clip-size-standard until that standard is keyed, never a minter-invented cap).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:VID-FIND@v7 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence and which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED. Review reject makes -R for a different worker.
