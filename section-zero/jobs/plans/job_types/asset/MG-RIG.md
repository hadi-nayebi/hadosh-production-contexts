---
type_id: MG-RIG
title: "Parameterised rig (arrows, fan, sphere) from keyed standards"
group: asset
subgroup: motion
version: 6
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "ASSET-PLAN row DONE at sha (medium motion, producer MG-RIG) names panel cite and kind, BL-MODEL/MG-LABEL DONE when row depends, visual standards rig_arrow_count/rig_labels_early/rig_labels_later present (missing key STOP); row names stage early|later; rig checker plan job (REV-GATE-BUILD, asset_checks rig mode) DONE (else HELD held_on rig-check)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder]
inputs: ["ASSET-PLAN DONE at sha"]
output: "rig_file + proof_still + proof_record (the record_file: line record {asset_id, producer MG-RIG, plan_row, panel_cite, rig_sha, proof_still_sha}); consumers bind target_element_sha = sha256(proof_record); ASSET-REGISTER registers proof_still only, kind image, asset_path = proof_still, measured {w: frame_w, h: frame_h} exact; rig_file itself never registers, it binds through proof_record rig_sha"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, rig_file, rig_arrow_count, rig_labels_max, stage, proof_still, proof_record, asset_id, plan_row, panel_cite, frame_w, frame_h, image_min_std, lead_inbox]
ab_role: variant-scoped
ab_existing: refuse
compartment: scene
info_flow: "PDF->assets"
deliverables: [{"kind": "rig", "path": "<rig_file>", "check": "python3 plans/core/jobs/asset_checks.py rig <rig_file> --arrow-count <rig_arrow_count> --labels-max <rig_labels_max> --stage <stage>"}, {"kind": "rig_interim", "path": "<rig_file>", "check": "jq -e '(.kind|IN(\"arrows\",\"fan\",\"sphere\")) and ((.labels|type)==\"array\" and (.labels|length)<=<rig_labels_max> and (.labels|all(.[];type==\"string\" and length>0))) and ([..|objects|has(\"times\")]|any|not) and (if .kind==\"arrows\" then (.arrow_count==<rig_arrow_count> and ((.tips|type)==\"array\" and (.tips|length)==<rig_arrow_count>)) elif .kind==\"fan\" then ((.tips|type)==\"array\" and (.tips|length)>=3 and (.tips|all(.[];(type==\"array\" and length==3 and all(.[];type==\"number\"))))) elif .kind==\"sphere\" then (.params|type==\"object\" and (.params.radius|type==\"number\" and .>0)) else false end)' <rig_file>"}, {"kind": "proof_still", "path": "<proof_still>", "check": "python3 plans/core/jobs/asset_checks.py still-ext <proof_still> && python3 plans/core/jobs/asset_checks.py dims <proof_still> --min-w <frame_w> --min-h <frame_h> --exact && python3 plans/core/jobs/asset_checks.py content <proof_still> --min-std <image_min_std>"}, {"kind": "proof_record", "path": "<proof_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <proof_record> rig_sha <rig_file> && python3 plans/core/jobs/asset_checks.py record-sha-full <proof_record> proof_still_sha <proof_still> && python3 plans/core/jobs/asset_checks.py record-eq <proof_record> --equal 'asset_id=<asset_id>;producer=MG-RIG;plan_row=<plan_row>;panel_cite=<panel_cite>'"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
# MG-RIG — Parameterised rig (arrows, fan, sphere) from keyed standards
## 1. Start
Parameterised rig (arrows, fan, sphere) from keyed standards. Ready when: ASSET-PLAN row DONE at sha (medium motion, producer MG-RIG) names panel cite and kind, BL-MODEL/MG-LABEL DONE when row depends, visual standards rig_arrow_count/rig_labels_early/rig_labels_later present (missing key STOP); row names stage early|later; rig checker plan job (REV-GATE-BUILD, asset_checks rig mode) DONE (else HELD held_on rig-check). Missing/sha-mismatch source or missing standard key: HELD held_on exact input, seal BLOCKED, take other work. HELD held_on rig-check until REV-GATE-BUILD builds asset_checks rig mode.
## 2. Context
rig_file schema (spec REV-GATE-BUILD builds rig mode against): JSON object, exact keys by kind — arrows: {kind, arrow_count, tips:[[x,y,z] x arrow_count], labels:[str]}; fan: {kind, tips:[[x,y,z] >=3, not coplanar: scalar triple product of first three non-parallel tips != 0], labels}; sphere: {kind, params:{radius>0, center:[x,y,z]}, labels}. No times at any depth. Rig mode must refuse: missing/extra kind fields, coplanar fan, arrow_count != keyed standard, labels over cap for stage, non-numeric tips. Interim jq enforces kind-required fields now; coplanarity stays rig-mode/HELD. Compartment scene (aligned with MG siblings; one rig serves one scene).
Instance front matter; ASSET-PLAN row and panel cite at sha; standards groups [visual, structure] injected whole; template/lifecycle. No transcript/ARC context beyond what ready_when names.
## 3. Steps
1. Claim: python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane> at fresh head (refuses non-CLAIMABLE; loser takes other work), claimed_by/at commit before work; resolve every instance_fill placeholder from plan row/standards, target_files includes rig_file, proof_still, proof_record and hq note; resolve rig_labels_max from rig_labels_early or rig_labels_later by <stage> (missing key STOP). (~1 min)
2. Build rig for one row+kind; arrow count and label caps read from keyed visual standards at claim (never hard-coded in type); no stored times; fan tips span 3 axes, not coplanar; render proof still to <proof_still> at <frame_w>x<frame_h>; write <proof_record> line record {asset_id, producer: MG-RIG, plan_row, panel_cite, rig_sha, proof_still_sha} full sha256 lines binding still to rig bytes; proof_record is the record_file consumers hash (target_element_sha = sha256(proof_record), never rig_file or an MG-ELEMENT record). ab_role variant-scoped / ab_existing refuse: new asset id per alt; refuse reusing a base asset_id under a fork. (~7 min)
3. Run checks (interim jq is an additional check only, never the seal proof while coplanarity/per-kind params are unchecked), hand to ASSET-REGISTER registering proof_still only (kind image, asset_path = proof_still, measured exact frame_w x frame_h; rig JSON never registers directly), seal; readback: fetch remote head and confirm the seal commit sha is the remote head of the jobs branch named in instance source (prepared ≠ landed); write hq note with exactly the lines "instance: <instance_id>" and "result: <one-line result with evidence>" (asset_checks note parses key: value lines). (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Per-kind params, fan tips span 3 axes, no times at any depth, arrow_count only where the kind has arrows — by asset_checks rig mode; HELD held_on rig-check until REV-GATE-BUILD builds it; interim jq must not seal coplanar fan.
- Proof still passes still-ext/dims (min)/content (existing modes).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:MG-RIG@v6 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence, claimed_at/done_at, which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review reject makes -R for a different worker.
