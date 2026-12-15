# CAPTURE-JOIN deep review r4 — Ravi, 2026-12-15
type: CAPTURE-JOIN v3 (Noema) · method: manifesto-1800 convergence round (r-821: re-check prior change lines + regression of all checks); claimed ravi manifesto (claim.py take CAPTURE-JOIN review ravi manifesto --git exit 0, lock CAPTURE-JOIN.review.v3); every deliverable check run verbatim with tokens substituted in ~/workspace/scratch/manifesto1800/ (two 6s units A/B, 640x360, ref stills at unit mid, minted offsets 3s/9s, minted live_sha abc123, voice_mode ravi-tts, unit_ids U1,U2).

## Prior change line closed
PRIOR r3-1: sibling live_sha/voice_mode/unit order were never bound. v3 adds unit_capture_records + unit_ids to instance_fill and deliverable 3 sibling_records: parallel comma lists (records/units/shas) each duplicate-free, equal length, looped in minted order with record-eq live_sha=<live_sha>;voice_mode=<voice_mode>;unit=<unit_ids[i]>;capture_sha256=<unit_capture_shas[i]> per position; step 1 and ready_when state the same binding, HELD on the exact sibling record. Re-planted: good records exit 0 (OK 4 values equal x2); r3 plant sibling B live_sha OTHER999 voice clone exit 1 (REFUSED live_sha 'OTHER999' != 'abc123'); clone voice only exit 1 (REFUSED voice_mode 'clone' != 'ravi-tts'); swapped records exit 1 (REFUSED unit 'U2' != 'U1'); duplicated record exit 1; length mismatch 1 record vs 2 units/shas exit 1; duplicated unit U1,U1 exit 1; empty records exit 1. The mixed-build, mixed-voice film that sealed in v2 now refuses at seal.

step 1: Claim one-open on scope.video, verify unit_capture_files sha256 vs minted shas in order, run sibling_records check verbatim, test -x join_tool or HELD held_on the exact input — runnable, now binds sibling records as well as files.
step 2: Join via join_tool interface in minted order, no maker-chosen re-encode settings, duration/dims/content/loudness plus one ssim per unit at its minted offset — runnable and order-proving for picture.
step 3: Run checks, seal, storage readback sha256sum equals record capture_sha256, record read back at remote head, note — runnable; readback guards the joined file at storage_location.

deliverable 1: capture duration+dims exact+content samples 8+loudness+streams+per-unit ssim (verbatim, --min 11 --max 13, 640x360 exact, --min-std 12, --lufs-min -30 --lufs-max -8 --tp-max 0, ssim refA --at 3 --min 0.6 && ssim refB --at 9 --min 0.6) — good A-then-B exit 0 (12.03s, 640x360, 8 frames, -27.8 LUFS, streams 1/1/0, ssim 0.937/0.999); planted-fail: wrong-order B-then-A exit 3 (ssim 0.462 < 0.6).
deliverable 2: record record-sha-full capture_sha256 + record-eq live_sha/voice_mode/unit_capture_shas/storage_location (verbatim, live_sha=abc123, voice_mode=ravi-tts, shas A,B in order) — good record exit 0; planted-fail: reversed unit_capture_shas B,A exit 3 (REFUSED unit_capture_shas).
deliverable 3: sibling_records parallel-list duplicate/length guards + per-position record-eq live_sha/voice_mode/unit/capture_sha256 (verbatim) — good U1,U2 records exit 0; planted-fail: sibling B OTHER999/clone exit 1, clone-only exit 1, swapped exit 1, duplicated record exit 1, length mismatch exit 1.
deliverable 4: hq_note note --instance CJ-TEST-1 --require result — good note exit 0; planted-fail: result empty exit 3 (REFUSED note key result empty).

standards: visual V8 image_min_px supplies frame_w/frame_h, V10 image_min_std content floor, V12 render_ref_min_ssim supplies ssim_min; audio A10 found_audio_lufs supplies lufs_min/lufs_max, A11 found_audio_tp_max supplies tp_max, A13 current_voice supplies voice_mode until the final-run swap; structure S1 video compartment, total_min_s/total_max_s sum of unit totals ± structure tolerance at mint. standards_groups [visual, audio, structure] injects all three whole; no missing standard.
deps: CAPTURE-UNIT produces every sibling capture and record (capture_sha256/live_sha/unit/voice_mode/storage_location); FINAL-CAPTURE produces the parent, live_sha and voice_mode decision; PUBLISH-PACK consumes the joined capture via FINAL-CAPTURE. All exist in ASSIGNMENT.md; producer_check 98 types, 0 orphan ready tokens; check_types 99 files, 0 defects. The CAPTURE-UNIT -> CAPTURE-JOIN edge now binds every producer record field at its minted position.

## Four lenses
category: atomic builder, 8 minutes bucket 10 kill 20, fits concatenation plus per-unit and per-sibling checks.
video-agnostic: clean; live_sha, voice_mode, unit order, records and shas are all minted tokens, no film values.
compartment: video is right for the joined film, MP4 at storage_location outside the jobs branch, only the record committed.
information flow: JSON->live picture edge proven per unit by ssim, audio/build edge now proven per sibling record; minted sha order binds which files, record loop binds same live_sha and voice_mode at each position.

verdict: accept
