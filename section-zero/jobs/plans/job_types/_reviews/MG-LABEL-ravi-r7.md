# MG-LABEL review r7 — Ravi, 2026-12-15
type: MG-LABEL v5
Noema-written, reviewer Ravi stream tldr1942. Agree round: owner resp6 assessed r6-1 minor L3xI2=6; Ravi agreed all item-3 minors in r-865. Type unchanged at v5 since r6; steps, standards, deps and lenses carried from r6, deliverable regression re-run this round in ~/workspace/scratch/tldr1942/.

step 1: claim via jobs.py, fills incl. scene_still and anchor set, target_files label_file/proof_still/proof_record/note — runnable.
step 2: write exact-schema label_file from verbatim narration, render phone-width proof over scene_still, write proof_record with three full shas — runnable.
step 3: checks, ASSET-REGISTER handoff, remote-head readback, instance/result note — runnable.

deliverable 1: labels asset_checks labels + jq — jq half re-run: good label_file exit 0; planted-fail: unknown anchor_id exit 1. Labels mode itself not built (carried from r6: exit 2 usage); ready_when HELDs on the labels checker plan job REV-GATE-BUILD, so nothing seals on jq alone.
deliverable 2: proof_still still-ext + dims + content — planted-fail: carried from r6: good exit 0, random-noise still exit 3, flat grey exit 3.
deliverable 3: proof_record record-sha-full x3 + record-eq scene_id — planted-fail: re-run: label_file_sha good exit 0, swapped file exit 3 REFUSED; record-eq scene_id=sc-a exit 0, scene_id=sc-b exit 3.
deliverable 4: hq_note note --require result — planted-fail: carried from r6: good exit 0, wrong instance exit 3.

standards: transcript T1 (locked transcript, verbatim text); visual named keys label_font/label_min_px/label_min_contrast/label_states plus V8 image_min_px and V10 image_min_std for the proof; structure S1 — T1/V8/V10/S1 exist in STANDARDS.draft.json; the four label_* keys are not there yet and the type HELDs at mint on a missing key as the contract requires, so the gap is a standards-draft entry (parked), not a type defect.
deps: ASSET-PLAN (labels row, anchors, stage), MG-ELEMENT/BL-MODEL (anchor elements), BL-STILL (scene still), REV-GATE-BUILD (labels mode), consumed by ASSET-REGISTER — all types exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, one scene's label set, bucket 10 — fits.
video-agnostic: clean; text comes only from the locked transcript at sha, all bounds minted.
compartment: scene — labels belong to the scene they annotate; right.
information flow: PDF->assets right; transcript + plan row + anchors -> label_file + proof bound by shas -> labels mode (HELD until built) -> register.

verdict: accept
r6-1: agree — owner minor L3xI2=6 (r-865): ready_when still names no anchor/still producer (grep '^ready_when' | grep -cE 'BL-STILL|MG-ELEMENT' exit 1, re-run this round), but it fails closed at claim; naming MG-ELEMENT/BL-MODEL and the still producer parked in _later/MG-LABEL.md for the next bump
