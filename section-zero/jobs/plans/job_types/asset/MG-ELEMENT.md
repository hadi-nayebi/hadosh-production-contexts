---
type_id: MG-ELEMENT
title: "One flat vector element (icon, callout, diagram mark)"
group: asset
subgroup: motion
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "ASSET-PLAN row DONE at sha (medium motion, producer MG-ELEMENT) names panel cite, element id, role, sub-element ids and visual standards vector_format/vector_stroke_min_frac; svg checker plan job DONE (else HELD held_on svg-check)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder, reviewer]
side_chats: [builder]
inputs: ["ASSET-PLAN DONE at sha"]
output: "element record with provenance"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, svg_file, record_file, asset_id, stroke_min_frac, lead_inbox]
compartment: scene
info_flow: "PDF->assets"
deliverables: [{"kind": "svg", "path": "<svg_file>", "check": "grep -q viewBox <svg_file>"}, {"kind": "record", "path": "<record_file>", "check": "jq -e '(.asset_id==\"<asset_id>\") and (.ids|length>0) and (.stroke_frac>=<stroke_min_frac>) and (.raster==false)' <record_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q <instance_id> plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
deliverables: [{"kind": "svg", "path": "<svg_file>", "check": "grep -q viewBox <svg_file>"}, {"kind": "record", "path": "<record_file>", "check": "jq -e '(.asset_id==\"<asset_id>\") and (.ids|length>0) and (.stroke_frac>=<stroke_min_frac>) and (.raster==false)' <record_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
# MG-ELEMENT — One flat vector element (icon, callout, diagram mark)
## 1. Start
One flat vector element (icon, callout, diagram mark). Ready when: ASSET-PLAN row DONE at sha (medium motion, producer MG-ELEMENT) names panel cite, element id, role, sub-element ids and visual standards vector_format/vector_stroke_min_frac; svg checker plan job DONE (else HELD held_on svg-check). Missing/sha-mismatch source or missing standard key: HELD held_on exact input, seal BLOCKED, take other work. HELD on svg checker plan job (n-1752).
## 2. Context
Instance front matter; ASSET-PLAN row and panel cite at sha; standards groups [visual, structure] injected whole; template/lifecycle. No transcript/ARC context beyond what ready_when names.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work; resolve every instance_fill placeholder from plan row/standards, target_files includes hq note. (~1 min)
2. Flat screen-space marks only; scene-space arrows/planes/fans are BL-MODEL. Draw SVG with plan sub-element ids (<asset_id>-<part>), viewBox, no raster image, stroke at/above standard floor; write record. (~8 min)
3. Run checks, hand to ASSET-REGISTER, seal, readback, note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- viewBox present, ids present, stroke floor met, no raster; HELD on svg checker (REV-GATE-BUILD) until built, decision logic planted 7/7 in n-1752.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:MG-ELEMENT@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence, claimed_at/done_at, which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review reject makes -R for a different worker.
