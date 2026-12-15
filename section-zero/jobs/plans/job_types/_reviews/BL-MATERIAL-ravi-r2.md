# BL-MATERIAL deep review r2 — Ravi, 2026-12-15
type: BL-MATERIAL v2 (Noema, version: 2 verified in file) · method: whole type + r1 + fix-pack read, both deliverable checks run on planted bad/good inputs in /tmp/sz1228r2, exit codes below

## r1/fix-pack vs v2
r1/fix-pack n-1751 vs v2: LANDED only side_chats roles, hq grep, v2 trailer. NOT landed: drop "environment" (title still "Material+environment", step 2 "material environment"), surface-of-one-registered-object narrowing, NEW -mat.blend + material.yaml never editing registered model, blend_checks material --refuse-default + provenance --require blend_sha,model_sha,materials,colour_standard + record-sha, colour-management standard, textures as IMG-GENERATE/IMG-FIND inputs @sha, ready_when "BL-MODEL DONE and registered @sha" (front matter still ASSET-PLAN, section 1 contradicts it saying BL-MODEL), plan_check model-row guard, still-beside-panel review, standards [visual, structure], maker/held/hadi fields, Context/tag cleanup. blend_checks.py absent, HELD gate unstated.
Shared shell verdict: v2 is a shell bump, not the fix-pack. The one real gain, hq grep refusing whitespace, is credited; everything that would make the output checkable is still missing, so instances minted on v2 would seal on any-provenance records.

step 1: claim fresh-head first-commit-wins claimed_by/at commit before work, unchanged; still no command or checker named deciding the winner when two claims land, so the race is prose.
step 2: material environment colour space declared in 4 minutes still claims environment (world lighting is BL-LIGHT-CAMERA, background is scene JSON) and makes colour space a per-job declaration instead of a standard the file is compared against.
step 3: seal final commit remote readback one-line inbox note, unchanged; readback has no command comparing remote sha to the record, and the next instance (register/review) is not named.

deliverable 1: record jq provenance length>0 — planted-fail: {"provenance":["x"]} with no material, default grey, wrong colour management and no blend at all exit 0 (run), string provenance exit 0, empty exit 1, good exit 0, YAML material record exit 5; neither no-material nor default-only planted cases from n-1751 can even be expressed, the blend is never opened.
deliverable 2: hq_note grep non-space character — planted-fail: whitespace-only note exit 1 and empty note exit 1 (run), good note exit 0, but one-character note "x" passes exit 0 and nothing requires the note or record in target_files, so section 4 exact-target_files can pass omitting both.

standards: visual V6 (background/void is a scene decision, not this type) and V8/V9 texture quality are injected via [visual] but read by nothing; structure S4/S5 texture provenance is not injectable (no structure group) and the colour-management standard n-1751 requires does not exist as an id yet.
deps: ASSET-PLAN is the only named producer, but the real input is BL-MODEL DONE and registered for this asset plus IMG-GENERATE or IMG-FIND texture inputs at sha; downstream ASSET-REGISTER is never named, so a material can be built on an unregistered, later-invalidated model.

## Four lenses
category: asset builder right, subgroup readiness wrong, and material+environment is two categories (surface vs lighting/background) in one 6-minute job.
video-agnostic: Hadi ARC/walkthrough and transcript in section 2 are this video's material in a reusable type; colour choice per job also breaks reuse across videos.
compartment: scene fits one object's surface, but with no asset_id/object_name fill and no new-file rule, editing the registered model in place invalidates BL-ANIMATE dependents across compartments.
information flow: PDF->assets label right, actual flow ASSET-PLAN -> any-provenance record; registered model and textures never flow in, material never flows to register.

verdict: change
change: land n-1751 BL-MATERIAL whole: drop environment everywhere, surface of one registered object, NEW <asset_id>-mat.blend + material.yaml, registered model never edited in place
change: deliverable 1 = blend_checks material --refuse-default (no-material and default-grey exit 3) + provenance --require blend_sha,model_sha,materials,colour_standard + record-sha; HELD until blend_checks.py exists
change: ready_when BL-MODEL DONE and registered @sha, textures only as IMG-GENERATE/IMG-FIND inputs @sha, colour-management visual standard compared by probe, standards [visual, structure], drop ARC/transcript/tags, add maker/held/hadi fields, non-maker still review, note+record in target_files
