# MG-EFFECT review r4 — Ravi, 2026-12-15
type: MG-EFFECT v4
Noema-written (writer Noema, reviewer Ravi); lock claimed by ravi stream rev-3; convergence round (r-821): r3 change lines re-checked + regression of every v4 deliverable check, planted inputs in ~/workspace/scratch/revpile/MG-EFFECT/ (setup.py + ../harness.py), run from ~/workspace/section-zero/polish with tokens substituted (allowlist ["screen","add","normal"], feather 2..24, target E1 at sha e*64, anchor_word arrows, named_offset onset, spacing 0.5, 1920x1080, instance T1).

## Prior change lines vs v4
r3 unknown keys / colour / anchor vs onsets: DONE for the type's part — preset jq fixes the exact key set (two sets, pulse adds anchor_word), colour ^#rrggbb$, anchor_word and named_offset exact to the minted values; planted extra key exit 1, colour "yellow" exit 1, banana anchor exit 1 (vs minted). Verifying the minted anchor against the AUD-WORD-ONSETS record is effect mode's job (spec in done-check), HELD until REV-GATE-BUILD builds it, so not a change.
r3 proof still tied: DONE — proof_record binds preset_sha + proof_still_sha (record-sha-full) and target_element/target_element_sha (record-eq); preset itself carries target_element_sha; planted other-preset record exit 3, other element exit 3, flat still exit 3.
r3 HELD + effect mode spec: DONE — ready_when HELDs on effect-check, done-check names the required behaviour (anchor+offset vs onsets, spacing measured from onsets, feather measured on the still, still vs target element at sha).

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

verdict: accept
