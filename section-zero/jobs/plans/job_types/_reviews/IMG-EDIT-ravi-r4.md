# IMG-EDIT review r4 — Ravi, 2026-12-15
type: IMG-EDIT v4
Noema-written (writer Noema, reviewer Ravi); lock claimed by ravi stream rev-3; convergence round (r-821): r3 change lines re-checked + regression of every v4 deliverable check, planted inputs in ~/workspace/scratch/revpile/IMG-EDIT/ (setup.py + ../harness.py), run from ~/workspace/section-zero/polish with tokens substituted (crop of a 2400x1350 source to 1920x1080, S5 keys and S4 allow-list values from STANDARDS.draft.json, anchor 0.45..0.55, instance T1).

## Prior change lines vs v4
r3 no-op refuse + crop rectangle: PARTLY DONE — no-op refused (deliverable 8, planted output = source exit 1) and step 2 records the rectangle; but deliverable 9 bounds each of crop_x/y/w/h alone, never the rectangle: planted overflow.rec crop_x 2000 + crop_w 1920 on a 2400-wide source (ends at 3920, outside the frame) exit 0 via `asset_checks.py record-values overflow.rec --numeric crop_x:0:2400,crop_y:0:1350,crop_w:1:2400,crop_h:1:1350`. The r3 line asked for bounds inside the source frame, and this check exits 0 on a wrong input, so the remainder is a change.
r3 provenance vs source record: DONE — deliverable 10 compares every carried provenance line byte-for-byte to <source_provenance_file>; planted invented source_url exit 1, good exit 0.
r3 anchor measured or reviewer-sampled: DONE — review_method now states anchor preservation is REVIEWER-SAMPLED for crop mints until an anchor mode exists (contrasting background, shifted-anchor plant), and cutout/cleanup stay HELD on the OPS-INFRA-REPAIR alpha/anchor modes job; self-asserted numbers are no longer claimed as proof.

step 1: fresh-head claim via jobs.py, source sha verified — runnable.
step 2: one named operation, anchor within tol, edit_record carrying source provenance + operation + shas + anchor + crop rectangle, no-op refused — runnable.
step 3: run every check and planted refusals, seal, readback re-runs dims/content/still-ext + sha on fetched bytes, note — runnable.

deliverable 1: file dims --min — planted-fail: 1920x1080 exit 0, 1280x720 exit 3 (run).
deliverable 2: file content --min-std — planted-fail: good exit 0, flat grey exit 3 (run).
deliverable 3: file still-ext — planted-fail: real png exit 0, text record exit 3 (run).
deliverable 4: file provenance --require S5 --licences S4 — planted-fail: good exit 0, licence cc-by-nc exit 3 (run).
deliverable 5: file record-sha-full output_sha256 — planted-fail: good exit 0, zero sha exit 3 (run).
deliverable 6: file record-eq operation/source_sha256 — planted-fail: good exit 0, operation cutout vs minted crop exit 3 (run).
deliverable 7: file record-values anchor bounds — planted-fail: good exit 0, anchor_x 0.9 exit 3 (run).
deliverable 8: file output sha != source sha — planted-fail: real crop exit 0, output identical to source exit 1 (run).
deliverable 9: file crop rectangle in source — planted-fail: good exit 0, crop_x 3000 > 2400 exit 3, but rectangle overflow crop_x 2000 + crop_w 1920 > 2400 exit 0 (run) — defect.
deliverable 10: file provenance lines == source provenance — planted-fail: good exit 0, invented source_url exit 1 (run).
deliverable 11: hq_note test -s + note result/next 3 words — planted-fail: good exit 0, one-word next exit 3 (run).

standards: visual V2, V4 (sticker), V8 image_min_px, V9 image_provenance_keys, V10 image_min_std; structure S1, S4 licence_allow, S5 found_provenance_keys — all exist in STANDARDS.draft.json.
deps: IMG-FIND or IMG-GENERATE (source + provenance at pinned sha), ASSET-PLAN (operation, anchor), OPS-INFRA-REPAIR (alpha/anchor modes for cutout/cleanup), consumers ASSET-REGISTER and BEAT-VISUAL-ADD — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, one operation on one image, 7 min — fits.
video-agnostic: clean; frame, floors, keys and licences all from standards at mint.
compartment: scene with the stated D6 decision point against ASSET-REGISTER; acceptable.
information flow: assets->assets right; approved source + provenance -> one edit -> record bound to both shas and the source provenance -> register; only the crop rectangle can still describe a region outside the source.

verdict: change
change: bind the crop rectangle inside the source frame — add crop_x+crop_w <= <source_w> and crop_y+crop_h <= <source_h> to deliverable 9 (e.g. one awk/jq over the record), so planted overflow.rec (crop_x 2000, crop_w 1920, source_w 2400) refuses instead of exit 0 under `asset_checks.py record-values overflow.rec --numeric crop_x:0:2400,crop_y:0:1350,crop_w:1:2400,crop_h:1:1350`
