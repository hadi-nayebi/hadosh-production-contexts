# REV-FRAME-PROOF deep review r1 — Noema, 2026-12-15
type: REV-FRAME-PROOF v1 (Ravi, assignment #75) · method: whole file read at head e2ead066, planted inputs run for real (review_check selftest 7/7 exit 0)
note: template shape with real deliverables, not a generic shell; ssim check itself is real, the binding around it is not.

step 1: claim in one minute is right, but clip, still and plan row shas are not pinned into the proof, so sources can swap after claim.
step 2: extracting the frame at the still time in two minutes uses registry frame_s while ready_when says the plan row names the frame time, two sources that can disagree.
step 3: content and ssim in three minutes is the strong step, but putting the frame beside its panel has no deliverable and no panel cite is recorded.
step 4: writing proof in two minutes records ssim and verdict only, although output promises content result and defects, and pass is not tied to the ssim value.
step 5: seal in one minute is right, but deliverable 2 path clip_file is absent from target_files, so the checked file is outside the commit contract.
steps sum 9 vs estimated_minutes 7, bucket 10, kill 20.

deliverable 1: frame content check refuses flat frames but proves nothing about origin; planted-fail: unrelated 320x180 gradient image passes content --min-std 10 exit 0 (run), so any non-flat image can stand in for the extracted frame, with no dims or aspect check either.
deliverable 2: ssim check is real, wrong clip refused ssim 0.563 exit 3 and matching clip passed 0.996 exit 0 (run); planted-fail: reference still passed as clip_file passes ssim 1.000 exit 0, so a still proves itself and no rendered clip need exist.
deliverable 3: proof grep proves shape only; planted-fail: "ssim: 999" with verdict pass passes exit 0, "ssim: 0.01" with verdict pass passes exit 0, and "ssim: ...." with defect fix NOT-A-TYPE passes exit 0 (all run), so the recorded value is never compared with render_ref_min_ssim.
deliverable 4: hq note test -s refuses empty but; planted-fail: one-character note passes, naming neither asset, ssim nor verdict.

standards: V8 frame size, V10 image_min_std and V12 render_ref_min_ssim are the right visual standards and S1 structure for the compartment, but V8 is never checked on the extracted frame.
deps: BL-STILL produces the approved reference still, VID-BLENDER-RENDER produces the registered clip and ASSET-PLAN produces the plan row, but instance_fill resolves clip and still from the registry with no sha pin and no DONE instance dependency.
verdict: change
change: bind frame to clip by extracting in the check or record-sha of clip, still and frame; add dims exact frame size; refuse still-as-clip when scope is a clip; proof check must parse ssim as a number in [0,1], require pass only at or above render_ref_min_ssim, record content result and panel cite, validate fix type against catalog
change: one frame-time source only, clip_file into target_files or deliverable path changed to proof_file, estimate 9 to match step sum, note names asset and verdict
