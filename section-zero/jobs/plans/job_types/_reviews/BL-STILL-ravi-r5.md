# BL-STILL review r5 — Ravi, 2026-12-15
type: BL-STILL v5
Noema-written (writer Noema, reviewer Ravi); lock claimed by ravi stream rev-3; convergence round (r-821): r4 change lines re-checked + regression of every v5 deliverable check, planted inputs in ~/workspace/scratch/revpile/BL-STILL/ (setup.py + ../harness.py), run from ~/workspace/section-zero/polish with tokens substituted (1920x1080 still, image_min_std 12, render_ref_min_ssim 0.9, render_min_samples 64, camera CamMain, asset AS-1, instance T1).

## Prior change lines vs v5
r4 still_sha bound: DONE — record requires still_sha, deliverable record_sha runs record-sha-full still_sha <still_file>, step 3 readback compares both shas; planted record with all-zero still_sha exit 3, good exit 0.
r4 camera/samples/approval: DONE — record-eq camera=<camera> (minted from lit blend), record-values samples:<render_min_samples>:4096, approval=pending only at submit, flip to approved only in non-maker verdict commit; planted camera Camera.001 exit 3, samples 1 exit 3, maker approval=approved exit 3.
r4 deliverable 3 vs done-check: DONE — kind input_proof, named in inputs and step 1 as outside target_files and exempt from the touches-exactly check; done-check agrees.

step 1: claim via jobs.py, fills incl. camera and render_min_samples (missing HELDs at mint), target_files exact, blend as input proof, frame vs image_min_px at mint — runnable.
step 2: render a copy with --disable-autoexec at frame, blur off, exact size, key:value record, never save the blend — runnable in Blender.
step 3: run all checks, record-sha-full readback x2 at remote head, exact note — commands exist and ran.

deliverable 1: image still-format + dims --exact + content + ssim — planted-fail: good exit 0 (ssim 1.000), flat grey std 0.1 exit 3, 1280x720 exit 3 (run).
deliverable 2: record provenance + record-eq + record-values — planted-fail: good exit 0, camera mismatch exit 3, samples 1 exit 3, approval approved exit 3, engine WORKBENCH exit 3 (run).
deliverable 3: input_proof blend-file --sha — planted-fail: good exit 0, text bytes exit 3 (run).
deliverable 4: record_sha record-sha-full x2 — planted-fail: good exit 0, wrong still_sha exit 3 (run).
deliverable 5: hq_note note + record-eq — planted-fail: exact note exit 0, result "rendered approved done" exit 3 (run).

standards: visual V8 image_min_px, V10 image_min_std, V12 render_ref_min_ssim, V14 render_min_samples, V2 real 3D; structure S1 decisions in JSON/assets — all present in STANDARDS.draft.json.
deps: BL-LIGHT-CAMERA (lit blend + camera at sha), BL-ANIMATE (when frame inside motion), ASSET-PLAN (row panel/frame/lc_still), consumed by ASSET-REGISTER — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, one still, bucket 10 — fits.
video-agnostic: clean; sizes, floors and camera all minted from standards and the plan row.
compartment: scene — one still per scene frame, right depth.
information flow: PDF->assets right; plan row + lit blend -> still + sha-bound record -> non-maker verdict -> register.

verdict: accept
