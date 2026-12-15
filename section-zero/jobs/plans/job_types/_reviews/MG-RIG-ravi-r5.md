# MG-RIG review r5 — Ravi, 2026-12-15
type: MG-RIG v5
Noema-written (writer Noema, reviewer Ravi); lock claimed by ravi stream rev-3; convergence round (r-821): r4 change lines re-checked + regression of every v5 deliverable check, planted inputs in ~/workspace/scratch/revpile/MG-RIG/ (setup.py + ../harness.py), run from ~/workspace/section-zero/polish with tokens substituted (rig_arrow_count 3 as a test value, rig_labels_max 3, stage early, 1920x1080, image_min_std 12, instance T1).

## Prior change lines vs v5
r4 rig_file schema per kind: DONE — Context defines exact keys per kind (arrows/fan/sphere), no times at any depth, and the refusals rig mode must make (extra/missing fields, coplanar fan, arrow_count vs keyed standard, label cap by stage, non-numeric tips) as the REV-GATE-BUILD spec.
r4 interim jq refuses kind-required fields: DONE — planted arrows without tips exit 1, kind-label-only fan exit 1, fan with 2 tips exit 1, sphere radius 0 exit 1, nested times exit 1, 4 labels over cap 3 exit 1; good arrows and good fan exit 0. Coplanarity stays rig mode (HELD), and step 3 says interim jq is never the seal proof.
r4 proof tied + compartment: DONE — proof_record binds rig_sha and proof_still_sha (record-sha-full x2), planted record naming another rig exit 3; compartment scene, justified in Context as aligned with MG siblings.

step 1: claim via jobs.py, fills incl. rig_labels_max resolved by stage (missing key STOP), target_files rig/proof/record/note — runnable.
step 2: build one rig from keyed standards, no stored times, non-coplanar fan, proof still + proof_record — runnable.
step 3: checks (interim never the seal proof), ASSET-REGISTER handoff, remote-head readback, note — runnable.

deliverable 1: rig asset_checks rig — planted-fail: rig mode not built, good rig exit 2 (usage) (run); ready_when HELDs on the rig checker plan job REV-GATE-BUILD — not a change.
deliverable 2: rig_interim jq — planted-fail: good arrows/fan exit 0; missing tips, label-only, 2-tip fan, zero radius, times, over label cap all exit 1 (run).
deliverable 3: proof_still still-ext + dims + content — planted-fail: good exit 0, flat grey exit 3 (run).
deliverable 4: proof_record record-sha-full x2 — planted-fail: good exit 0, other rig's sha exit 3 (run).
deliverable 5: hq_note note --require result — planted-fail: good exit 0, empty result exit 3 (run).

standards: visual V1 (13-arrow rule, the source of rig_arrow_count), V2 real 3D, V8 image_min_px, V10 image_min_std, named keys rig_arrow_count/rig_labels_early/rig_labels_later; structure S2 (no stored times) — V1/V2/V8/V10/S2 exist in STANDARDS.draft.json; the three rig_* keys are not there yet (V1 is a rule without a key) and the type STOPs at mint on a missing key as the contract requires, so the gap is a standards-draft entry (parked), not a type defect.
deps: ASSET-PLAN (motion row, kind, stage), BL-MODEL/MG-LABEL when the row depends, REV-GATE-BUILD (rig mode), consumed by ASSET-REGISTER — all types exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, one parameterised rig, bucket 10 — fits.
video-agnostic: clean; arrow count and label caps are keyed standards, never in the type (the test value 3 is mine).
compartment: scene, aligned with MG siblings; one rig serves one scene.
information flow: PDF->assets right; plan row + keyed standards -> rig_file + sha-bound proof -> rig mode (HELD until built) -> register.

verdict: accept
