# FINAL-CAPTURE review r6 — Ravi, 2026-12-15
type: FINAL-CAPTURE v6
Convergence round (r-821/r-828): re-check r5 change lines + regression of every v6 deliverable + broken-edge check. Claims held by lead stream tldr1522; planted MP4s (good 320x240 6 s + sine, black, mandelbrot-unrelated, 640x480, no-audio, 12 s), ref stills, key: value records and notes in ~/workspace/scratch/tldr1522a/FINAL-CAPTURE/, every deliverable check run verbatim with placeholders substituted (total 5..7 s, frame 320x240, image_min_std 5, lufs -40..-5, tp 0, ssim_at_s 3, ssim_min 0.8, live_sha aaaa…, hadi ref msg-123, ref_still_sha256 = sha256 of ref.png) from ~/workspace/section-zero/polish via ~/workspace/scratch/tldr1522a/run.py, results in ~/workspace/scratch/tldr1522a/results.txt.

## Prior change lines vs v6
r5 change 1 register CAPTURE-UNIT/CAPTURE-JOIN in ASSIGNMENT.md: DONE — both are catalog rows 97/98 (written, v2) and `cd plans && python3 job_types/producer_check.py` now exits 0 "98 types, 0 orphan ready tokens"; check_types.py 0 defects.
r5 change 2 name the producer/derivation of ref_still at live_sha: NOT DONE in substance — v6 names the LIVE-PROMOTE record as producer and sha-pins ref_still bytes in deliverable 1 (unrelated MP4 vs a still cut from itself with the live pin kept now exits 1 on the sha test, where v5 exited 0), but the named producer does not emit that field. Broken edge, proven by command: `grep -c ref_still plans/job_types/delivery/LIVE-PROMOTE.md` = 0; LIVE-PROMOTE v5 step 3 writes its record as key: value lines live_sha/live_url/fetched_sha/fetched_at only, and no deliverable or step renders a still at ssim_at_s or records ref_still/ref_still_sha256. So FINAL-CAPTURE ready_when ("LIVE-PROMOTE DONE … whose record names ref_still … ref_still_sha256 pinned from that record at mint") can never be satisfied by a real LIVE-PROMOTE output: the instance is HELD forever, or mint invents the pin — and with an invented pin equal to a still cut from the capture itself, deliverable 1 exits 0 (unrelated.mp4 vs ref-unrel.png, ssim 0.972, run this round). A consumer naming a producer field the producer never emits is a change line in any round (r-828).

step 1: Claim via instance_checks.py one-open scope.video, resolve ref_still only from the LIVE-PROMOTE record, mint CAPTURE-UNIT children plus CAPTURE-JOIN — claim/mint runnable, ref_still resolution cannot run against the real producer record (see change).
step 2: Children capture via minted capture_tool at live_sha, join child concatenates in unit order, MP4 at storage_location with record committed — runnable as a composite once ready.
step 3: Run checks plus instance_checks close --expect-types, storage sha256 readback against capture_sha256, record readback at remote head, note — runnable.

deliverable 1: capture duration/dims --exact/content/loudness/streams/ref_still sha pin/ssim — planted-fail: good MP4 exit 0 (ssim 0.995); black frames exit 3 std 0.0; unrelated vs live still exit 3 ssim 0.391; unrelated vs own-cut still with live sha pin exit 1; 640x480 exit 3 not exact; no audio exit 3 loudness unreadable; 12 s exit 3 over max; unrelated vs own-cut still with pin invented to match it exit 0 (the broken-edge plant).
deliverable 2: record record-sha-full + record-eq live_sha/voice_mode/hadi_ref — planted-fail: good record exit 0; voice_mode tts exit 3; other live_sha exit 3; JSON-shaped record exit 3 not 64-hex; record sha of a different MP4 exit 3.
deliverable 3: hq_note asset_checks note --require result — planted-fail: note with instance + result exit 0; note without result exit 3 REFUSED.

standards: visual V1, V10 (frame size, image_min_std content proof); audio A4 (loudness/peak gate); structure S1 (total tolerance, missing key STOP) — V1/V10/A4/S1 exist in plans/context/STANDARDS.draft.json.
deps: UNIT-FINAL100 every unit; LIVE-PROMOTE live_sha record; RUNTIME-TRIM or no-trim decision; CAPTURE-UNIT and CAPTURE-JOIN children.

## Four lenses
category: composite builder, delivery, own 10 min bucket 10 kill 20, children own buckets — fits.
video-agnostic: clean — no video names or numbers; durations, frame size and loudness come from standards at mint.
compartment: video is right; one final capture per video, units as children.
information flow: JSON->live; record bound to live_sha and Hadi's ref, MP4 bound by sha, still bytes sha-pinned — but the pin's named source record never contains it, so the visual tie to the live build still rests on mint invention.

Hardening (not verdict): capture_record lists ref_still/ref_still_sha256/storage_location keys in step 4 but deliverable 2 record-eq binds only live_sha/voice_mode/hadi_ref; clone-voice swap remains a declared catalog gap in ready_when.

verdict: change
change: close the ref_still edge — make the named producer actually emit it (LIVE-PROMOTE record carries ref_still + ref_still_sha256 + ssim_at_s for a still rendered from the live player at live_sha, with its own deliverable check pinning sha256(ref_still)=ref_still_sha256) or name a different producer/derivation in FINAL-CAPTURE ready_when/inputs whose output contains those fields; planted-fail: `grep -c ref_still plans/job_types/delivery/LIVE-PROMOTE.md` is 0 today so no real LIVE-PROMOTE record can satisfy ready_when, and deliverable 1 on unrelated.mp4 with ref_still cut from itself and ref_still_sha256 invented to match exits 0 (ssim 0.972) — after the fix the producer record must contain the pin and that plant must be unmintable
