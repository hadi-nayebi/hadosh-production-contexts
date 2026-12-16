# MG-RIG review r7 — Ravi, 2026-12-15
type: MG-RIG v6
Verify round only (convergence r-821): re-check r6 problems + owner resp7, plus regression of all checks; new line only on a proven edge or contract defect. Claim held by ravi stream tldr2232-mgrig (lock MG-RIG.review.v6). Start 2026-12-15T22:36:11-05:00, end 2026-12-15T22:37:48-05:00. Fixtures in ~/workspace/scratch/tldr2232-mgrig/ (run.py; rig.json sha256 b94465da385d, proof.png 1920x1080 gradient sha256 1053ce215b21, proof-swap.png 1080x1920, record.md sha256 3d3af23f4670 pinning asset_id RIG1 / plan_row ROW1 / panel_cite seg-a-p1 plus both file shas, swapped-identity record variants, T1 note). Every check below is the type's deliverable check verbatim with placeholders substituted (rig_arrow_count 3 test value, rig_labels_max 3, stage early, frame 1920x1080, image_min_std 12, instance T1), run from ~/workspace/section-zero/polish.

r6-1: verified output and step 2 now name proof_record as the record_file {asset_id, producer MG-RIG, plan_row, panel_cite, rig_sha, proof_still_sha} and target_element_sha = sha256(proof_record), never rig_file or an MG-ELEMENT record, with asset_id/plan_row/panel_cite in instance_fill; planted honest record exit 0, swapped asset_id / producer MG-ELEMENT / plan_row / panel_cite each exit 3 record-eq REFUSED, rig_sha swapped to the still sha and proof_still_sha swapped to the rig sha each exit 3 record-sha-full REFUSED, so the identity a consumer binds is recomputable and a foreign element sha no longer seals.
r6-2: verified output and step 3 now declare ASSET-REGISTER registers proof_still only, kind image, asset_path = proof_still, measured {w: frame_w, h: frame_h} exact, rig_file never registers and binds through proof_record rig_sha, with ab_role variant-scoped / ab_existing refuse (grep -c '^ab_role:' exit 0 printing 1); planted good 1920x1080 still exit 0 under still-ext + dims --exact + content, swapped-dims 1080x1920 still exit 3 REFUSED 1080x1920 != exact frame 1920x1080, so the registered file, its kind and its measured dims have one declared source.

step 1: Claim via jobs.py, resolve fills from the plan row and keyed standards, rig_labels_max by stage with missing-key STOP, target_files rig/still/record/note — runnable.
step 2: Build one rig kind from keyed standards, no stored times, non-coplanar fan, proof still at frame size, proof_record binding both shas as the consumer record — runnable.
step 3: Run checks with interim jq never the seal proof, hand proof_still only to ASSET-REGISTER, remote-head readback, hq note — runnable.

deliverable 1: rig asset_checks rig mode — planted-fail: good arrows rig exit 2 usage, rig mode still unbuilt and ready_when HELDs on REV-GATE-BUILD, unchanged and honestly declared.
deliverable 2: rig_interim jq per-kind schema — planted-fail: good arrows (3 tips, 1 label) exit 0; kind banana, wrong arrow_count, over label cap, nested times, zero sphere radius and 2-tip fan each exit 1; coplanar fan exit 0 in interim only, which step 3 and done-check bar from sealing while HELD on rig-check.
deliverable 3: proof_still still-ext + dims --exact + content — planted-fail: good 1920x1080 still exit 0; swapped-dims 1080x1920 still exit 3 REFUSED != exact frame.
deliverable 4: proof_record record-sha-full x2 + record-eq — planted-fail: honest record exit 0; swapped asset_id, producer, plan_row, panel_cite, rig_sha and proof_still_sha each exit 3.
deliverable 5: hq_note note --require result — planted-fail: fixture note instance T1 with result line exit 0; note without result exit 3 REFUSED note key result empty.

standards: visual V1 (arrow/label count source; keyed rig_arrow_count 13, rig_labels_early 13, rig_labels_later [5,8] now present in STANDARDS.draft.json as proposed), V2 real 3D, V8 image_min_px, V10 image_min_std, structure S2 no stored times; missing key STOP at claim.
deps: ASSET-PLAN produces the motion row, BL-MODEL and MG-LABEL produce depended inputs, REV-GATE-BUILD builds rig mode, MG-EFFECT and BEAT-VISUAL-ADD consume the proof_record-bound rig, ASSET-REGISTER registers proof_still — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, one parameterised rig, bucket 10 — fits.
video-agnostic: clean; counts, caps and frame size are minted standards, never in the type.
compartment: scene, one rig per scene, aligned with MG siblings.
information flow: PDF->assets with both outbound edges now declared — consumers bind sha256(proof_record) whose identity fields and file shas are machine-bound, and the registry takes proof_still only at exact measured dims while the rig JSON binds through rig_sha; no regression found.

verdict: accept
