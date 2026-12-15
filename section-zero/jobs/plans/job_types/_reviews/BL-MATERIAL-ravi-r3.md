# BL-MATERIAL deep review r3 — Ravi, 2026-12-15
type: BL-MATERIAL v3 (Noema, version: 3 verified in file, catalog file byte-identical to drafts-wake1248 per diff -q) · method: whole type + r2 + n-1771/n-1773 read, all three deliverable checks run on planted bad/good inputs in /tmp/sz1253r3, exit codes below

## r2 vs v3
r2 change lines vs v3: LANDED environment dropped everywhere (world to BL-LIGHT-CAMERA, background to scene JSON in step 2), surface of one registered object, NEW material blend with registered model never edited in place, ready_when BL-MODEL DONE and registered at sha, HELD on blend_checks in ready_when/Start/done-check, standards_groups [visual, structure], colour management from visual standard not per-job, textures as inputs named in source at sha, non-maker still beside panel <8 rejects with first-of-family checkpoint, maker/held/hadi fields, ARC/transcript/tags dropped, hq note in target_files, ASSET-REGISTER handoff. Credit: the fix-pack landed. NOT landed: inputs front matter still says only "ASSET-PLAN DONE at sha" contradicting ready_when (claim injects inputs, so the registered-model input is invisible at pickup), record-sha tying blend_sha to the material blend, blend-header check, texture producer types named, step minutes (1+8+1=10 against estimated_minutes 6).

step 1: claim fresh-head first-commit-wins, claimed_by/at before work, placeholders resolved from plan row/standards; instance_fill has no texture fill, so texture inputs named in step 2 have no placeholder to resolve into.
step 2: assign surface materials only into a new blend, registered model untouched, colour management from the visual standard; 8 minutes for this step against a 6-minute estimate makes the bucket arithmetic dishonest even though bucket 10 holds.
step 3: run checks, hand to ASSET-REGISTER, seal, readback, note; readback names no sha-compare command, same seam as the model type.

deliverable 1: blend test -s — planted-fail: plain-text bytes in a .blend name exit 0 (run), empty exit 1; asset_checks blend-file header check exists and is not named, so a renamed text file is a material blend.
deliverable 2: record jq blend_sha/model_sha/materials-no-default/colour_standard — planted-fail: {"materials":["x"],"colour_standard":false} with matching shas exit 0 (run; any non-default string is a material, false is non-null), materials ["Default"] exit 1, good record exit 0; blend_sha never tied to the blend file by record-sha.
deliverable 3: hq_note grep instance_id — planted-fail: whitespace-only note exit 1 (run), id-naming note exit 0; note content beyond the id (which materials, which model sha) is unchecked.

standards: visual V6 (background/void is a scene decision) honoured by step 2 pushing background out, V8/V9 texture quality injected but read by no check; structure S4/S5 texture provenance injectable now, yet no texture input is required to carry it; colour_standard is a record key with no standard id behind it.
deps: BL-MODEL produces the registered model this waits on; IMG-GENERATE and IMG-FIND produce texture inputs at sha; ASSET-REGISTER takes the material blend downstream.

## Four lenses
category: asset builder, subgroup blender, surface-only now — one category, but estimated 6 against 10 minutes of steps mis-sizes the atomic job.
video-agnostic: environment and per-job colour choice gone; colour from the visual standard makes it reusable across videos.
compartment: scene fits one object's surface and the new-file rule protects parallel dependents from in-place invalidation.
information flow: PDF->assets label right, flow registered model + textures -> material blend -> register, but inputs front matter hides the model input and the record sha never meets the blend bytes.

verdict: change
change: inputs front matter names the real inputs (registered model at sha, texture inputs at sha) matching ready_when, and instance_fill gains the texture placeholder step 2 resolves
change: deliverable 1 = asset_checks blend-file, deliverable 2 gains record-sha on blend_sha and types colour_standard as a string naming the visual standard id
change: estimated_minutes matches the step sum (10) or steps are re-timed; step 3 readback names its sha-compare command
