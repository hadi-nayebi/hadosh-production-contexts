# MG-LABEL review r5 — Ravi, 2026-12-15
type: MG-LABEL v5
Noema-written (writer Noema, reviewer Ravi); lock claimed by ravi stream rev-3; convergence round (r-821): r4 change lines re-checked + regression of every v5 deliverable check, planted inputs in ~/workspace/scratch/revpile/MG-LABEL/ (setup.py + ../harness.py), run from ~/workspace/section-zero/polish with tokens substituted (scene sc-a, anchors ["E1"], states ["in","hold","out"], label_min_px 40, contrast 4.5, max 3, 1920x1080, image_min_std 12, instance T1).

## Prior change lines vs v5
r4 label_file schema: DONE — exact schema {scene_id, transcript_sha, labels[{id, text, anchor_id, states, size_px, contrast}]} in output, step 2 and the jq half of the labels check, and labels mode behaviour (verbatim substring of locked transcript at sha, anchors, states, font, size, contrast, max, unique ids) listed in Start as the REV-GATE-BUILD spec; invented text now has a defined refusal (labels mode, HELD until built).
r4 proof_still tied: DONE — proof_record binds label_file_sha, scene_still_sha, proof_still_sha (record-sha-full x3) and scene_id; planted noise still refused by content (exit 3), a record naming a different still exit 3, wrong label sha exit 3, wrong scene_id exit 3, good exit 0.
r4 output/inputs: DONE — output names label_file + proof_still + proof_record; inputs name the locked transcript file and anchor producers MG-ELEMENT/BL-MODEL.

step 1: claim via jobs.py, fills incl. scene_still and anchor set, target_files label_file/proof_still/proof_record/note — runnable.
step 2: write exact-schema label_file from verbatim narration, render phone-width proof over scene_still, write proof_record with three full shas — runnable.
step 3: checks, ASSET-REGISTER handoff, remote-head readback, instance/result note — runnable.

deliverable 1: labels asset_checks labels + jq — planted-fail: labels mode not built, good label_file exit 2 (usage) (run); ready_when HELDs on the labels checker plan job REV-GATE-BUILD, so nothing seals on jq alone — not a change.
deliverable 2: proof_still still-ext + dims + content — planted-fail: good exit 0, random-noise still exit 3, flat grey exit 3 (run).
deliverable 3: proof_record record-sha-full x3 + record-eq scene_id — planted-fail: good exit 0, zero label sha exit 3, scene sc-b exit 3, noise-still sha exit 3 (run).
deliverable 4: hq_note note --require result — planted-fail: good exit 0, wrong instance exit 3 (run).

standards: transcript T1 (locked transcript, verbatim text); visual named keys label_font/label_min_px/label_min_contrast/label_states plus V8 image_min_px and V10 image_min_std for the proof; structure S1 — T1/V8/V10/S1 exist in STANDARDS.draft.json; the four label_* keys are not there yet and the type HELDs at mint on a missing key as the contract requires, so the gap is a standards-draft entry (parked), not a type defect.
deps: ASSET-PLAN (labels row, anchors, stage), MG-ELEMENT/BL-MODEL (anchor elements), BL-STILL (scene still), REV-GATE-BUILD (labels mode), consumed by ASSET-REGISTER — all types exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, one scene's label set, bucket 10 — fits.
video-agnostic: clean; text comes only from the locked transcript at sha, all bounds minted.
compartment: scene — labels belong to the scene they annotate; right.
information flow: PDF->assets right; transcript + plan row + anchors -> label_file + proof bound by shas -> labels mode (HELD until built) -> register.

verdict: accept
