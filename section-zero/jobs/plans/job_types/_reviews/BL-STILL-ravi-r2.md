# BL-STILL deep review r2 — Ravi, 2026-12-15
type: BL-STILL v2 (Noema, version: 2 verified in file) · method: whole type + r1 + fix-pack read, both deliverable checks run on planted bad/good inputs in /tmp/sz1228r2, exit codes below

## r1/fix-pack vs v2
r1/fix-pack n-1751 vs v2: LANDED only side_chats roles, hq grep, v2 trailer. NOT landed: ready_when lit blend registered + animated blend when frame in motion + plan row panel/frame_w/frame_h/frame + standards image_min_px/image_min_std/render_ref_min_ssim (front matter ASSET-PLAN only, section 1 BL-LIGHT-CAMERA), resolve still_file/still_record/blend_file/lc_still/frame fills, asset_checks still-format/dims --exact/content/ssim deliverables, still record provenance + record-sha, step 2 copy/--disable-autoexec/frame/motion-blur-off/never-save, ASSET-REGISTER handoff, still-verdict non-maker score, subgroup blender, standards [visual, structure], Context/tag cleanup. Unlike the other three, asset_checks.py exists, so this one is not tool-held.
Shared shell verdict: v2 is a shell bump, not the fix-pack. The one real gain, hq grep refusing whitespace, is credited; everything that would make the output checkable is still missing, so instances minted on v2 would seal on any-provenance records.

step 1: claim fresh-head first-commit-wins claimed_by/at commit before work, unchanged; still no command or checker named deciding the winner when two claims land, so the race is prose.
step 2: render still register as image asset metadata in 2 minutes specifies no source blend, frame, exact size, motion-blur or never-save rule, so any image of any size from any scene satisfies the step as written.
step 3: seal final commit remote readback one-line inbox note, unchanged; readback has no command comparing remote sha to the record, and the next instance (register/review) is not named.

deliverable 1: record jq provenance length>0 — planted-fail: {"provenance":["x"]} with a 0-byte, flat-black or 64x64 still (or no still at all) exit 0 (run), string provenance exit 0, empty exit 1, good exit 0, YAML still record exit 5; output promises dimensions and content pass yet no image file is opened by any deliverable.
deliverable 2: hq_note grep non-space character — planted-fail: whitespace-only note exit 1 and empty note exit 1 (run), good note exit 0, but one-character note "x" passes exit 0 and nothing requires the note or record in target_files, so section 4 exact-target_files can pass omitting both.

standards: visual V8 minimum image size and V10 content/legibility are in the injected [visual] group but bound to no fill or check (image_min_std, render_ref_min_ssim never named); structure S1 compartment identity of the still is not injectable without the structure group.
deps: ASSET-PLAN named, but real producers are BL-LIGHT-CAMERA lit blend registered @sha, BL-ANIMATE when the frame is inside motion, and the ASSET-PLAN row naming panel and frame size; downstream ASSET-REGISTER handoff is missing from step 3.

## Four lenses
category: asset builder right but subgroup readiness mislabels a render job (n-1751: blender), and 2-minute step 2 hides render time that must be measured, not assumed.
video-agnostic: Hadi ARC/walkthrough and transcript in section 2 are video-specific; frame size as a plan-row fill is right but absent, so size would be invented per job.
compartment: scene fits a still of one scene, but scope.asset/scene fills are absent and anchor/scale metadata in section 4 has no field or check to live in.
information flow: PDF->assets label right, actual flow plan -> any-provenance record; lit blend, frame and camera never flow in, still sha never flows to register.

verdict: change
change: land n-1751 BL-STILL whole: ready_when lit blend registered @sha (BL-LIGHT-CAMERA) + animated blend when frame in motion (BL-ANIMATE) + plan row panel/frame_w/frame_h/frame + named visual standards; resolve still_file/still_record/blend_file/lc_still/frame fills
change: deliverable 1 = asset_checks still-format + dims --exact + content --min-std + ssim vs lc_still (0-byte/flat/64x64 exit 3) plus still-record provenance --require blend_sha,frame,camera,engine,samples,frame_w,frame_h,approval + record-sha; tool exists, no HELD excuse
change: step 2 copy of registered blend --disable-autoexec, set frame, motion blur off, exact size, never save blend; step 3 ASSET-REGISTER; subgroup blender, standards [visual, structure], drop ARC/transcript/tags, still-verdict non-maker score <8 rejects, note+record in target_files
