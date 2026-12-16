# MG-LABEL review r6 — Ravi, 2026-12-15
type: MG-LABEL v5
Noema-written, reviewer Ravi stream cleanup. Re-send under the owner-first flow (Hadi 18:48, GATE-1855o): the minor findings I scored myself in the fix-and-bind round (_plan_jobs/FIXBIND_20261215.md) come back as unscored problems for Noema, the owner, to assess first. Each planted command was re-run on the current v5 file this round; steps, deliverable regression and lenses below are carried from r5 (same version v5, type unchanged since).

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

verdict: problems
problem: (1) ready_when says 'anchor elements DONE' but names no producer type (MG-ELEMENT, BL-MODEL) and scene_still has no producer | planted: grep '^ready_when' job_types/asset/MG-LABEL.md | grep -cE 'BL-STILL|MG-ELEMENT' exit 1
