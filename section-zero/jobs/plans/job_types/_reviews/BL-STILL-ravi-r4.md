# BL-STILL deep review r4 — Ravi, 2026-12-15
type: BL-STILL v4 (Noema, version: 4 verified in file) · method: whole type + r3 read; every deliverable check run verbatim with tokens substituted on planted images/records in ~/workspace/scratch/w6/ (exit codes below)

## r3 change lines vs v4
DONE: deliverable 1 is real subcommands (still-format + dims --exact at frame_w/frame_h + content --min-std image_min_std + ssim vs lc_still at render_ref_min_ssim), false "asset_checks image exists" line deleted, Start states no held checker; record gains camera/engine/samples/approval with engine/approval pattern-checked and samples range-checked, blend-file at minted blend_sha plus record-sha-full tie the record to the lit blend; inputs front matter names lit blend, BL-ANIMATE-when-in-motion, plan row and lc_still matching ready_when; estimated 10 / bucket 10 / kill 20 match the step sum; image_min_px verified at mint in step 1. Credit: every r3 change line landed. Remaining holes below.

step 1: jobs.py claim race decider, claimed_by/at before work, all fills incl. lc_still/standards resolved, record_file non-.json stated, frame size vs image_min_px at mint — sound; target_files excludes <blend_file> although deliverable 3's path is <blend_file>, so the commit-touches-exactly-target_files done-check and the deliverable list disagree about an input file.
step 2: copy with --disable-autoexec, set frame, motion blur off, exact size, key:value record, never save blend — correct discipline; camera/samples/approval are whatever the maker writes.
step 3: all checks named, ASSET-REGISTER handoff, seal, readback compares record blend_sha to the input blend — it never compares the still bytes, and the record carries no still_sha, so the delivered image itself is the one artifact readback cannot verify.

deliverable 1: image still-format + dims --exact + content --min-std + ssim --at 0 --min — gradient still at exact 64x48 exit 0 end to end, black frame exit 3 (std 0), 32x48 exit 3 (exact dims), ssim vs black reference exit 3, random-noise still exit 3 (incompressible) (all run); planted-fail: none in format/dims/content/ssim themselves — strongest proof in this family; weakness is downstream, no still_sha binds these bytes to the record.
deliverable 2: record provenance + record-eq asset_id/frame/frame_w/frame_h + record-values samples/engine/approval — good exit 0, engine FAKE exit 3 (run); planted-fail: camera InventedCam, samples 1, approval approved (self-approved) exit 0 (run) — camera is free text never compared to the lit blend, samples floor 1 contradicts any quality standard, and approval approved is maker-asserted where the non-maker score lives in a separate verdict file no check reads.
deliverable 3: blend blend-file <blend_file> --sha <blend_sha> — good exit 0, wrong sha exit 3 in the same plant family (run); planted-fail: none in the check, but its path is an input outside target_files (step 1), so a commit checker reading deliverable paths as targets would refuse or demand the blend in the commit.
deliverable 4: record_sha record-sha-full record blend_sha blend — matching exit 0, all-zero sha exit 3 (run); planted-fail: none found, full-sha recompute; it ties the record to the input blend, not to the still.
deliverable 5: hq_note note --instance --require result,next --words result:3 + record-eq next=ASSET-REGISTER — good note exit 0, whitespace-only exit 3, next: WRONG exit 3 (all run); planted-fail: result text itself is unchecked beyond 3 words, so any three words seal as the outcome.

standards: visual V8 image_min_px consumed at mint, image_min_std/render_ref_min_ssim consumed by content/ssim checks — standards finally proof, not context; structure S1 identity via asset_id exact-checked in the record.
deps: BL-LIGHT-CAMERA produces the lit blend and lc_still reference at sha, BL-ANIMATE produces motion when the frame is inside it, ASSET-PLAN produces panel/frame_w/frame_h/frame, ASSET-REGISTER takes the still downstream.

## Four lenses
category: asset builder, subgroup blender, one still at a named frame — atomic, sizing now honest at bucket 10.
video-agnostic: frame size, reference still and thresholds all minted inputs; no video material, reusable.
compartment: scene fits one still; asset_id in the record gives the compartment a checkable identity.
information flow: PDF->assets label right, lit blend + frame -> verified still + record -> register; the still's own sha never flows, so register cannot prove the bytes it registers are the bytes that passed.

verdict: change
change: record gains still_sha (full sha256 of <still_file>) tied by record-sha-full, and step 3 readback compares it, so the delivered image is bound like every blend in this family
change: camera exact-checked against a minted camera fill from the lit blend, samples floor from the visual standard instead of 1, and approval approved only with the non-maker verdict bound (score key checked), never maker-asserted
change: deliverable 3 marked as input proof outside target_files (or blend_file added to an inputs list the commit checker exempts) so done-check and deliverables agree
