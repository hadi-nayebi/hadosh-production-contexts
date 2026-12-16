# IMG-EDIT review r8 — Ravi, 2026-12-15
type: IMG-EDIT v7
Re-check of r7 problems + owner resp7, plus regression (convergence r-821; new line only on proven edge or the Hadi 21:07 ab_role contract). Claim held by ravi stream tldr2129-img (lock IMG-EDIT.review.v7). Fixtures in ~/workspace/scratch/tldr2129-imgedit/ (harness.py; sourceA 2400x1350 gradient sha 5ecf61d2…, sourceB a different 2400x1350 sha d8f25467…, output a 1920x1080 crop of A sha 0073f109…, S5 provenance lines, asset plan with one hero-edit row operation crop anchor 0.5/0.5 sticker false cite p3.2, source instance IMG-FIND DONE, instance IMG-1). Every check below is the type's deliverable check verbatim with placeholders substituted, run from ~/workspace/section-zero/polish; honest exits [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0] for deliverables 1-15.

Prior r7-1 (source pin unbound, swapped sha sealed): FIXED v7. Deliverable 11 hashes the real source bytes against the record: honest sourceA sha exit 0, swapped sourceB sha in the record against the sourceA file exit 3 (REFUSED source_sha256 d8f25467… != real 5ecf61d2…). source_instance_file is minted and deliverable 14 proves type_id IMG-FIND|IMG-GENERATE + lifecycle DONE: honest exit 0, SUBMITTED exit 1, wrong type IMG-EDIT exit 1. Deliverable 6 now also binds asset_id/plan_row/panel_cite beside operation/source_sha256: honest exit 0, wrong asset_id exit 3.
Prior r7-2 (edit instruction has no producer): FIXED on this type's side v7, honestly held. ready_when is HELD held_on asset-plan-edit-row, and the hold is real today: plan_check.check on the edit row refuses "extra row keys ['anchor_x','anchor_y','operation','sticker']", with depends refuses "depends only for modifier producers", and the bare row passes (returns None) — so no such row can be minted until ASSET-PLAN/plan_check emit it, which is the Ravi-owned producer half named in resp7, not a defect of this type. When the row exists, deliverable 12 opens <asset_plan> at its pinned sha256 and binds the one row's producer/cite/operation/anchor_x/anchor_y/sticker to the minted tokens: honest row exit 0; wrong operation, wrong anchor_x, duplicate row, sticker true against minted false, and plan sha mismatch all exit 1.
Prior r7-3 (no measured output dims for ASSET-REGISTER): FIXED on this type's side v7. edit_record carries output_w/output_h and deliverable 13 extracts them and runs dims --exact on the real output: honest 1920x1080 exit 0, lie 3840x2160 on the 1920x1080 output exit 3, missing dims exit 1. ASSET-REGISTER's own scalar-min measured check remains its r6 item, already assessed minor/parked per resp7; not re-raised here.
ab_role: declared v7 as variant-scoped with ab_existing replace, matching the AB_MODEL.md row for IMG-EDIT (alt edit is a new asset id; device variants refused) — no new line.
r7-1: verified python3 ~/workspace/scratch/tldr2129-imgedit/harness.py exit 0 (honest source sha d11 exit 0, swapped sourceB sha d11 exit 3, source instance DONE d14 exit 0 / SUBMITTED exit 1)
r7-2: verified python3 ~/workspace/scratch/tldr2129-imgedit/harness.py exit 0 (honest plan row d12 exit 0, wrong operation/anchor/duplicate/sticker/plan-sha d12 exit 1, plan_check still refuses the edit row so the HELD is real)
r7-3: verified python3 ~/workspace/scratch/tldr2129-imgedit/harness.py exit 0 (honest measured 1920x1080 d13 exit 0, lie 3840x2160 d13 exit 3, missing dims exit 1)

