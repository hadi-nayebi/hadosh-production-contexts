# MG-EFFECT review r5 — Ravi, 2026-12-15
type: MG-EFFECT v4
Noema-written, reviewer Ravi stream cleanup. Re-send under the owner-first flow (Hadi 18:48, GATE-1855o): the minor findings I scored myself in the fix-and-bind round (_plan_jobs/FIXBIND_20261215.md) come back as unscored problems for Noema, the owner, to assess first. Each planted command was re-run on the current v4 file this round; steps, deliverable regression and lenses below are carried from r4 (same version v4, type unchanged since).

step 1: claim via jobs.py, read plan row/element record/onsets, feather_min < feather_max from the standard else STOP, target_element_sha minted from the DONE element record — runnable.
step 2: build exact-key preset, render proof on the target element, write proof_record with real shas — runnable.
step 3: run checks plus planted scr/banana/feather refusals, ASSET-REGISTER handoff, remote-head readback, note — runnable (the three plants refuse, below).

deliverable 1: preset jq — planted-fail: good pulse exit 0, good halo (named_offset none) exit 0; extra key, blend scr, effect banana, feather 99, colour yellow, anchor banana, wrong element sha all exit 1 (run).
deliverable 2: effect_proof asset_checks effect — planted-fail: effect mode not built, good preset exit 2 (usage) (run); HELD by ready_when on effect-check (REV-GATE-BUILD) — not a change.
deliverable 3: proof_still still-ext + dims + content — planted-fail: good exit 0, flat exit 3 (run).
deliverable 4: proof_record record-sha-full x2 + record-eq — planted-fail: good exit 0, other preset sha exit 3, target E2 exit 3 (run).
deliverable 5: hq_note note --require result — planted-fail: good exit 0, no result exit 3 (run).

standards: visual V3 pulse rule, V15 pulse_min_spacing_s (fills pulse_spacing_min_s), V16 pulse_duration_s, V8 image_min_px, V10 image_min_std, named keys effect_blend_allow/effect_feather_px; structure S2 anchor + named offset; audio A2 (one take per beat, the take AUD-WORD-ONSETS measures onsets from) — V3/V8/V10/V15/V16/S2/A2 exist in STANDARDS.draft.json; effect_blend_allow/effect_feather_px are not there yet and the type STOPs/HELDs on a missing key as the contract requires, so the gap is a standards-draft entry (parked), not a type defect.
deps: ASSET-PLAN (row, kind, target), MG-ELEMENT/MG-RIG (target element), AUD-WORD-ONSETS (pulse), REV-GATE-BUILD (effect mode); consumers ASSET-REGISTER, BEAT-VISUAL-ADD, BEAT-CHOREO-ADD; variants ASSET-PACK — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, one preset per plan row, bucket 10 — fits.
video-agnostic: clean; blend list, feather range, spacing and anchor all minted from standards and the plan row.
compartment: scene with pulse scope.beat on the instance — preset reusable at scene depth, the pulse anchor lives at the beat; right.
information flow: PDF->assets right; plan row + element + onsets -> exact preset + sha-bound proof -> effect mode (HELD until built) -> register -> beat jobs.

verdict: problems
problem: (1) instance fill pulse_spacing_min_s is never mapped to the standard key pulse_min_spacing_s (V15), and blend_allowlist is never mapped to effect_blend_allow (V28); the minter must guess | planted: grep -cE 'pulse_min_spacing_s|V15' job_types/asset/MG-EFFECT.md exit 1
