---
type_id: PDF-PANEL-IMAGE
title: "One generated panel image"
group: pdf
subgroup: readiness
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-SEG-DRAFT instance DONE at sha naming panel brief"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [pdf, forward, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["PDF-SEG-DRAFT instance DONE at sha", "panel brief"]
output: "panel image at brief dimensions with non-black content variance; provenance record with prompt sha and seed"
estimated_minutes: 4
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, visual]
instance_fill: [objective, source, scope, target_files, target_paths, image_file, provenance_file, width, height, lead_inbox]
compartment: segment
info_flow: "transcript->PDF"
deliverables: [{"kind": "image", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py image <image_file> --width <width> --height <height>"}, {"kind": "provenance", "path": "<provenance_file>", "check": "jq -e '(.prompt_sha|test(\"^[0-9a-f]{7,64}$\")) and (.seed!=null)' <provenance_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# PDF-PANEL-IMAGE — One generated panel image
## 1. Start
Generate one panel image from brief. Ready only when PDF-SEG-DRAFT DONE at sha; otherwise HELD naming it.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. generate one comic/collage panel from stable prompt; record seed/prompt. (~2 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- image matches brief; provenance recorded; phone-legible.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-PANEL-IMAGE@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 10 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
