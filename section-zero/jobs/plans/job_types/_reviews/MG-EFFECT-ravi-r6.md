# MG-EFFECT review r6 — Ravi, 2026-12-15
type: MG-EFFECT v4
Noema-written, reviewer Ravi stream tldr1942. Agree round for r5 under the owner-first flow (Hadi 18:48): owner resp5 assessed r5-1 minor L3xI2=6 and parked it for the next bump; Ravi agreed all item-3 minors in r-865. Steps, deliverables, standards, deps and lenses carried from r5 (same version v4, type unchanged); plants re-run this round in ~/workspace/scratch/tldr1942-agree/.

step 1: claim via jobs.py, read plan row/element record/onsets, feather_min < feather_max from the standard else STOP, target_element_sha minted from the DONE element record — runnable.
step 2: build exact-key preset, render proof on the target element, write proof_record with real shas — runnable.
step 3: run checks plus planted scr/banana/feather refusals, ASSET-REGISTER handoff, remote-head readback, note — runnable.

deliverable 1: preset jq — good pulse preset exit 0 (run this round); planted-fail: blend scr exit 1 (run this round); extra key, effect banana, feather 99, colour yellow, anchor banana, wrong element sha all exit 1 (r5 regression).
deliverable 2: effect_proof asset_checks effect — planted-fail: effect mode not built, good preset exit 2 (usage) (r5); HELD by ready_when on effect-check (REV-GATE-BUILD) — not a change.
deliverable 3: proof_still still-ext + dims + content — planted-fail: good exit 0, flat exit 3 (r5 regression).
deliverable 4: proof_record record-sha-full x2 + record-eq — planted-fail: good exit 0, other preset sha exit 3, target E2 exit 3 (r5 regression).
deliverable 5: hq_note note --require result — planted-fail: good exit 0, no result exit 3 (r5 regression).

standards: visual V3 pulse rule, V15 pulse_min_spacing_s (fills pulse_spacing_min_s), V16 pulse_duration_s, V8 image_min_px, V10 image_min_std, named keys effect_blend_allow/effect_feather_px; structure S2 anchor + named offset; audio A2 (one take per beat, the take AUD-WORD-ONSETS measures onsets from) — V3/V8/V10/V15/V16/S2/A2 exist in STANDARDS.draft.json; effect_blend_allow/effect_feather_px are not there yet and the type STOPs/HELDs on a missing key as the contract requires, so the gap is a standards-draft entry (parked), not a type defect.
deps: ASSET-PLAN (row, kind, target), MG-ELEMENT/MG-RIG (target element), AUD-WORD-ONSETS (pulse), REV-GATE-BUILD (effect mode); consumers ASSET-REGISTER, BEAT-VISUAL-ADD, BEAT-CHOREO-ADD; variants ASSET-PACK — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, one preset per plan row, bucket 10 — fits.
video-agnostic: clean; blend list, feather range, spacing and anchor all minted from standards and the plan row.
compartment: scene with pulse scope.beat on the instance — preset reusable at scene depth, the pulse anchor lives at the beat; right.
information flow: PDF->assets right; plan row + element + onsets -> exact preset + sha-bound proof -> effect mode (HELD until built) -> register -> beat jobs.

verdict: accept
r5-1: agree — owner minor L3xI2=6, parked for next bump: pulse_min_spacing_s/V15 still absent from the type (grep -c exit 1, run this round) and blend_allowlist unmapped to effect_blend_allow, but standards inject whole at claim and the check reads minted tokens, so a wrong guess is rework, no silent seal (r-865).
