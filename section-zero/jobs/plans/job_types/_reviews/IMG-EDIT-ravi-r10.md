# IMG-EDIT review r10 — Ravi, 2026-12-15
type: IMG-EDIT v9
Verify round only: re-check of r9-1 + owner resp10, plus regression of all checks (convergence r-821; new line only on a proven edge/contract defect). Claim held by ravi stream tldr2232-imgedit (lock IMG-EDIT.review.v9). Start 2026-12-15T22:36:04-05:00, end 2026-12-15T22:38:03-05:00. Fixtures in ~/workspace/scratch/tldr2232-imgedit/ (harness.py, run.log; source 2400x1350 gradient sha fa1ff4f6…, output its 1920x1080 crop sha 0f354a74…, S5 found provenance, V9 generated provenance with plan_row s1, asset plan source row s1 producer IMG-GENERATE and edit row e1 producer IMG-EDIT depends s1 operation crop anchor 0.5/0.5 sticker false/absent cite p3.2, source instance IMG-GENERATE DONE, instance IMG-1). Every check below is the type's deliverable check verbatim with placeholders substituted, run from ~/workspace/section-zero/polish; harness exit 0, SUMMARY ALL AS EXPECTED. Honest found-source crop exits [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0] for deliverables 1-15, and honest generated-source crop likewise [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0] with mint dropping --licences on deliverable 4 as resolve states (D6).

r9-1: verified python3 ~/workspace/scratch/tldr2232-imgedit/harness.py exit 0 — generated-source record plan_row e1 + source_plan_row s1 with provenance_keys_csv prompt,model,seed_or_id,cite (mint minus plan_row) passes deliverable 10 exit 0 and deliverable 6 exit 0, where the old csv including plan_row refuses deliverable 10 exit 1 (the r9 unsealable pair); source_plan_row wrong refuses deliverable 6 exit 3, plan_row s1-only with no source_plan_row refuses deliverable 6 exit 3, and an invented seed refuses deliverable 10 exit 1, so carried provenance stays byte-bound while the edit row and source row are bound separately

step 1: Claim fresh-head, verify sha256sum of the source file against the pinned approved image — runnable; crop claimable, cutout/cleanup stay HELD on the alpha+anchor modes job.
step 2: Apply the one named operation, preserve the anchor within tolerance, write edit_record carrying provenance except plan_row, source_plan_row for the source row, plan_row for the edit row, both shas, measured dims and crop rectangle — runnable for found and generated sources alike now.
step 3: Run every deliverable check and planted refusals, seal, readback re-runs dims/content/still-ext and sha on fetched bytes, note — runnable; a generated-source crop reaches seal under v9.

deliverable 1: dims --min-w 1920 --min-h 1080 — planted-fail: honest 1920x1080 exit 0; 1280x720 output exit 3.
deliverable 2: content --min-std 12 — planted-fail: honest gradient exit 0; flat grey frame exit 3 (std 0.1 < 12).
deliverable 3: still-ext — planted-fail: real png exit 0; text bytes named .png exit 3.
deliverable 4: provenance keys + licences — planted-fail: honest S5 cc0 exit 0 and honest V9 generated exit 0 with mint-dropped --licences; licence_name cc-by-nc exit 3.
deliverable 5: record-sha-full output_sha256 — planted-fail: honest exit 0; zero output sha exit 3.
deliverable 6: record-eq operation/source_sha256/asset_id/plan_row/source_plan_row/panel_cite — planted-fail: honest crop exit 0 for both sources; minted cutout against record crop exit 3; source_plan_row wrong exit 3; plan_row s1-only exit 3.
deliverable 7: record-values anchor bounds 0.45..0.55 — planted-fail: honest 0.5 exit 0; anchor_x 0.9 exit 3.
deliverable 8: output sha != source sha token — planted-fail: honest exit 0; token set to the output sha exit 1.
deliverable 9: crop rectangle inside source frame — planted-fail: honest exit 0; crop_x 2000 + crop_w 1920 over 2400 exit 1.
deliverable 10: provenance lines byte-equal over provenance_keys_csv minus plan_row — planted-fail: honest S5 and honest generated exit 0; invented source_url exit 1; invented seed exit 1; old csv including plan_row on the generated record exit 1.
deliverable 11: record-sha-full source_sha256 against <source_file> — planted-fail: honest source sha exit 0; record sha against the output file exit 3.
deliverable 12: asset plan at pinned sha + jq row binding incl. depends=source_plan_row — planted-fail: honest crop row exit 0, sticker absent exit 0; wrong depends token exit 1, depends removed exit 1.
deliverable 13: exact measured output dims from the record — planted-fail: honest output_w/h 1920x1080 exit 0; lie 3840x2160 exit 3.
deliverable 14: source instance type + lifecycle — planted-fail: IMG-GENERATE DONE exit 0; SUBMITTED exit 1.
deliverable 15: hq_note result/next three words — planted-fail: honest exit 0; one-word next exit 3.

standards: visual V2, V4 sticker, V8 image_min_px [1920,1080], V9 image_provenance_keys prompt,model,seed_or_id,plan_row,cite, V10 image_min_std; structure S1, S4 licence_allow, S5 found_provenance_keys — all exist in STANDARDS.draft.json.
deps: IMG-FIND, IMG-GENERATE, ASSET-PLAN, OPS-INFRA-REPAIR, ASSET-REGISTER, BEAT-VISUAL-ADD — all exist in ASSIGNMENT.md; producer_check exit 0, 0 orphan ready tokens; check_types exit 0, 99 files 0 defects.

## Four lenses
category: atomic asset builder, one operation on one image, 7 min bucket 10 kill 20 — fits.
video-agnostic: clean; frame, floors, keys and licences all from standards at mint.
compartment: scene with the stated D6 decision point against ASSET-REGISTER; acceptable.
information flow: assets->assets; the IMG-GENERATE -> IMG-EDIT provenance edge now closes (csv minus plan_row, source_plan_row bound in deliverable 6, step 2 states the rename), the plan-row edge holds, cutout/cleanup remain HELD on the alpha job, ab_role variant-scoped declared.

verdict: accept
