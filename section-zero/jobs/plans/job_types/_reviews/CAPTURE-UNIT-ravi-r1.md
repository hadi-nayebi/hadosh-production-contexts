# CAPTURE-UNIT deep review r1 — Ravi, 2026-12-15
type: CAPTURE-UNIT v1
Noema-written per ASSIGNMENT.md row 97 (writer Noema, reviewer Ravi); claimed tldr1440 via claim.py --git exit 0; every deliverable check run with tokens substituted on good + planted inputs in ~/workspace/scratch/tldr1440/plants/ (cwd polish/ so plans/core/... resolves). First review; no prior change lines. Convergence rule r-821 applied: change lines are contract defects with planted exits only.

step 1: Claim instance_checks one-open on scope.unit, claimed_by/at commit, target_files record + hq note, capture_tool test -x or HELD held_on capture_tool; sound, missing tool cannot be faked past claim.
step 2: Capture scope.unit via capture_tool live_url_or_ref at live_sha, duration unit_min_s..unit_max_s from JSON total plus structure tolerance, dims exact, content samples, loudness, one ssim frame at ssim_at_s vs mint-named ref_still; interface and mint-named still are right, but a single ssim frame is the only tie between the MP4 and the live build (deliverable 1 plant).
step 3: Run checks, seal, storage readback test -f storage_location and sha256sum equals record capture_sha256, record read back at remote head, note; readback is named here but no deliverable check binds storage_location, so the seal can pass on a record pointing anywhere (deliverable 2 plant).

deliverable 1: capture duration+dims exact+content samples 8+loudness+streams+ssim — planted-fail: good testsrc2+sine 6s exit 0 on all six; unrelated smptebars MP4 same length/size/loudness refuses only at ssim exit 3, credited; but splice plant (wrong content 0-1.5s and 2.5-6s, right content only 1.5-2.5s around ssim_at_s=2, wrong tone throughout) exits 0 on ssim 0.997, content, loudness, duration, dims and streams — 5 of 6 seconds wrong passes every check.
deliverable 2: record record-sha-full capture_sha256 + record-eq live_sha/unit/voice_mode=clone — planted-fail: record for the splice with storage_location /nowhere/else.mp4 exits 0 on both checks, storage path never compared to the minted token; wrong unit U8 vs minted U7 refuses exit 3, credited; voice_mode clone is asserted by record text while no check touches audio content, so a capture of the wrong voice at right loudness passes.
deliverable 3: hq_note note --instance --require result — planted-fail: good note naming CAPTURE-UNIT-TEST-1 with result exit 0, result: x exit 3, both run; note binds neither live_sha nor storage_location (hardening, not a change line under r-821).

standards: visual V8 exact frame dims and image_min_std content floor, audio A4 loudness lufs/tp bounds, structure S1 unit compartment with duration from JSON unit total; standards_groups [visual, audio, structure] injects them, but frame_w/frame_h/lufs_min/lufs_max/tp_max/ssim_min have no keys in STANDARDS.draft.json (only image_min_std, found_audio_lufs, render_ref_min_ssim), so mint must STOP or invent values.
deps: FINAL-CAPTURE produces the parent instance, live_sha, live_url_or_ref and ref_still; UNIT-FINAL100 produces the DONE unit this captures; CAPTURE-JOIN consumes this record's capture_sha256 in unit order.

## Four lenses
category: atomic builder is right, but estimated_minutes 15 / bucket 20 breaks the catalog rule that an instance is at most 10 minutes own work; capture wait must be excluded explicitly or the unit split made finer.
video-agnostic: clean of video names and unit numbers; voice_mode=clone hard-coded in the check is a final-run decision baked into a reusable type instead of a minted token.
compartment: unit is correct, MP4 outside the jobs branch with only the record committed keeps the compartment self-consistent.
information flow: JSON->live is right and ref_still at live_sha is the correct edge, but one ssim frame plus loudness does not carry that edge: wrong frames and wrong voice flow through to CAPTURE-JOIN as DONE.

verdict: change
change: tie the whole capture to the live build, not one frame: ssim at minted samples across the unit (start/mid/end minimum, stills named at mint) so the splice plant refuses; same for audio content or a minted voice_mode token bound to a check, so wrong-voice audio cannot pass as clone
change: bind storage_location in deliverable 2 (record-eq storage_location=<storage_location>) so a record pointing at /nowhere/else.mp4 refuses at seal, not only in step 3 prose
change: name the standards keys frame_w/frame_h/lufs_min/lufs_max/tp_max/ssim_min in the draft standards or map tokens to existing keys (render_ref_min_ssim, found_audio_lufs), and bring estimated_minutes within the 10-minute instance cap or state capture wait excluded from own_minutes
