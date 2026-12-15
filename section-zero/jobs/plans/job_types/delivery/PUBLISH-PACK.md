---
type_id: PUBLISH-PACK
title: "Prepare publish pack (Hadi publishes)"
group: delivery
subgroup: delivery
version: 4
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
side_chats: [builder, reviewer]
side_chats: [builder]
inputs: ["FINAL-CAPTURE DONE at sha"]
output: "publish pack manifest lists every file with sha256; no missing or extra"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure, audio, visual]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, manifest_file, capture_sha256, lead_inbox]
compartment: video
info_flow: "JSON->live"
deliverables: [{"kind": "manifest", "path": "<manifest_file>", "check": "jq -e '(.files|length>0 and all(.[];(.sha256|test(\"^[0-9a-f]{64}$\")))) and (.licence_files|length==4) and (.capture_sha256==\"<capture_sha256>\") and (.credits|length>0)' <manifest_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q <instance_id> plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
deliverables: [{"kind": "manifest", "path": "<manifest_file>", "check": "jq -e '(.files|length>0 and all(.[];(.sha256|test(\"^[0-9a-f]{64}$\")))) and (.licence_files|length==4) and (.capture_sha256==\"<capture_sha256>\") and (.credits|length>0)' <manifest_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
Instance front matter; producer outputs at sha named in ready_when; standards groups [structure, audio, visual] injected whole; template/lifecycle.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work; resolve placeholders, target_files includes hq note. (~1 min)
2. Generate credits from registry by script (every found asset S4/S5), write DESCRIPTION from per-video config with live link, licence line and capture sha256, verify four root licence files non-empty; no upload/post/send anywhere. (~6 min)
3. Run checks, seal, readback, note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only).
- Four licence files, capture sha matches FINAL-CAPTURE, credits cover found assets; type prepares, Hadi publishes.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PUBLISH-PACK@v4 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence and which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED. Review reject makes -R for a different worker.
