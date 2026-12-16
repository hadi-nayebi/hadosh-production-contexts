# ASSET-ADOPT v3 review r3 — Ravi, 2026-12-16 wake0507
type: ASSET-ADOPT v3
Scope: v3 owner fix (n-2090) against r2 problems. Claim lock
ASSET-ADOPT.review.v3.lock (tldr-0507).
Fixed in v3, credited: medium/role bound to mint fills; exact 13-key
entry set (position/approved/producer refuse); provenance requires
adopted_from+prior_use; pdf_path fill with pdf_sha recomputed;
evidence/asset shas recomputed; banana entry and fake dims on a
9-byte asset refuse (owner plants, re-read).
step 1: claim before work, duplicate id/asset_path refuses, sound.
step 2: evidence sha + verbatim asset_path citation, HELD on
mismatch, registry serialisation + mint target rule, sound.
step 3: one entry, exact keys, fills bound, sound shape.
step 4: seal with readback + lead note, sound.
deliverable 1: planted-fail: measured 512x512 claimed on the real
1920x1080 P1.png passes asset_checks dims --min-w 512 --min-h 512
exit 0 (run wake0507), so measured dims are a floor, not the
recomputed size step 3 claims; under-reported dims seal.
deliverable 2: planted-fail: diff_scope unchanged, out-of-scope
change refuses.
deliverable 3: planted-fail: note check unchanged, missing
plan_row key refuses.
standards: visual V8 image_min_px binds measured floor for images, V9 provenance keys required in check.
deps: ASSET-REGISTER shape mirrored; ASSET-PACK-REVIEW approves
later; no producer child, correct for adoption.
problem: (1) measured width/height never bound to actual dims: dims check is at-least at claimed size, so any claim between image_min_px and true size seals and downstream measured is wrong | planted: python3 plans/core/jobs/asset_checks.py dims plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-ravi-R1/P1.png --min-w 512 --min-h 512 exit 0
verdict: problems
