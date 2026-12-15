---
type_id: MG-EFFECT
title: "Effect preset pulse/halo/glow/mask"
group: asset
subgroup: motion
version: 3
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
output: "effect preset record (schema in step 2) registered via ASSET-REGISTER for BEAT-VISUAL-ADD/BEAT-CHOREO-ADD; proof still on the target element; variants are ASSET-PACK, not this type"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual, structure, audio]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, preset_file, proof_still, effect_kind, target_element, blend_allowlist, feather_min, feather_max, anchor_word, named_offset, pulse_spacing_min_s, frame_w, frame_h, image_min_std, lead_inbox]
compartment: scene
info_flow: "PDF->assets"
deliverables: [{"kind": "preset", "path": "<preset_file>", "check": "jq -e --argjson allow <blend_allowlist> --argjson lo <feather_min> --argjson hi <feather_max> '(.effect|IN(\"pulse\",\"halo\",\"glow\",\"mask\")) and (.effect==\"<effect_kind>\") and (.blend|type==\"string\") and (.blend as $b|($allow|index($b))!=null) and (.mask_shape|IN(\"circle\",\"rect\",\"path\")) and (.mask_feather|type==\"number\") and .mask_feather>=$lo and .mask_feather<=$hi and (.mask_feather_unit==\"px\") and (.colour|type==\"string\" and length>0) and (.opacity|type==\"number\" and .>=0 and .<=1) and (.target_element==\"<target_element>\") and (if .effect==\"pulse\" then (.anchor_word==\"<anchor_word>\") and (.named_offset==\"<named_offset>\") else true end)' <preset_file>"}, {"kind": "effect_proof", "path": "<preset_file>", "check": "python3 plans/core/jobs/asset_checks.py effect <preset_file> --still <proof_still> --spacing-min-s <pulse_spacing_min_s>"}, {"kind": "proof_still", "path": "<proof_still>", "check": "python3 plans/core/jobs/asset_checks.py still-ext <proof_still> && python3 plans/core/jobs/asset_checks.py dims <proof_still> --min-w <frame_w> --min-h <frame_h> && python3 plans/core/jobs/asset_checks.py content <proof_still> --min-std <image_min_std>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
1. Claim: python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane> at fresh head (refuses non-CLAIMABLE; loser takes other work), claimed_by/at commit before work; read plan row at sha by id, target element record and (pulse) onsets record; resolve every instance_fill placeholder from plan row/standards; verify feather_min < feather_max, both from effect_feather_px standard, else STOP; target_files includes preset_file, proof_still and hq note. (~1 min)
2. Build preset to the schema in the preset check (effect, blend, mask_shape, mask_feather+unit px, colour, opacity, target_element; pulse adds anchor_word + named_offset from the stressed onset, S2); render proof still on the target element to <proof_still> at <frame_w>x<frame_h>. Variants are ASSET-PACK, not this type. (~6 min)
3. Run deliverable checks plus planted blend "scr", effect "banana" and out-of-range feather refusals; hand to ASSET-REGISTER, seal; readback: fetch remote head and confirm the seal commit sha is the remote head of the jobs branch named in instance source (prepared ≠ landed); write hq note with exactly the lines "instance: <instance_id>" and "result: <one-line result with evidence>" (asset_checks note parses key: value lines). (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Preset schema exact (blend exact-match, never substring; feather in px range); proof still passes still-ext/dims (min)/content; pulse spacing + measured feather by asset_checks effect mode, HELD held_on effect-check until REV-GATE-BUILD builds it.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:MG-EFFECT@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence, claimed_at/done_at, which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review reject makes -R for a different worker.
