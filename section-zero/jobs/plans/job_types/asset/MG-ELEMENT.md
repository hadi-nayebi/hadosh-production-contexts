---
type_id: MG-ELEMENT
title: "One flat vector element (icon, callout, diagram mark)"
group: asset
subgroup: motion
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "ASSET-PLAN row DONE at sha (medium motion, producer MG-ELEMENT) names panel cite, element id, role, sub-element ids and visual standards vector_format/vector_stroke_min_frac; row names placement: registry (scope scene empty) or one scene (scope.scene set); never beat; svg checker plan job (REV-GATE-BUILD, asset_checks svg mode) DONE (else HELD held_on svg-check); svg mode required behaviour: XML parse, svg root, viewBox present, every plan sub-element id present exactly once, at least one drawable element, no raster image element, measured stroke width / viewBox width >= stroke_min_frac, format equals vector_format; record mode: record JSON exact keys, asset_id equal, svg_sha full sha256 of svg_file, sub_element_ids equal the minted set, provenance keys non-empty"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder]
inputs: ["ASSET-PLAN DONE at sha"]
output: "svg_file (flat vector element with plan sub-element ids) + record_file JSON {asset_id, svg_sha, sub_element_ids, provenance{producer, plan_row, panel_cite, source_sha}} registered via ASSET-REGISTER"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, svg_file, record_file, asset_id, sub_element_ids, vector_format, stroke_min_frac, lead_inbox]
compartment: none
info_flow: "PDF->assets"
deliverables: [{"kind": "svg", "path": "<svg_file>", "check": "python3 plans/core/jobs/asset_checks.py svg <svg_file> --ids <sub_element_ids> --stroke-min-frac <stroke_min_frac> --format <vector_format>"}, {"kind": "record", "path": "<record_file>", "check": "python3 plans/core/jobs/asset_checks.py svg <svg_file> --record <record_file> --asset-id <asset_id> --ids <sub_element_ids> && jq -e --argjson ids <sub_element_ids> '((keys|sort)==[\"asset_id\",\"provenance\",\"sub_element_ids\",\"svg_sha\"]) and (.asset_id==\"<asset_id>\") and (.svg_sha|test(\"^[0-9a-f]{64}$\")) and ((.sub_element_ids|sort)==($ids|sort)) and ((.provenance|keys|sort)==[\"panel_cite\",\"plan_row\",\"producer\",\"source_sha\"]) and (.provenance.producer==\"MG-ELEMENT\") and (.provenance.plan_row|type==\"string\" and length>0) and (.provenance.panel_cite|type==\"string\" and length>0) and (.provenance.source_sha|test(\"^[0-9a-f]{40,64}$\"))' <record_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
One flat vector element (icon, callout, diagram mark). Ready when: ASSET-PLAN row DONE at sha (medium motion, producer MG-ELEMENT) names panel cite, element id, role, sub-element ids and visual standards vector_format/vector_stroke_min_frac; row names placement: registry (scope scene empty) or one scene (scope.scene set); never beat; svg checker plan job (REV-GATE-BUILD, asset_checks svg mode) DONE (else HELD held_on svg-check); svg mode required behaviour: XML parse, svg root, viewBox present, every plan sub-element id present exactly once, at least one drawable element, no raster image element, measured stroke width / viewBox width >= stroke_min_frac, format equals vector_format; record mode: record JSON exact keys, asset_id equal, svg_sha full sha256 of svg_file, sub_element_ids equal the minted set, provenance keys non-empty. Missing/sha-mismatch source or missing standard key: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; ASSET-PLAN row and panel cite at sha; standards groups [visual, structure] injected whole; template/lifecycle. No transcript/ARC context beyond what ready_when names.
## 3. Steps
1. Claim: python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane> at fresh head (refuses non-CLAIMABLE; loser takes other work), claimed_by/at commit before work; resolve every instance_fill placeholder from plan row/standards (placement registry|scene, never beat), target_files includes svg_file, record_file and hq note. (~1 min)
2. Flat screen-space marks only; scene-space arrows/planes/fans are BL-MODEL. Draw SVG with plan sub-element ids (<asset_id>-<part>), viewBox, no raster image, stroke at/above standard floor; write record JSON exactly {asset_id, svg_sha (full sha256 of svg_file), sub_element_ids, provenance{producer: MG-ELEMENT, plan_row, panel_cite, source_sha}} — no extra keys. (~8 min)
3. Run checks, hand to ASSET-REGISTER, seal; readback: fetch remote head and confirm the seal commit sha is the remote head of the jobs branch named in instance source (prepared ≠ landed); write hq note with exactly the lines "instance: <instance_id>" and "result: <one-line result with evidence>" (asset_checks note parses key: value lines). (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- svg/record bound by asset_checks svg mode (parse, root, viewBox, plan ids in file, drawable, no raster, measured stroke floor); HELD held_on svg-check until REV-GATE-BUILD builds it — grep viewBox must not seal.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:MG-ELEMENT@v5 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence, claimed_at/done_at, which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review reject makes -R for a different worker.
