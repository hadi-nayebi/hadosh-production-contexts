---
type_id: MG-EFFECT
title: "Effect preset pulse/halo/glow/mask"
group: asset
subgroup: motion
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on ASSET-PLAN instance DONE at source sha naming effect brief, blend mode and feather range"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN"
do_not_pick_when: "production paused without Hadi consent to implement plan"
filter_tags: [asset, main]
side_chats: [builder]
inputs: ["ASSET-PLAN instance DONE at sha", "effect brief with blend mode and feather range"]
output: "effect preset file with blend mode from brief allowlist and measured mask feather inside brief range; variant pack registered"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims; pass <=1/5 wrong with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual]
instance_fill: [objective, source, scope, target_files, target_paths, preset_file, blend_allowlist, feather_min, feather_max]
compartment: scene
info_flow: "PDF->assets"
deliverables: [{"kind": "preset_blend", "path": "<preset_file>", "check": "jq -e --argjson allow <blend_allowlist> '[.blend] | inside($allow)' <preset_file>"}, {"kind": "mask_feather", "path": "<preset_file>", "check": "jq -e --argjson lo <feather_min> --argjson hi <feather_max> '.mask_feather >= $lo and .mask_feather <= $hi' <preset_file>"}, {"kind": "hq_note", "path": "plans/hq/inbox_noema/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/inbox_noema/<instance_id>-submit.md"}]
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
---
# MG-EFFECT — Effect preset pulse/halo/glow/mask
## 1. Start
Build one effect preset (pulse, halo, glow or mask) from the ASSET-PLAN brief. Ready only when that instance is DONE at sha; otherwise HELD naming it.
## 2. Context
Instance front matter, ASSET-PLAN brief at sha, visual standards injected whole.
## 3. Steps
1. Claim fresh-head first-commit-wins before work; verify brief sha and allowlist. (~1 min)
2. Build preset with brief blend mode, measure mask feather, pack variants. (~4 min)
3. Run deliverable checks plus planted blend banana and out-of-range feather refusals; seal and read back. (~1 min)
## 4. Done-check
- Commit touches exactly target_files; blend in allowlist, feather in range, planted fakes refuse.
## 5. Report + git stamp
Trailers Job-Type:MG-EFFECT@v2 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1
## 6. Failure
Kill at 20 min never merge partial; change something reactivate; twice escalate. Blocked exact blocker + alternative work same wake.
