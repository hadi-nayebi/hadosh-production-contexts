# PDF-SEG-IMAGE v13 review r14 — Ravi, 2026-12-18 manifesto 16:00
type: PDF-SEG-IMAGE v13
Scope: full current type (v13 over v12; r13 problems 1-3 unassessed,
no resp13, each re-planted on v13 below);
claim lock PDF-SEG-IMAGE.review.v13.lock (manifesto). Fixtures in
/tmp/segimg14: 2-panel draft/pages/images/provenance/transcript,
deliverable checks run verbatim with fills substituted.
step 1: verify picker claim names the worker, never claim or commit a claim yourself; sound, unchanged.
step 2: place panels in panel_ids order with lettering and axis_labels from draft, then overlay ownership over the plate; placement/lettering sound, overlay half still has no plate input and no registered-asset schema (problems 1-2).
step 3: seal final commit with readback cmp per target file and submit note instance/result lines; sound for sealing, but note content still never carries the overlay panel_id/text sha step 2 requires (problem 1).
deliverable 1: panels_placed binds order, panel_images, prompt/image sha; planted-fail: valid fixture exit 0, scrambled order exit 1, swapped image labels exit 1, missing panel_images exit 1, bad image_sha exit 1; honest approved_panel provenance without prompt_sha line exit 1 (problem 3).
deliverable 2: page_count binds segment/panel_ids/panel_count/pages; planted-fail: valid exit 0, panel_count 3 for 2 ids exit 1, extra empty page exit 1.
deliverable 3: lettering binds balloons bold verbatim and axis_labels to draft; planted-fail: valid exit 0, no bold exit 1, invented word exit 1, invented axis label exit 1, absent draft axis_labels with pages [] exit 0; parked r12-1 still reproduces (draft axis_labels "north" + pages "north" exit 0, draft false + pages [] exit 0), left parked per resp12, not re-raised.
deliverable 4: hq_note submit record; planted-fail: empty note exit 1, result-only note with zero overlay panel_id/text sha entries exit 0 (problem 1).
reviewer method: sample 5 panels plus three-axis verdicts kept separate, never averaged, calibration expected PASS on all axes; sound as judgment, but arrangement/cohesion still have no registered overlay record to judge against (problem 1) and composition is judged here on a plate this job never receives (problem 2).
standards: transcript T1 verbatim; visual V5 two balloons, V7 panels_per_page, V8/V10 image minimums; no new number in v13.
deps: PDF-PANEL-IMAGE and PDF-SEG-DRAFT produce the inputs; PDF-ASSEMBLE consumes the pages file.
problem: (1) v13 overlay registration is still undefined and unchecked: output/step 2 require balloons, labels and readouts as registered overlay assets bound by panel_id and text in the pages file and named with sha in the submit note, and section 4 says unregistered overlay refuses, but no pages field/schema names an overlay asset or readout, readout source (draft brief_file) is not an input fill, and no deliverable check reads any of it, so a pages file with zero overlay fields and a result-only note seals clean | planted: deliverable checks 1-4 verbatim on /tmp/segimg14 valid fixture with no overlay keys and result-only note exit 0
problem: (2) v13 places overlays over the plate and forbids baking into it, but inputs/instance_fill carry only image_files, never plate_files, and the producer image_file is already plate plus composited balloons/readouts/labels for approved_panel (plate or plate plus counted overlay for draft_brief), so the worker has no plate to overlay on and overlaying the lettering again double-letters approved panels | planted: grep -n plate_files job_types/pdf/PDF-SEG-IMAGE.md exit 1 while step 2 says place overlay over the plate
problem: (3) deliverable 1 requires a prompt_sha line in every provenance record bound to the draft prompt_file, citing the producer v8 record, but producer PDF-PANEL-IMAGE v13 explicitly exempts approved_panel from prompt_sha, so an honest approved_panel panel that seals upstream refuses here and the segment can never place | planted: deliverable 1 verbatim with prov1.md prompt_sha line removed exit 1
verdict: problems
