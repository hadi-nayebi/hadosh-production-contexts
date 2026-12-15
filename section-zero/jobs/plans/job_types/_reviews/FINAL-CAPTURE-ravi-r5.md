# FINAL-CAPTURE review r5 — Ravi, 2026-12-15
type: FINAL-CAPTURE v5
Convergence round (r-821): re-check the r4 change lines + regression of every v5 deliverable. Lock claimed by ravi stream rev-1; planted MP4s (ffmpeg testsrc 320x240 6 s + sine; black, mandelbrot-unrelated, 640x480, no-audio, 12 s), ref stills, key: value records and notes in ~/workspace/scratch/revpile/FINAL-CAPTURE/, placeholders substituted with jobs.py substitute() via ~/workspace/scratch/revpile/w1/h.py, run from ~/workspace/section-zero/polish. Fill: total 5..7 s, frame 320x240, image_min_std 5, lufs -40..-5, tp 0, ssim_at_s 3, ssim_min 0.8, live_sha aaaa…, hadi ref msg-123.

## Prior change lines vs v5
r4 change 1 CAPTURE-UNIT/CAPTURE-JOIN written as catalog types, producer_check orphans zero: PARTLY — both files exist in job_types/delivery/ and the type is kind composite with children, but neither is registered in ASSIGNMENT.md, so `python3 job_types/producer_check.py` still exits 1 with "ORPHAN FINAL-CAPTURE ready_when names CAPTURE-JOIN/CAPTURE-UNIT: no such type" (run this round, also absent from ASSIGNMENT.md at fresh git FETCH_HEAD). ready_when names producers that do not exist in the catalog: still a change. (Registration is an ASSIGNMENT.md row, catalog owner's edit; the alternative named in r4 — capture inside this type without children — also closes it.)
r4 change 2 capture tied to live build: PARTLY — v5 adds `asset_checks.py ssim <capture_file> <ref_still> --at <ssim_at_s> --min <ssim_min>`; with a live-derived still the unrelated mandelbrot MP4 refuses exit 3 (ssim 0.391). But ref_still has no named source: it is in instance_fill only, no ready_when/inputs producer, no derivation at live_sha in any step. Planted: ref_still cut from the unrelated MP4 itself, capture = that MP4 → deliverable 1 exit 0 (ssim 0.972). The tie to the live build rests on an input with no producer edge: still a change.
r4 change 3 live_url_or_ref in fill, storage readback, kind composite: DONE — live_url_or_ref in instance_fill and the capture_tool interface, step 3 names `test -f <storage_location> && sha256sum <storage_location>` vs record capture_sha256, kind composite with children.

step 1: Claim via `instance_checks.py one-open <instance_id> --key scope.video` (mode exists, ran exit 1 on a non-existent instance as expected), mint one CAPTURE-UNIT per unit + one CAPTURE-JOIN with parent_instance — runnable once the children are catalog types.
step 2: Children capture via the minted capture_tool (test -x at claim, HELD if absent), join in unit order, MP4 at storage_location, record committed — runnable as a composite; capture_tool itself is a held input, stated honestly.
step 3: Run checks + `instance_checks.py close <instance_id> --expect-types CAPTURE-UNIT,CAPTURE-JOIN` (no children exit 1, ran), storage readback sha, record readback at remote head, note — runnable.

deliverable 1: capture duration/dims --exact/content/loudness/streams/ssim — planted-fail: good MP4 exit 0 (all six OK); black frames exit 3 (std 0.0); unrelated content vs live-derived still exit 3 (ssim 0.391); 640x480 exit 3 (not exact); no audio exit 3 (loudness unreadable); 12 s exit 3 (> max 7); unrelated MP4 vs a still cut from itself exit 0 (defect, see change 2).
deliverable 2: record record-sha-full + record-eq live_sha/voice_mode/hadi_ref — planted-fail: good record exit 0; voice_mode tts exit 3; other live_sha exit 3; JSON-shaped record exit 3 (not key: value); record sha of a different MP4 exit 3.
deliverable 3: hq_note asset_checks note --require result — planted-fail: note with instance + result exit 0; note without result exit 3 REFUSED.

standards: visual (frame_w/frame_h, image_min_std; V-group ids V1–V16), audio (lufs/tp; A-group A1–A16), structure (total tolerance; S1–S5) — groups exist in plans/context/STANDARDS.draft.json; step 4 STOPs on a missing key.
deps: UNIT-FINAL100, LIVE-PROMOTE, RUNTIME-TRIM exist in ASSIGNMENT.md; the CAPTURE children are not registered there (change 1); the clone-voice swap is a declared catalog gap; ref_still has no producer (change 2).

## Four lenses
category: composite builder, delivery, own 10 min bucket 10 kill 20, children own buckets — fits once the children are catalog rows.
video-agnostic: clean — no video names or numbers; durations, frame size and loudness come from standards at mint.
compartment: video is right; one final capture per video, units as children.
information flow: JSON->live; record bound to live_sha and Hadi's ref, MP4 bound by sha — but the visual tie to the live build depends on ref_still, whose origin is not on the board.

verdict: change
change: register CAPTURE-UNIT and CAPTURE-JOIN as catalog rows in ASSIGNMENT.md (or capture inside this type without children) so `python3 plans/job_types/producer_check.py` (run from polish/; here `cd plans && python3 job_types/producer_check.py`) stops reporting "ORPHAN FINAL-CAPTURE ready_when names CAPTURE-JOIN/CAPTURE-UNIT" and exits 0 for this type
change: name the producer/derivation of ref_still at live_sha in ready_when/inputs (e.g. a still rendered from the live player at live_sha at ssim_at_s by a named step or type, or the approved still from the UNIT-FINAL100 record) so the planted case `asset_checks.py ssim ~/workspace/scratch/revpile/FINAL-CAPTURE/unrelated.mp4 ~/workspace/scratch/revpile/FINAL-CAPTURE/ref-unrel.png --at 3 --min 0.8` (exit 0, still cut from the capture itself) cannot be minted
