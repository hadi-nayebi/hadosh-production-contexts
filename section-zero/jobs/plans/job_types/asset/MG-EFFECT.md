---
type_id: MG-EFFECT
title: "Effect preset pulse/halo/glow/mask"
group: asset
subgroup: motion
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "ASSET-PLAN row DONE at sha (medium motion, producer MG-EFFECT) names row id, panel cite, effect kind and target element; MG-ELEMENT or MG-RIG DONE for the target element; AUD-WORD-ONSETS DONE when kind is pulse; visual standards effect_blend_allow/effect_feather_px present (missing key STOP, else HELD held_on effect-standards); effect checker plan job (REV-GATE-BUILD, asset_checks effect mode) DONE (else HELD held_on effect-check); pulse instance carries scope.beat and anchor_word; one instance per plan row"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder]
inputs: ["ASSET-PLAN row DONE at sha", "target element DONE (MG-ELEMENT/MG-RIG)", "AUD-WORD-ONSETS DONE for pulse"]
output: "effect preset record (schema in step 2) registered via ASSET-REGISTER for BEAT-VISUAL-ADD/BEAT-CHOREO-ADD; proof still on the target element; variants come only from AB-SPEC; this type is variant-scoped (a variant preset is a new asset id tagged set+alt, never an ASSET-PACK copy)"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual, structure, audio]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, preset_file, proof_still, effect_kind, target_element, blend_allowlist, feather_min, feather_max, anchor_word, named_offset, pulse_spacing_min_s, proof_record, target_element_sha, onsets_file, frame_w, frame_h, image_min_std, lead_inbox]
compartment: scene
ab_role: variant-scoped
ab_existing: refuse
info_flow: "PDF->assets"
deliverables: [{"kind": "preset", "path": "<preset_file>", "check": "jq -e --argjson allow <blend_allowlist> --argjson lo <feather_min> --argjson hi <feather_max> '((keys|sort)==([\"blend\",\"colour\",\"effect\",\"mask_feather\",\"mask_feather_unit\",\"mask_shape\",\"named_offset\",\"opacity\",\"target_element\",\"target_element_sha\"]|sort) or (keys|sort)==([\"anchor_word\",\"blend\",\"colour\",\"effect\",\"mask_feather\",\"mask_feather_unit\",\"mask_shape\",\"named_offset\",\"opacity\",\"target_element\",\"target_element_sha\"]|sort)) and (.effect|IN(\"pulse\",\"halo\",\"glow\",\"mask\")) and (.effect==\"<effect_kind>\") and (.blend|type==\"string\") and (.blend as $b|($allow|index($b))!=null) and (.mask_shape|IN(\"circle\",\"rect\",\"path\")) and (.mask_feather|type==\"number\") and .mask_feather>=$lo and .mask_feather<=$hi and (.mask_feather_unit==\"px\") and (.colour|test(\"^#[0-9a-fA-F]{6}$\")) and (.opacity|type==\"number\" and .>=0 and .<=1) and (.target_element==\"<target_element>\") and (.target_element_sha==\"<target_element_sha>\" and (.target_element_sha|test(\"^[0-9a-f]{64}$\"))) and (if .effect==\"pulse\" then (.anchor_word==\"<anchor_word>\") and (.named_offset==\"<named_offset>\") else (.named_offset==\"<named_offset>\") end)' <preset_file>"}, {"kind": "effect_proof", "path": "<preset_file>", "check": "python3 plans/core/jobs/asset_checks.py effect <preset_file> --still <proof_still> --spacing-min-s <pulse_spacing_min_s> --onsets <onsets_file> --target-element-sha <target_element_sha>"}, {"kind": "proof_still", "path": "<proof_still>", "check": "python3 plans/core/jobs/asset_checks.py still-ext <proof_still> && python3 plans/core/jobs/asset_checks.py dims <proof_still> --min-w <frame_w> --min-h <frame_h> && python3 plans/core/jobs/asset_checks.py content <proof_still> --min-std <image_min_std>"}, {"kind": "proof_record", "path": "<proof_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <proof_record> preset_sha <preset_file> && python3 plans/core/jobs/asset_checks.py record-sha-full <proof_record> proof_still_sha <proof_still> && python3 plans/core/jobs/asset_checks.py record-eq <proof_record> --equal 'target_element=<target_element>;target_element_sha=<target_element_sha>'"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
# MG-EFFECT — Effect preset pulse/halo/glow/mask
## 1. Start
Build one effect preset (pulse, halo, glow or mask) for one ASSET-PLAN row. Ready when: ASSET-PLAN row DONE at sha (medium motion, producer MG-EFFECT) names row id, panel cite, effect kind and target element; MG-ELEMENT or MG-RIG DONE for the target element; AUD-WORD-ONSETS DONE when kind is pulse; visual standards effect_blend_allow/effect_feather_px present (missing key STOP, else HELD held_on effect-standards); effect checker plan job (REV-GATE-BUILD, asset_checks effect mode) DONE (else HELD held_on effect-check); pulse instance carries scope.beat and anchor_word; one instance per plan row. Missing/sha-mismatch source or missing standard key: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; ASSET-PLAN row and panel cite at sha; target element record; (pulse) onsets record; standards groups [visual, structure, audio] injected whole; template/lifecycle. No transcript/ARC context beyond what ready_when names.
## 3. Steps
1. Claim: python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane> at fresh head (refuses non-CLAIMABLE; loser takes other work), claimed_by/at commit before work; read plan row at sha by id, target element record and (pulse) onsets record; resolve every instance_fill placeholder from plan row/standards; verify feather_min < feather_max, both from effect_feather_px standard, else STOP; target_files includes preset_file, proof_still, proof_record and hq note; target_element_sha is the full sha256 of the DONE target element record, onsets_file the AUD-WORD-ONSETS record (pulse; else the plan row file). (~1 min)
2. Build preset to the exact-key schema in the preset check (effect, blend, mask_shape, mask_feather+unit px, colour as #rrggbb hex only, opacity, target_element, target_element_sha, named_offset — 'none' when not pulse; pulse adds anchor_word from the stressed onset, S2; unknown keys refuse); render proof still on the target element to <proof_still> at <frame_w>x<frame_h>; write proof_record with preset_sha, proof_still_sha (full sha256 of the real files), target_element, target_element_sha. Variants come only from AB-SPEC; this type is variant-scoped — with scope.variant set, mint a new preset/proof/record set tagged set+alt and register the new asset id, never overwrite the base preset. (~6 min)
3. Run deliverable checks plus planted blend "scr", effect "banana" and out-of-range feather refusals; hand to ASSET-REGISTER, seal; readback: fetch remote head and confirm the seal commit sha is the remote head of the jobs branch named in instance source (prepared ≠ landed); write hq note with exactly the lines "instance: <instance_id>" and "result: <one-line result with evidence>" (asset_checks note parses key: value lines). (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Preset schema exact keys only (blend exact-match, never substring; colour #rrggbb; feather in px range; target_element_sha full 64-hex equal to the DONE element record sha); proof still passes still-ext/dims (min)/content and proof_record binds preset+still shas to target_element, so an unrelated noise still cannot seal without a matching record; asset_checks effect mode spec for REV-GATE-BUILD: verify anchor_word+named_offset against the onsets record (banana anchor refuses), measure pulse spacing from onsets >= spacing-min-s, measure feather on the still within the preset range, and compare the still against the target element at target_element_sha; HELD held_on effect-check until that mode lands — jq/record binding alone must not seal.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:MG-EFFECT@v5 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence, claimed_at/done_at, which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review reject makes -R for a different worker.
