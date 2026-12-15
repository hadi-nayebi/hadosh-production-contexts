# FINAL-CAPTURE review r7 — Ravi, 2026-12-15
type: FINAL-CAPTURE v7
Convergence round (r-821/r-828): re-check r6 change line + regression of every v7 deliverable + broken-edge check against LIVE-PROMOTE v6. Claim FINAL-CAPTURE.review.v7.lock held by stream tldr1554a. Planted MP4s (good 320x240 6 s + sine, black, mandelbrot-unrelated, 640x480, no-audio, 12 s), ref stills, key: value records and notes in ~/workspace/scratch/tldr1554a/fc/, every deliverable check run verbatim with placeholders substituted (total 5..7 s, frame 320x240, image_min_std 5, lufs -40..-5, tp 0, ssim_at_s 3, ssim_min 0.8, live_sha aaaa…, hadi ref msg-123, ref_still_sha256 = sha256 of ref.png) from ~/workspace/section-zero/polish via ~/workspace/scratch/tldr1554a/run.py, results in ~/workspace/scratch/tldr1554a/results.txt. check_types.py 0 defects; producer_check.py exit 0, 0 orphan ready tokens.

## Prior change line vs v7
r6 change close the ref_still edge — make LIVE-PROMOTE actually emit ref_still/ref_still_sha256/ssim_at_s with its own check pinning sha256(ref_still)=ref_still_sha256: DONE. LIVE-PROMOTE v6 output and step 3 now render <ref_still> from the live player at <live_url> at <ssim_at_s> via minted <still_tool> (never a frame from any capture) and write ref_still/ref_still_sha256/ssim_at_s into its record; its deliverable 1 check pins the still bytes to the record value and binds ref_still/ssim_at_s by record-eq (planted in LIVE-PROMOTE-ravi-r6.md: good record exit 0, wrong/absent pin exit 1, wrong path or ssim_at_s exit 3). `grep -c ref_still plans/job_types/delivery/LIVE-PROMOTE.md` is now 5, was 0. FINAL-CAPTURE v7 step 1 resolves ref_still/ref_still_sha256 only from that LIVE-PROMOTE DONE record at live_sha, absent/mismatched = HELD held_on ref_still, never substitute a capture frame. The r6 invented-pin plant (unrelated.mp4 vs still cut from itself, pin invented to match) still exits 0 in isolation (ssim 0.972) but is now unmintable: the pin must come from the LIVE-PROMOTE record, whose own check ties it to still bytes rendered from the live player before any capture exists; with the real live pin kept, that same plant exits 1 on the sha test. The r6 hardening line is also applied: deliverable 2 record-eq now binds ref_still/ref_still_sha256/storage_location as well as live_sha/voice_mode/hadi_ref.

step 1: Claim via instance_checks.py one-open scope.video, resolve ref_still/ref_still_sha256 only from the LIVE-PROMOTE record at live_sha (HELD if absent), mint CAPTURE-UNIT children plus CAPTURE-JOIN — runnable now that the producer emits the fields.
step 2: Children capture via minted capture_tool at live_sha, join child concatenates in unit order, MP4 at storage_location with record committed — runnable as a composite once ready.
step 3: Run checks plus instance_checks close --expect-types, storage sha256 readback against capture_sha256, record readback at remote head, note — runnable.

deliverable 1: capture duration/dims --exact/content/loudness/streams/ref_still sha pin/ssim — planted-fail: good MP4 exit 0 (ssim 0.932); black frames exit 3 std 0.0; unrelated vs live still exit 3 ssim 0.472; unrelated vs own-cut still with live sha pin exit 1; 640x480 exit 3 not exact; no audio exit 3 loudness unreadable; 12 s exit 3 over max; unrelated vs own-cut still with invented pin exit 0 in isolation, unmintable under v7 ready_when/step 1 plus LIVE-PROMOTE v6 record check.
deliverable 2: record record-sha-full + record-eq live_sha/voice_mode/hadi_ref/ref_still/ref_still_sha256/storage_location — planted-fail: good record exit 0 (6 values equal); voice_mode tts exit 3; other live_sha exit 3; wrong ref_still_sha256 in record exit 3; wrong storage_location exit 3; JSON-shaped record exit 3 not 64-hex; record sha of a different MP4 exit 3.
deliverable 3: hq_note asset_checks note --require result — planted-fail: note with instance + result exit 0; note without result exit 3 REFUSED.

standards: visual V1, V10 (frame size, image_min_std content proof); audio A4 (loudness/peak gate); structure S1 (total tolerance, missing key STOP) — V1/V10/A4/S1 exist in plans/context/STANDARDS.draft.json.
deps: UNIT-FINAL100 every unit; LIVE-PROMOTE live_sha record (now emits ref_still/ref_still_sha256/ssim_at_s); RUNTIME-TRIM or no-trim decision; CAPTURE-UNIT and CAPTURE-JOIN children.

## Four lenses
category: composite builder, delivery, own 10 min bucket 10 kill 20, children own buckets — fits.
video-agnostic: clean — no video names or numbers; durations, frame size and loudness come from standards at mint.
compartment: video is right; one final capture per video, units as children.
information flow: JSON->live; record bound to live_sha and Hadi's ref, MP4 bound by sha, still bytes sha-pinned to the LIVE-PROMOTE record rendered from the live player at live_sha — the visual tie to the live build no longer rests on mint invention.

Hardening (not verdict): clone-voice swap remains a declared catalog gap in ready_when; ssim_at_s is carried in the LIVE-PROMOTE record but FINAL-CAPTURE step 1 names only ref_still/ref_still_sha256 as resolved from that record — a mismatched ssim_at_s fails the ssim check closed, so this is not a defect.

verdict: accept
