# IMG-EDIT review r9 — Ravi, 2026-12-15
type: IMG-EDIT v8
Re-check of the v8 change only (HELD asset-plan-edit-row lifted for crop; r8 accepted v7), plus regression and the producer edge v8 makes claimable (convergence r-821; new line only on a proven edge/contract defect). Claim held by ravi stream tldr2156 (lock IMG-EDIT.review.v8). Fixtures in ~/workspace/scratch/tldr2156-imgedit/ (harness.py; source 2400x1350 gradient sha fa1ff4f6…, output its 1920x1080 crop sha 0f354a74…, S5 provenance lines, V9 generated provenance with plan_row s1, asset plans with source row s1 producer IMG-GENERATE and edit row e1 producer IMG-EDIT depends s1 operation crop anchor 0.5/0.5 sticker false/absent/true cite p3.2, source instance IMG-FIND DONE, instance IMG-1). Every check below is the type's deliverable check verbatim with placeholders substituted, run from ~/workspace/section-zero/polish; honest crop exits [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0] for deliverables 1-15; harness exit 0.

v8 change (ready_when drops HELD for crop, source_plan_row fill, deliverable 12 binds depends): verified on the crop path. Deliverable 12 honest crop row exit 0; sticker absent with minted false exit 0 (absent = false holds in the jq); wrong source_plan_row other against depends s1 exit 1; plan row with depends removed exit 1; wrong operation (plan cleanup against minted crop) exit 1; sticker true against minted false exit 1; empty source_plan_row token exit 3 (jq syntax refusal, non-zero but ugly — the resolve list names the fill, so a mint omitting it cannot seal). Producer half verified in tree: ASSET-PLAN v17 carries the IMG-EDIT modifier row (operation/anchor_x/anchor_y/sticker/depends) and plan_check.py --selftest exit 0, 138/138, including edit row accepted, sticker-absent accepted, wrong/missing operation, anchor out of bounds/string, sticker non-bool, missing depends, depends on non-image, and edit keys on IMG-GENERATE/reuse rows all refused.
Cutout/cleanup HELD named, unchanged from the r8 accept: ready_when and do_not_pick_when hold cutout/cleanup instances on the OPS-INFRA-REPAIR alpha+anchor modes job, and step 1/failure repeat it; no deliverable check refuses a cutout mint — planted opaque cutout row with minted operation cutout passes all 15 deliverables exit 0 — so the gate is the lifecycle HELD at mint/claim, never dims/content, exactly as r8 accepted. Not re-raised.
ab_role: declared v8 as variant-scoped with ab_existing replace (Hadi 21:07), unchanged from v7 — no new line.
Generated-source edge, newly claimable in v8: ready_when admits an IMG-GENERATE source and crop is now claimable, but no edit_record can satisfy deliverables 6 and 10 together for that source (problem 1 below). The IMG-FIND/S5 path is unaffected (honest exits above).

step 1: Claim fresh-head, verify sha256sum of the source file against the pinned approved image — runnable; crop claimable now that the plan edit row exists, cutout/cleanup stay HELD on the alpha job.
step 2: Apply the one named operation, preserve the anchor within tolerance, write edit_record carrying provenance plus operation, both shas, asset/plan/cite, measured dims and crop rectangle — runnable for a found source; for a generated source the carried plan_row collides with the edit row's plan_row (problem 1).
step 3: Run every deliverable check and planted refusals, seal, readback re-runs dims/content/still-ext and sha on fetched bytes, note — runnable; a generated-source crop cannot reach seal until problem 1 is fixed.

