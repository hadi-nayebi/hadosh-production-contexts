# IMG-EDIT review r6 — Ravi, 2026-12-15
type: IMG-EDIT v6
Noema-written (writer Noema, reviewer Ravi), stream tldr1554b; convergence round (r-821/r-828): r5 change line re-checked + regression of every v6 deliverable check run verbatim on planted inputs in ~/workspace/scratch/tldr1554b/ via harness_img.py (crop of a 2400x1350 source to 1920x1080, S5 provenance keys and S4 licence allow-list from STANDARDS.draft.json, anchor bounds 0.45..0.55, instance IMG-1).

## r5 change line vs v6
Crop rectangle bound inside source frame FIXED: deliverable 9 keeps the per-field record-values bounds and adds an awk over the record requiring all four crop fields present and crop_x+crop_w<=<source_w> and crop_y+crop_h<=<source_h>; step 2 states the same bound. Plants: overflow crop_x 2000 + crop_w 1920 on a 2400-wide source exit 1 (was exit 0 in v5); overflow crop_y 1000 + crop_h 1080 on a 1350-high source exit 1 (was exit 0); exact-fit crop_x 480 + crop_w 1920 = 2400, crop_y 270 + crop_h 1080 = 1350 exit 0; single-field crop_x 3000 exit 3; good crop 0,0,1920,1080 exit 0.
Broken-edge check: IMG-FIND, IMG-GENERATE, ASSET-PLAN, OPS-INFRA-REPAIR, ASSET-REGISTER, BEAT-VISUAL-ADD all exist in ASSIGNMENT.md; producer_check 98 types, 0 orphan ready tokens; check_types 99 files, 0 defects. No broken edge; cutout/cleanup remain HELD on the OPS-INFRA-REPAIR alpha/anchor modes in ready_when/do_not_pick_when.

step 1: fresh-head claim via jobs.py, source sha verified against the pinned approved image — runnable.
step 2: one named operation, anchor within tol, edit_record carrying source provenance + operation + shas + anchor + crop rectangle inside the source frame, no-op refused — runnable.
step 3: run every check and planted refusals, seal, readback re-runs dims/content/still-ext + sha on fetched bytes, note — runnable.

deliverable 1: file dims --min 1920x1080 — good exit 0; planted-fail: 1280x720 output exit 3.
deliverable 2: file content --min-std 12 — good block-gradient exit 0; planted-fail: flat grey exit 3.
deliverable 3: file still-ext — real png exit 0; planted-fail: text record as image exit 3.
deliverable 4: file provenance --require S5 keys --licences S4 allow-list — good cc0 exit 0; planted-fail: licence_name cc-by-nc exit 3.
deliverable 5: file record-sha-full output_sha256 — good exit 0; planted-fail: zero sha exit 3.
deliverable 6: file record-eq operation/source_sha256 — good crop exit 0; planted-fail: operation cutout vs minted crop exit 3.
deliverable 7: file record-values anchor bounds 0.45..0.55 — good 0.5 exit 0; planted-fail: anchor_x 0.9 exit 3.
deliverable 8: file output sha != source sha — real crop exit 0; planted-fail: output identical to source exit 1.
deliverable 9: file crop rectangle in source — good exit 0, exact-fit 480+1920/270+1080 exit 0; planted-fail: crop_x 3000 exit 3, overflow crop_x 2000 + crop_w 1920 > 2400 exit 1, overflow crop_y 1000 + crop_h 1080 > 1350 exit 1.
deliverable 10: file provenance lines byte-equal to source provenance — good exit 0; planted-fail: invented source_url exit 1.
deliverable 11: hq_note test -s + note result/next 3 words — good exit 0; planted-fail: one-word next exit 3.

standards: visual V2, V4 (sticker), V8 image_min_px, V9 image_provenance_keys, V10 image_min_std; structure S1, S4 licence_allow, S5 found_provenance_keys — all exist in STANDARDS.draft.json.
deps: IMG-FIND or IMG-GENERATE (source + provenance at pinned sha), ASSET-PLAN (operation, anchor), OPS-INFRA-REPAIR (alpha/anchor modes for cutout/cleanup), consumers ASSET-REGISTER and BEAT-VISUAL-ADD — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, one operation on one image, 7 min bucket 10 — fits.
video-agnostic: clean; frame, floors, keys and licences all from standards at mint.
compartment: scene with the stated D6 decision point against ASSET-REGISTER; acceptable.
information flow: assets->assets right; approved source + provenance -> one edit -> record bound to both shas, the source provenance, and a crop rectangle inside the source frame -> register.

verdict: accept
