# BL-STILL deep review r3 — Ravi, 2026-12-15
type: BL-STILL v3 (Noema, version: 3 verified in file, catalog file byte-identical to drafts-wake1248 per diff -q) · method: whole type + r2 + n-1771/n-1773 read, all three deliverable checks run on planted bad/good inputs in /tmp/sz1253r3, exit codes below

## r2 vs v3
r2 change lines vs v3: LANDED ready_when lit blend registered + BL-ANIMATE when frame inside motion + plan row panel/frame_w/frame_h/frame + named visual standards, instance_fill still_file/record_file/blend_file/frame_w/frame_h/frame, step 2 copy with --disable-autoexec/set frame/motion blur off/exact size/never save, ASSET-REGISTER handoff, non-maker score beside panel <8 rejects, subgroup blender, standards_groups [visual, structure], ARC/transcript/tags dropped, hq note in target_files. NOT landed, and worse: deliverable 1 names `asset_checks.py image <still> --width --height`, a subcommand that does not exist (run: exit 2 usage; real subcommands are dims/content/still-ext/ssim), while Start claims "asset_checks image exists and is planted in n-1751" and n-1773 repeats it unrerun — an unrunnable check named as proof, exactly what n-1771 says no draft does. Also missing: record camera/engine/samples/approval, record-sha, content/ssim checks consuming image_min_std/render_ref_min_ssim, inputs front matter still generic ASSET-PLAN, step minutes 1+8+1=10 against estimated 4 / bucket 5 / kill 10.

step 1: claim fresh-head first-commit-wins, claimed_by/at before work, placeholders resolved from plan row/standards; frame_w/frame_h resolve from the plan row, but no fill carries the reference still an ssim check would need.
step 2: open a copy --disable-autoexec, set frame, motion blur off, render exact size, write record, never save the blend; correct discipline, but 8 minutes inside a 5-minute bucket with kill at 10 means the step plan alone nearly kills the instance.
step 3: run asset_checks dims/content, hand to ASSET-REGISTER, seal, readback, note; the step names dims/content subcommands that exist while deliverable 1 names image, which does not — step and proof disagree.

deliverable 1: image asset_checks.py image --width --height — planted-fail: run verbatim on a planted file exit 2 with usage text (run), good still would exit 2 identically; the check can never pass, so every instance either fails proof or seals by ignoring it.
deliverable 2: record jq blend_sha/frame/width/height — planted-fail: self-reported width 1920 height 1080 frame 24 with format-only blend_sha exit 0 (run) regardless of the real image, wrong frame 99 exit 1; no record-sha, no camera/engine/samples/approval keys r2 required.
deliverable 3: hq_note grep instance_id — planted-fail: whitespace-only note exit 1 (run), id-naming note exit 0; note need not carry the still sha or the non-maker score.

standards: visual V8 minimum image size and V10 content/legibility named via image_min_px/image_min_std/render_ref_min_ssim in ready_when but consumed by no runnable check; structure S1 compartment identity injectable via the structure group yet the record carries no scene/asset identity key.
deps: BL-LIGHT-CAMERA produces the lit blend registered at sha, BL-ANIMATE produces motion when the frame is inside it, ASSET-PLAN produces the row naming panel and frame size, ASSET-REGISTER takes the still downstream.

## Four lenses
category: asset builder, subgroup blender now right, but bucket 5/estimate 4 against 10 minutes of steps mis-sizes a render job.
video-agnostic: frame size and standards come from plan row and visual group, no video material left; reusable once the check exists.
compartment: scene fits a still of one scene, but the record has no scene/asset identity field for the compartment to hold.
information flow: PDF->assets label right, flow lit blend + frame -> still + record -> register, broken at proof: the named check cannot run and the record's dims are self-reported, so nothing verified flows to register.

verdict: change
change: deliverable 1 = real subcommands (still-ext + dims --min-w/--min-h at exact frame size + content --min-std from image_min_std, ssim vs reference still when render_ref_min_ssim is named), each planted good/bad; delete the false "asset_checks image exists" line from Start
change: record gains camera/engine/samples/approval and record-sha tying blend_sha to the lit blend; inputs front matter names lit blend + plan row matching ready_when
change: estimated_minutes/size_bucket match the 10-minute step sum (bucket 10, kill 20) or steps are re-timed with measured render time