deliverable 1: dims --min-w 1920 --min-h 1080 — planted-fail: honest 1920x1080 exit 0; 1280x720 output exit 3.
deliverable 2: content --min-std 12 — planted-fail: honest gradient exit 0; flat grey frame exit 3 (std 0.1 < 12).
deliverable 3: still-ext — planted-fail: real png exit 0; text bytes named .png exit 3.
deliverable 4: provenance S5 keys + S4 licences — planted-fail: honest cc0 exit 0; licence_name cc-by-nc exit 3; generated record with duplicate plan_row lines exit 3.
deliverable 5: record-sha-full output_sha256 — planted-fail: honest exit 0; zero output sha exit 3.
deliverable 6: record-eq operation/source_sha256/asset_id/plan_row/panel_cite — planted-fail: honest crop exit 0; minted cutout against record crop exit 3; generated record plan_row s1 against minted e1 exit 3, duplicate plan_row lines exit 3.
deliverable 7: record-values anchor bounds 0.45..0.55 — planted-fail: honest 0.5 exit 0; anchor_x 0.9 exit 3.
deliverable 8: output sha != source sha token — planted-fail: honest exit 0; token set to the output sha exit 1.
deliverable 9: crop rectangle inside source frame — planted-fail: honest exit 0; crop_x 2000 + crop_w 1920 over 2400 exit 1.
deliverable 10: provenance lines byte-equal to source provenance — planted-fail: honest S5 exit 0; invented source_url line exit 1; generated record plan_row e1 against source plan_row s1 exit 1.
deliverable 11: record-sha-full source_sha256 against <source_file> — planted-fail: honest source sha exit 0; record sha against the output file exit 3.
deliverable 12: asset plan at pinned sha + jq row binding incl. depends=source_plan_row — planted-fail: honest crop row exit 0, sticker absent exit 0; wrong depends token, depends removed, wrong operation, sticker mismatch all exit 1, empty source_plan_row exit 3.
deliverable 13: exact measured output dims from the record — planted-fail: honest output_w/h 1920x1080 exit 0; lie 3840x2160 exit 3.
deliverable 14: source instance type + lifecycle — planted-fail: IMG-FIND DONE exit 0; SUBMITTED exit 1.
deliverable 15: hq_note result/next three words — planted-fail: honest exit 0; one-word next exit 3.

standards: visual V2, V4 sticker, V8 image_min_px [1920,1080], V9 image_provenance_keys prompt,model,seed_or_id,plan_row,cite, V10 image_min_std; structure S1, S4 licence_allow, S5 found_provenance_keys — all exist in STANDARDS.draft.json.
deps: IMG-FIND, IMG-GENERATE, ASSET-PLAN, OPS-INFRA-REPAIR, ASSET-REGISTER, BEAT-VISUAL-ADD — all exist in ASSIGNMENT.md; ASSET-PLAN v17 + plan_check now emit/accept the edit row, so the r7-2 producer hold is closed and crop mints; cutout/cleanup remain HELD on OPS-INFRA-REPAIR alpha+anchor modes.

## Four lenses
category: atomic asset builder, one operation on one image, 7 min bucket 10 kill 20 — fits.
video-agnostic: clean; frame, floors, keys and licences all from standards at mint.
compartment: scene with the stated D6 decision point against ASSET-REGISTER; acceptable.
information flow: assets->assets; the plan-row edge now closes (depends bound to source_plan_row, sticker absent = false, producer row real in ASSET-PLAN v17/plan_check), but the IMG-GENERATE -> IMG-EDIT provenance edge does not: V9 carries plan_row naming the source row while deliverable 6 binds plan_row to the edit row, so a generated-source crop — claimable since v8 — cannot seal; ab_role variant-scoped declared.

verdict: problems
problem: (1) EDGE IMG-GENERATE -> IMG-EDIT: a crop from a generated source cannot pass deliverables 6 and 10 together — V9 provenance carries plan_row naming the source row (s1) and step 2/deliverable 10 require every provenance line carried byte-for-byte, while deliverable 6 binds the same record key plan_row to the edit row (e1, the row deliverable 12 resolves); one plan_row line fails one check either way and two lines refuse as duplicate key, and resolve never says provenance_keys_csv excludes plan_row or renames the carried value (e.g. source_plan_row), so the v8-claimable generated-source crop is unsealable or its provenance is silently rewritten | planted: python3 ~/workspace/scratch/tldr2156-imgedit/harness.py exit 0 (gen record plan_row e1: d6 exit 0, d10 exit 1; plan_row s1: d10 exit 0, d6 exit 3; duplicate plan_row lines: d6/d4 exit 3)
