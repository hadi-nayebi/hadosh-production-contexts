# CAPTURE-JOIN deep review r1 — Ravi, 2026-12-15
type: CAPTURE-JOIN v1
Noema-written per ASSIGNMENT.md row 98 (writer Noema, reviewer Ravi); claimed tldr1440 via claim.py --git exit 0; every deliverable check run with tokens substituted on good + planted inputs in ~/workspace/scratch/tldr1440/plants/ (cwd polish/ so plans/core/... resolves). First review; no prior change lines. Convergence rule r-821 applied: change lines are contract defects with planted exits only.

step 1: Claim instance_checks one-open on scope.video, verify each unit_capture_files sha256 equals minted unit_capture_shas in order, join_tool test -x or HELD; input binding at claim is exactly right and mismatch names the held unit.
step 2: Join via join_tool in minted order, no maker-chosen re-encode settings, duration total_min_s..total_max_s, dims exact, content, loudness, one boundary ssim vs mint-named ref_still; order is enforced on the inputs list, but nothing in the checks proves the output contains those units in that order (deliverable 1 plant).
step 3: Run checks, seal, storage readback test -f storage_location and sha256sum equals record capture_sha256, record read back at remote head, note; readback named here but storage_location is bound by no deliverable check (deliverable 2 plant).

deliverable 1: capture duration+dims exact+content samples 8+loudness+streams+ssim — planted-fail: wrong-order join plant (unit B smptebars 6s then unit A testsrc2 6s, minted order A then B) exits 0 on duration 12.02s in 11..13, content, and boundary ssim 0.941 at ssim_at_s=8 against A's ref still, because the single still sits inside A wherever A lands; a joined file with units swapped, duplicated or replaced passes as long as one frame matches.
deliverable 2: record record-sha-full capture_sha256 + record-eq live_sha/voice_mode=clone/unit_capture_shas — planted-fail: record-eq binds the shas as text in minted order, credited, but the wrong-order join's record can list the minted shas correctly while the MP4 holds B then A, and both checks exit 0; storage_location in the record is compared to nothing, /nowhere/else.mp4 plant exits 0 as in CAPTURE-UNIT r1.
deliverable 3: hq_note note --instance --require result — planted-fail: good note naming the instance with result exit 0, result: x exit 3, both run; note binds neither live_sha nor unit order (hardening, not a change line under r-821).

standards: visual V8 exact frame dims and image_min_std content floor, audio A4 loudness lufs/tp bounds, structure S1 video compartment with total duration the sum of unit totals; standards_groups [visual, audio, structure] injects them, but frame_w/frame_h/lufs_min/lufs_max/tp_max/ssim_min have no keys in STANDARDS.draft.json (only image_min_std, found_audio_lufs, render_ref_min_ssim), so mint must STOP or invent values.
deps: CAPTURE-UNIT produces every sibling DONE capture and record whose shas are minted here in unit order; FINAL-CAPTURE produces the parent, live_sha and boundary ref_still; PUBLISH-PACK consumes the joined capture_sha256.

## Four lenses
category: atomic builder, 8 minutes bucket 10 kill 20 fits concatenation plus checks.
video-agnostic: clean of video names and unit numbers; voice_mode=clone hard-coded in the check is a final-run decision baked into a reusable type instead of a minted token.
compartment: video is correct for the joined film, MP4 outside the jobs branch with only the record committed.
information flow: JSON->live is right and minted sha order is the correct edge, but the edge stops at the record text: output order and content are unverified, so a wrong-order film reaches PUBLISH-PACK as DONE.

verdict: change
change: prove output order and content per unit: ssim against a mint-named still inside each unit at its minted offset (or segment-match per unit capture), so the B-then-A wrong-order plant refuses; one boundary still is not an order check
change: bind storage_location in deliverable 2 (record-eq storage_location=<storage_location>) so a record pointing elsewhere refuses at seal, not only in step 3 prose
change: name the standards keys frame_w/frame_h/lufs_min/lufs_max/tp_max/ssim_min in the draft standards or map tokens to existing keys (render_ref_min_ssim, found_audio_lufs)