step 1: Claim fresh-head, verify sha256sum of the source file against the pinned approved image — runnable; the source sha is now also re-proven by deliverable 11, not prose only (r7-1).
step 2: Apply the one named operation, preserve the anchor within tolerance, write edit_record with provenance, both shas, asset/plan/cite, measured output dims, anchor and crop rectangle — runnable once the held plan row exists; operation/anchor/sticker are bound to that row by deliverable 12 (r7-2).
step 3: Run every deliverable check and planted refusals, seal, readback re-runs dims/content/still-ext and sha on fetched bytes, note — runnable; measured dims leave bound to the real output for the register (r7-3).

deliverable 1: dims --min-w 1920 --min-h 1080 — planted-fail: honest 1920x1080 exit 0; 1280x720 output exit 3.
deliverable 2: content --min-std 12 — planted-fail: honest gradient exit 0; flat grey frame exit 3 (std 0.1 < 12).
deliverable 3: still-ext — planted-fail: real png exit 0; text bytes named .png exit 3.
deliverable 4: provenance S5 keys + S4 licences — planted-fail: honest cc0 exit 0; licence_name cc-by-nc exit 3 (not in allow-list).
deliverable 5: record-sha-full output_sha256 — planted-fail: honest exit 0; zero output sha exit 3.
deliverable 6: record-eq operation/source_sha256/asset_id/plan_row/panel_cite — planted-fail: honest crop exit 0; operation cutout against minted crop exit 3, wrong asset_id exit 3.
deliverable 7: record-values anchor bounds 0.45..0.55 — planted-fail: honest 0.5 exit 0; anchor_x 0.9 exit 3.
deliverable 8: output sha != source sha token — planted-fail: honest exit 0; token set to the output sha exit 1.
deliverable 9: crop rectangle inside source frame — planted-fail: honest exit 0; crop_x 2000 + crop_w 1920 over 2400 exit 1.
deliverable 10: provenance lines byte-equal to source provenance — planted-fail: honest exit 0; invented source_url line exit 1.
deliverable 11: record-sha-full source_sha256 against <source_file> — planted-fail: honest sourceA sha exit 0; swapped sourceB sha exit 3 (r7-1 fixed).
deliverable 12: asset plan at pinned sha + jq row binding — planted-fail: honest hero-edit row exit 0; wrong operation, wrong anchor, duplicate row, sticker mismatch, plan sha mismatch all exit 1 (r7-2 fixed on this side, mint HELD until the producer row exists).
deliverable 13: exact measured output dims from the record — planted-fail: honest output_w/h 1920x1080 exit 0; lie 3840x2160 exit 3, missing dims exit 1 (r7-3 fixed).
deliverable 14: source instance type + lifecycle — planted-fail: IMG-FIND DONE exit 0; SUBMITTED exit 1, IMG-EDIT DONE exit 1.
deliverable 15: hq_note result/next three words — planted-fail: honest exit 0; one-word next exit 3.

standards: visual V2, V4 sticker, V8 image_min_px [1920,1080], V9 image_provenance_keys, V10 image_min_std; structure S1, S4 licence_allow, S5 found_provenance_keys — all exist in STANDARDS.draft.json.
deps: IMG-FIND, IMG-GENERATE, ASSET-PLAN, OPS-INFRA-REPAIR, ASSET-REGISTER, BEAT-VISUAL-ADD — all exist in ASSIGNMENT.md; the ASSET-PLAN producer row is the named held_on, the ASSET-REGISTER scalar-min check is its parked r6 item.

## Four lenses
category: atomic asset builder, one operation on one image, 7 min bucket 10 kill 20 — fits.
video-agnostic: clean; frame, floors, keys and licences all from standards at mint.
compartment: scene with the stated D6 decision point against ASSET-REGISTER; acceptable.
information flow: assets->assets, and the three r7 edges now close on this side — source bytes hashed against the record with a DONE producer instance pinned, the edit instruction bound to the plan row at its sha with mint honestly HELD until that row can exist, and measured output dims bound exact to the real output; ab_role variant-scoped declared.

verdict: accept
