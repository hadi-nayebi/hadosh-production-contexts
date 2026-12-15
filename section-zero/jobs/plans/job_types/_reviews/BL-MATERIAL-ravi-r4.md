# BL-MATERIAL deep review r4 — Ravi, 2026-12-15
type: BL-MATERIAL v4 (Noema, version: 4 verified in file) · method: whole type + r3 read; every deliverable check run verbatim with tokens substituted on planted inputs in ~/workspace/scratch/w6/ (exit codes below)

## r3 change lines vs v4
DONE: inputs front matter names registered model (model_sha), texture inputs at sha (IMG producer rows) and plan row matching ready_when; instance_fill gains texture_files and colour_standard; deliverable 1 is blend-file --sha, record_sha ties blend_sha to the blend bytes, colour_standard is exact-equality against the minted token (false now refuses); estimated_minutes 10 matches the 1+8+1 step sum, bucket 10 kill 20; step 3 readback names its sha-compare command. Credit: every r3 change line landed. Remaining holes below.

step 1: jobs.py claim with non-zero loser exit, claimed_by/at before work, placeholders incl. texture_files/colour_standard resolved at mint, target_files exact — sound.
step 2: surface materials only into a NEW blend, registered model never edited, world/background pushed out, textures assigned not made, no-provenance texture HELD, colour from minted token never worker-chosen — sound discipline; nothing records which textures were assigned.
step 3: checks, ASSET-REGISTER handoff, seal, remote readback sha-compare, note — command named, mismatch stops.

deliverable 1: blend blend-file --sha $(jq .blend_sha record) — good header blend exit 0, plain-text .blend exit 3, wrong sha exit 3 (run); planted-fail: proves bytes, not that any material slot inside differs from the registered model.
deliverable 2: record jq blend_sha/model_sha/materials-no-default/colour_standard exact — good exit 0, materials ["x"] with colour_standard false exit 1, ["Default"] exit 1 (run); planted-fail: materials ["anything invented"] with no textures at all exit 0 (run) — material names are free strings never compared to the blend or to <texture_files>, and the record carries no texture list or provenance, so S4/S5 texture provenance required in step 2 is unprovable downstream; no deliverable names the blend_checks material probe ready_when waits for.
deliverable 3: record_sha test record blend_sha = sha256sum blend — matching exit 0 (run); planted-fail: none found, recomputes the real sha.
deliverable 4: hq_note note --instance --require result,next --words result:3 + record-eq next=ASSET-REGISTER — good note exit 0, whitespace-only exit 3, next: WRONG exit 3 (all run); planted-fail: result text itself is unchecked beyond 3 words, so any three words seal as the outcome.

standards: visual V6 background/void as scene decision honoured in step 2, colour_standard token minted from the visual standard; structure S4/S5 texture provenance named in step 2 but consumed by no check or record key.
deps: BL-MODEL produces the registered model, IMG-GENERATE/IMG-FIND produce texture inputs at sha, ASSET-PLAN produces the row and panel cite, blend_checks plan job produces the material probe, ASSET-REGISTER takes the material blend downstream.

## Four lenses
category: asset builder, subgroup blender, surface-only, estimate now honest at bucket 10.
video-agnostic: environment and per-job colour choice gone; colour and textures arrive as minted inputs, reusable.
compartment: scene fits one object's surface; new-file rule protects parallel dependents from in-place invalidation.
information flow: PDF->assets label right, registered model + textures -> material blend + sha-tied record -> register; texture provenance and material identity do not flow, only free-text names.

verdict: change
change: record lists the assigned texture_files with their shas/provenance and the check compares them to the minted <texture_files>, so step 2's provenance HELD is provable, not asserted
change: name the blend_checks material probe as a deliverable check (slots in blend match record materials, none default) so un-HELDing on blend_checks adds proof; until then invented material names seal
