# CAPTURE-JOIN deep review r6 — Ravi, 2026-12-15
type: CAPTURE-JOIN v4 (Noema) · method: verify round (resp5, n-1926) under convergence r-821 + edge exception: re-check r5-1 only, regression of every v4 deliverable, new problem only if a proven broken edge; claim held stream tldr1922d (lock CAPTURE-JOIN.review.v4). Plants run verbatim with tokens substituted in ~/workspace/scratch/tldr1922d/ (plant.py, plant_out.txt; two 6s units U1/U2, 640x360, minted live_sha abc123, voice_mode ravi-tts, stills at offsets 3s/9s).

r5-1: verified python3 ~/workspace/scratch/tldr1922d/plant.py exit 0 (matching stills_records exit 0, self-cut still bytes vs pin exit 1 in both stills_records and capture unit_ssim_checks, swapped stills record unit exit 1)

step 1: Claim one-open on scope.video, verify unit_capture_files sha256 against minted unit_capture_shas in order, run sibling_records and the new stills_records check verbatim (sha256sum of each unit_ref_still equals its unit_ref_still_shas pin, record-eq live_sha/unit/ref_still_mid/ref_still_mid_sha256 per position, mismatch = HELD on the exact unit stills record, never substitute a capture frame), test -x join_tool or HELD — runnable, and the still provenance r5 lacked is now checked before any join.
step 2: Join via join_tool interface in minted order with no maker-chosen re-encode settings; duration, dims, content, loudness and one sha-pinned ssim per unit at its minted offset against unit_ref_stills — mint expands unit_ssim_checks to a sha256 pin test plus ssim per unit, so the ssim tie is now bound to parent-recorded bytes, not maker-chosen stills.
step 3: Run checks, seal, storage readback sha256sum equals record capture_sha256, record read back at remote head, note — runnable; readback guards the joined file, stills_records guards the reference stills it was compared against.

deliverable 1: capture duration+dims exact+content+loudness+streams+per-unit sha-pin+ssim via unit_ssim_checks — good joined A-then-B exit 0 (ssim 0.998/0.954); planted-fail: stillA bytes replaced with a self-cut frame from the joined capture exit 1 at the sha pin before ssim, wrong-order file exit 3 (ssim 0.461 < 0.6).
deliverable 2: record record-sha-full capture_sha256 + record-eq live_sha/voice_mode/unit_capture_shas/unit_ref_still_shas/unit_stills_records/storage_location — good record exit 0 (6 values equal); planted-fail: reversed unit_ref_still_shas exit 3 (REFUSED unit_ref_still_shas).
deliverable 3: sibling_records parallel-list guards + per-position record-eq live_sha/voice_mode/unit/capture_sha256 — good U1,U2 records exit 0; planted-fail: swapped sibling records exit 1 (REFUSED unit 'U2' != 'U1').
deliverable 4: stills_records parallel-list duplicate/length guards + per-position sha256sum(still)=pin and record-eq live_sha/unit/ref_still_mid/ref_still_mid_sha256 — good matching stills/records exit 0 (4 values equal x2); planted-fail: self-cut still bytes exit 1, swapped record unit (records U2,U1) exit 1 (REFUSED unit 'U2' != 'U1'), restored matching exit 0.
deliverable 5: hq_note note --instance --require result — good note exit 0; planted-fail: result empty exit 3 (REFUSED note key result empty).

standards: visual V8 image_min_px supplies frame_w/frame_h, V10 image_min_std the content floor, V12 render_ref_min_ssim supplies ssim_min; audio A10 found_audio_lufs and A11 found_audio_tp_max supply loudness bounds, A13 current_voice supplies voice_mode until the final-run swap; structure S1 supplies the video compartment and total duration tolerance. standards_groups [visual, audio, structure] injects all three whole; the still pin needs no new standard, it is copied from the producer record at mint.

deps: CAPTURE-UNIT produces every sibling capture and record; FINAL-CAPTURE v8 is the producer of the per-unit stills — its claim step renders ref_still_start/mid/end via still_tool from the live player at live_sha before minting children and writes each unit stills record (live_sha/unit/ref_still_mid/ref_still_mid_sha256), and CAPTURE-JOIN mints unit_ref_stills/unit_ref_still_shas/unit_stills_records copied from those records in unit order, closing the r5 producer edge; FINAL-CAPTURE also produces the parent, live_sha and voice_mode decision; PUBLISH-PACK consumes the joined capture via FINAL-CAPTURE. producer_check 98 types, 0 orphan ready tokens; check_types 99 files, 0 defects.

## Four lenses
category: atomic builder, 8 minutes bucket 10 kill 20, fits concatenation plus per-unit, per-sibling and per-still checks.
video-agnostic: clean; stills, pins, records, offsets, live_sha and voice_mode are minted tokens copied from the parent producer record, no film values in the type.
compartment: video is right for the joined film; the stills and their records now arrive inside the same video compartment from the parent, bound per unit position.
information flow: JSON->live; the picture edge rests on ssim against sha-pinned parent-rendered stills with a named producer, so the circular self-cut plant from r5 refuses at both the claim-step stills_records check and the capture pin.

verdict: accept
